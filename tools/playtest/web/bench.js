// Playtest bench: runs a scenario (ROM + optional start state) in snes9x (WebAssembly), records every input per
// frame plus sampled game state, and saves it to the artifact's db as it goes. See docs/PLAYTEST.md.
{
const VERSION = 'bench-3';
const CHUNK_MS = 20000;          // flush a chunk this often
const SHOT_EVERY = 1800;         // frames between screenshots (30 s)
const SYNC_EVERY = 300;          // frames between WRAM CRCs (replay sync check)
const STATE_EVERY = 6;           // frames between watch-variable samples
const $ = id => document.getElementById(id);
const cv = $('screen'), cx = cv.getContext('2d');
const status = t => { $('status').textContent = t; };
const cover = (title, text, btn) => {
  $('coverTitle').textContent = title; $('coverText').textContent = text || ' ';
  $('startBtn').classList.toggle('hide', !btn); $('cover').classList.remove('hide');
};

// ---- CRC32 / SHA-256 ----
const CRC = new Uint32Array(256);
for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; CRC[n] = c >>> 0; }
function crc32(u8) { let c = 0xFFFFFFFF; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
async function sha256(buf) {
  try { const h = await crypto.subtle.digest('SHA-256', buf); return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join(''); }
  catch (e) { return 'crc32:' + crc32(new Uint8Array(buf)).toString(16); }
}

// ---- input ----
// libretro joypad bits: B0 Y1 Select2 Start3 Up4 Down5 Left6 Right7 A8 X9 L10 R11
const KEYMAP = { ArrowUp: 4, ArrowDown: 5, ArrowLeft: 6, ArrowRight: 7, KeyX: 8, KeyZ: 0, KeyS: 9, KeyA: 1,
  KeyQ: 10, KeyW: 11, Enter: 3, NumpadEnter: 3, ShiftLeft: 2, ShiftRight: 2 };
// standard gamepad mapping, by position (Nintendo layout): bottom=B, right=A, left=Y, top=X
const PADMAP = { 0: 0, 1: 8, 2: 1, 3: 9, 4: 10, 5: 11, 6: 10, 7: 11, 8: 2, 9: 3, 12: 4, 13: 5, 14: 6, 15: 7 };
let keyMask = 0, lastSource = '', padId = '';
addEventListener('keydown', e => {
  if (e.target.tagName === 'TEXTAREA') return;
  const b = KEYMAP[e.code];
  if (b !== undefined) { keyMask |= 1 << b; e.preventDefault(); }
  if (state === 'ready') begin();
});
addEventListener('keyup', e => { const b = KEYMAP[e.code]; if (b !== undefined) { keyMask &= ~(1 << b); e.preventDefault(); } });
addEventListener('blur', () => { keyMask = 0; logEvent('blur'); });
addEventListener('focus', () => logEvent('focus'));
function padMask() {
  let m = 0;
  const pads = navigator.getGamepads ? navigator.getGamepads() : [];
  for (const p of pads) {
    if (!p || !p.connected) continue;
    p.buttons.forEach((btn, i) => { if (btn.pressed && PADMAP[i] !== undefined) m |= 1 << PADMAP[i]; });
    const [ax, ay] = [p.axes[0] || 0, p.axes[1] || 0];
    if (ax < -0.5) m |= 1 << 6; if (ax > 0.5) m |= 1 << 7; if (ay < -0.5) m |= 1 << 4; if (ay > 0.5) m |= 1 << 5;
    if (m && padId !== p.id) { padId = p.id; logEvent('pad', p.id.slice(0, 80)); }
  }
  return m;
}
addEventListener('gamepadconnected', e => { logEvent('padconnect', e.gamepad.id.slice(0, 80)); if (state === 'ready') begin(); });
// ---- touch pad ----
let touchMask = 0;
const touches = new Map();      // pointerId -> bits
const dpad = $('dpad');
function touchBits(x, y) {
  const el = document.elementFromPoint(x, y), b = el && el.closest && el.closest('[data-b]');
  if (b) return 1 << +b.dataset.b;
  const r = dpad.getBoundingClientRect();
  const dx = x - (r.left + r.width / 2), dy = y - (r.top + r.height / 2), R = r.width / 2;
  if (Math.abs(dx) < R * 1.2 && Math.abs(dy) < R * 1.2) {   // on (or just off) the d-pad: 8-way by angle
    if (Math.hypot(dx, dy) < R * 0.18) return 0;
    // cardinal within 30 degrees of an axis, diagonal only in the 30-degree wedges between (grid walking)
    const a = (Math.atan2(dy, dx) * 180 / Math.PI + 360) % 360, q = Math.round(a / 90) % 4;
    const card = [1 << 7, 1 << 5, 1 << 6, 1 << 4][q];
    if (Math.abs(a - Math.round(a / 90) * 90) <= 30) return card;
    const s = Math.floor(a / 90) % 4;   // between axis s and s+1
    return [1 << 7, 1 << 5, 1 << 6, 1 << 4][s] | [1 << 7, 1 << 5, 1 << 6, 1 << 4][(s + 1) % 4];
  }
  return 0;
}
function touchUpdate() {
  let m = 0; for (const v of touches.values()) m |= v;
  if (m & ~touchMask && navigator.vibrate) try { navigator.vibrate(8); } catch (e) {}
  touchMask = m;
  document.querySelectorAll('#pad [data-b]').forEach(el => el.classList.toggle('on', !!(m >> +el.dataset.b & 1)));
  [['u', 4], ['d', 5], ['l', 6], ['r', 7]].forEach(([c, b]) => dpad.querySelector('.' + c).classList.toggle('on', !!(m >> b & 1)));
}
function enableTouch() { if (!document.body.classList.contains('touch')) { document.body.classList.add('touch'); setTimeout(resize, 50); } }
if (matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 0 && !matchMedia('(pointer: fine)').matches) enableTouch();
addEventListener('touchstart', enableTouch, { passive: true });
const padEl = $('pad');
padEl.addEventListener('pointerdown', e => {
  e.preventDefault(); try { padEl.setPointerCapture(e.pointerId); } catch (x) {}
  touches.set(e.pointerId, touchBits(e.clientX, e.clientY)); touchUpdate();
  if (state === 'ready') begin();
});
padEl.addEventListener('pointermove', e => { if (touches.has(e.pointerId)) { touches.set(e.pointerId, touchBits(e.clientX, e.clientY)); touchUpdate(); } });
for (const t of ['pointerup', 'pointercancel', 'lostpointercapture'])
  padEl.addEventListener(t, e => { if (touches.delete(e.pointerId)) touchUpdate(); });
padEl.addEventListener('touchstart', e => e.preventDefault(), { passive: false });
padEl.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('gesturestart', e => e.preventDefault());
document.addEventListener('dblclick', e => e.preventDefault());

function readMask() {
  const pm = padMask() | 0, km = keyMask, tm = touchMask;
  const kinds = [pm && 'pad', km && 'key', tm && 'touch'].filter(Boolean);
  const src = kinds.join('+');
  if (src && src !== lastSource) { lastSource = src; logEvent('source', src); }
  let m = pm | km | tm;
  if ((m & 0x30) === 0x30) m &= ~0x30;   // up+down cancel
  if ((m & 0xC0) === 0xC0) m &= ~0xC0;   // left+right cancel
  return m;
}

// ---- recording ----
const sid = new Date().toISOString().replace(/[-:]/g, '').replace(/\..*/, '') + '-' + Math.random().toString(36).slice(2, 8);
let rec = null;          // current chunk
let chunkNo = 0, frame = 0, lastMask = -1, t0 = 0, meta = null, scenario = null, watchPrev = {};
let db = null, dbFailed = false, session = null, pending = [], flushing = false, sentChunks = 0;
function newChunk() { rec = { n: chunkNo++, from: frame, inputs: [], wall: [], state: [], flags: [], sync: [], events: [], shots: [] }; }
function logEvent(kind, data) { if (rec) rec.events.push([frame, Math.round(performance.now() - t0), kind, data === undefined ? null : data]); }

function readWatch(M) {
  if (!meta.watch) return;
  const w = M._s9_mem(2), H = M.HEAPU8, row = [frame];
  let changed = false;
  for (const v of meta.watch) {
    let x = 0; for (let k = v.size - 1; k >= 0; k--) x = x * 256 + H[w + v.addr + k];
    row.push(x); if (watchPrev[v.name] !== x) { changed = true; watchPrev[v.name] = x; }
  }
  if (changed) rec.state.push(row);
  // byte blocks (event flags, inventory): log [frame, index, value] when a byte changes; <key>0 = the block at frame 0
  for (const b of blocks()) {
    const f = H.subarray(w + b.addr, w + b.addr + b.size);
    let prev = blockPrev[b.key];
    if (!prev) { blockPrev[b.key] = Uint8Array.from(f); rec[b.key + '0'] = Array.from(f); continue; }
    for (let i = 0; i < f.length; i++) if (f[i] !== prev[i]) { (rec[b.key] = rec[b.key] || []).push([frame, i, f[i]]); prev[i] = f[i]; }
  }
}
const blockPrev = {};
// scenario end point (meta.stop): {map: id} | {flag: index} | {tile: [map, x, y]}; the session ends there
let stopped = false;
function checkStop(M) {
  const st = meta.stop; if (!st || stopped || state !== 'running') return;
  const w = M._s9_mem(2), H = M.HEAPU8, rd = n => { const v = meta.watch.find(x => x.name === n); return v ? H[w + v.addr] | H[w + v.addr + 1] << 8 : -1; };
  let hit = false;
  if (st.map !== undefined) hit = rd('map_id') === st.map && frame > 0;
  else if (st.flag !== undefined) hit = !!(H[w + meta.flags.addr + (st.flag >> 3)] >> (st.flag & 7) & 1);
  else if (st.tile) hit = rd('map_id') === st.tile[0] && rd('actor_tx') === st.tile[1] && rd('actor_ty') === st.tile[2];
  if (!hit) return;
  stopped = true; logEvent('stop', null);
  state = 'ending'; setPaused(true, 'stop');
  $('endHead').classList.remove('hide'); $('backBtn').classList.add('hide');
  $('end').classList.remove('hide'); flush(false);
}
function blocks() {
  if (meta.blocks) return meta.blocks;
  return meta.flags ? [{ key: 'flags', addr: meta.flags.addr, size: meta.flags.size }] : [];
}

async function flush(final) {
  if (!rec) return;
  const c = rec; c.to = frame; newChunk();
  pending.push(c);
  try { localStorage.setItem('pt-' + sid + '-' + c.n, JSON.stringify(c)); } catch (e) {}
  if (flushing) return; flushing = true;
  try {
    if (!db && !dbFailed) await getDb();
    if (db) {
      if (!session) {
        session = db.doc('sessions/' + sid);
        await session.set({ ...meta.sessionInfo, sid, scenario: scenario.id, started: new Date(Date.now() - (performance.now() - t0)).toISOString(), frames: 0, chunks: 0, ended: false, comment: '' });
      }
      while (pending.length) {
        const p = pending[0];
        await db.doc('sessions/' + sid + '/chunks/c' + String(p.n).padStart(5, '0')).set(p);
        pending.shift(); sentChunks++;
        try { localStorage.removeItem('pt-' + sid + '-' + p.n); } catch (e) {}
      }
      await session.update({ frames: frame, chunks: sentChunks, updated: new Date().toISOString(), ended: !!final });
      status('Saved ' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
    } else status('Not saving: recording kept in this browser');
  } catch (e) {
    status('Saving failed, will retry');
    console.warn('flush', e);
  } finally { flushing = false; }
}
async function getDb() {
  try {
    if (!window.claude || !claude.use) { dbFailed = true; return; }
    db = await Promise.race([claude.use('db'), new Promise(r => setTimeout(() => r(null), 30000))]);
    if (!db) dbFailed = true;
  } catch (e) { dbFailed = true; }
}

// ---- audio ----
let actx = null, node = null, ring = new Float32Array(32768), rRead = 0, rWrite = 0, srcRate = 32040, step = 1;
function ringFill() { return (rWrite - rRead + ring.length) % ring.length; }
function startAudio() {
  try {
    actx = new (window.AudioContext || window.webkitAudioContext)();
    node = actx.createScriptProcessor(1024, 0, 2);
    let pos = 0;
    node.onaudioprocess = ev => {
      const L = ev.outputBuffer.getChannelData(0), R = ev.outputBuffer.getChannelData(1);
      const fill = ringFill() / 2, target = srcRate * 0.06;
      const ratio = (srcRate / actx.sampleRate) * (1 + Math.max(-0.005, Math.min(0.005, (fill - target) / target * 0.005)));
      for (let i = 0; i < L.length; i++) {
        if (ringFill() < 4) { L[i] = R[i] = 0; continue; }
        L[i] = ring[rRead]; R[i] = ring[(rRead + 1) % ring.length];
        pos += ratio;
        while (pos >= 1) { pos -= 1; if (ringFill() >= 4) rRead = (rRead + 2) % ring.length; }
      }
    };
    node.connect(actx.destination);
    actx.resume();
  } catch (e) { console.warn('audio', e); }
}
function pushAudio(M) {
  if (!actx) return;
  const n = M._s9_audio_n(), p = M._s9_audio() >> 1, H = M.HEAP16;
  if (ringFill() > srcRate * 0.2 * 2) return;  // too far ahead: drop
  for (let i = 0; i < n; i++) { ring[rWrite] = H[p + i] / 32768; rWrite = (rWrite + 1) % ring.length; }
}

// ---- main ----
let M = null, state = 'loading', img = null, fps = 60.0988, acc = 0, lastT = 0, paused = false;
async function fetchBuf(url, label) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(label + ' ' + r.status);
  const len = +r.headers.get('Content-Length') || 0, rd = r.body.getReader(), parts = []; let got = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length;
    $('coverText').textContent = 'Loading ' + (got / 1048576).toFixed(1) + (len ? ' / ' + (len / 1048576).toFixed(1) : '') + ' MB'; }
  const out = new Uint8Array(got); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; }
  if (!url.endsWith('.json')) return out;
  // binary files are served as JSON {encoding:'gzip+base64', data}: the host serves web file types only
  const j = JSON.parse(new TextDecoder().decode(out));
  const bin = Uint8Array.from(atob(j.data), c => c.charCodeAt(0));
  const ds = new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip')));
  return new Uint8Array(await ds.arrayBuffer());
}
// ---- debrief view: #debrief-<sid> shows debriefs/<sid> (moments + neutral questions) and saves answers ----
async function debrief(sid) {
  document.body.classList.remove('touch'); document.body.classList.add('debrief');
  const st = $('dbState'), box = $('dbItems');
  st.textContent = 'Loading…';
  await getDb();
  if (!db) { st.textContent = 'This page cannot reach its saved data right now.'; return; }
  let doc;
  try { doc = await db.doc('debriefs/' + sid).get(); } catch (e) { st.textContent = 'Could not load the questions.'; return; }
  if (!doc.exists) { st.textContent = 'Nothing to answer here yet.'; return; }
  const d = doc.data(), ansRef = db.doc('debrief_answers/' + sid);
  let answers = {};
  try { const a = await ansRef.get(); if (a.exists) answers = { ...(a.data().answers || {}) }; } catch (e) {}
  const items = [...(d.moments || []), { id: 'closing', q: d.closing || 'Anything else you remember?' }];
  const follow = Array.isArray(d.followups) ? d.followups : [];
  box.textContent = '';
  const areas = [];
  const addItems = list => { for (const m of list) {
    const fig = document.createElement('figure');
    if (m.img && String(m.img).startsWith('data:image/jpeg;base64,')) {
      const im = document.createElement('img'); im.src = m.img; im.alt = 'A moment from your session'; fig.append(im);
    }
    const cap = document.createElement('figcaption'), ta = document.createElement('textarea');
    const id = 'q-' + String(m.id).replace(/[^a-z0-9]/gi, '');
    cap.textContent = String(m.q || ''); cap.id = id + '-l'; ta.id = id; ta.setAttribute('aria-labelledby', cap.id);
    ta.value = answers[m.id] || '';
    ta.addEventListener('input', () => { answers[m.id] = ta.value.slice(0, 5000); queueSave(); });
    fig.append(cap, ta); box.append(fig); areas.push(ta);
  } };
  addItems(items);
  // stage 2 (funnel): more specific follow-ups appear only after the open questions are done, which then lock
  if (follow.length) {
    const lockAll = () => areas.forEach(t => { t.readOnly = true; });
    const showFollow = () => { lockAll(); next.remove(); addItems(follow); };
    const next = document.createElement('button');
    next.className = 'main'; next.id = 'dbNext'; next.textContent = 'Next';
    next.addEventListener('click', () => { answers._stage = 2; queueSave(); showFollow(); });
    if (answers._stage === 2) showFollow(); else box.after(next);
  }
  st.textContent = '';
  let timer = null, saving = false, again = false;
  function queueSave() { clearTimeout(timer); st.textContent = 'Saving…'; timer = setTimeout(save, 1200); }
  async function save() {
    if (saving) { again = true; return; }
    saving = true;
    try { await ansRef.set({ sid, answers, updated: new Date().toISOString() }); st.textContent = 'Saved'; }
    catch (e) { st.textContent = 'Saving failed; your text is still here, keep the page open and type again to retry.'; }
    saving = false; if (again) { again = false; save(); }
  }
}

async function boot() {
  const dm = location.hash.match(/^#debrief-([A-Za-z0-9-]+)$/);
  if (dm) { debrief(dm[1]); return; }
  try {
    const idx = await (await fetch('scenarios/index.json')).json();
    const want = location.hash.slice(1);
    scenario = idx.scenarios.find(s => s.id === want) || idx.scenarios.find(s => s.id === idx.default) || idx.scenarios[0];
    if (!scenario) { cover('Nothing to play yet', ''); return; }
    meta = await (await fetch('scenarios/' + scenario.id + '/meta.json')).json();
    const [mod, rom, st] = await Promise.all([
      S9X({ locateFile: f => f }),
      fetchBuf('scenarios/' + scenario.id + '/' + meta.rom, 'rom'),
      meta.state ? fetchBuf('scenarios/' + scenario.id + '/' + meta.state, 'state') : null]);
    M = mod; M._s9_init();
    const romSha = await sha256(rom), stSha = st ? await sha256(st) : null;
    const p = M._s9_alloc(rom.length); M.HEAPU8.set(rom, p);
    if (!M._s9_load(p, rom.length)) throw new Error('rom refused');
    if (st) { const q = M._s9_alloc(st.length); M.HEAPU8.set(st, q); if (!M._s9_restore(q, st.length)) throw new Error('state refused'); }
    srcRate = M._s9_rate(); fps = M._s9_fps();
    meta.sessionInfo = { bench: VERSION, core: meta.core || '', rom_sha256: romSha, state_sha256: stSha,
      rom_expected: meta.rom_sha256 || null, ua: navigator.userAgent.slice(0, 200),
      screen: screen.width + 'x' + screen.height + '@' + devicePixelRatio, lang: navigator.language,
      watch: meta.watch || [], flags: meta.flags || null, blocks: meta.blocks || null };
    if (meta.rom_sha256 && meta.rom_sha256 !== romSha) console.warn('rom hash mismatch');
    resize(); addEventListener('resize', resize);
    state = 'ready';
    cover('Ready', document.body.classList.contains('touch') ? 'Tap Start to begin.' : 'Click Start, or press any key or gamepad button.', true);
    $('startBtn').focus();
    getDb();
    readyPoll();
  } catch (e) {
    console.error(e); cover('This page could not start', String(e.message || e));
  }
}
function readyPoll() { if (state !== 'ready') return; if (padMask()) begin(); else setTimeout(readyPoll, 100); }
function begin() {
  if (state !== 'ready') return;
  state = 'running'; $('cover').classList.add('hide');
  startAudio();
  t0 = performance.now(); newChunk(); logEvent('start', { hash: location.hash, vw: innerWidth, vh: innerHeight });
  keyMask = 0;   // the key that started the game is not game input
  touches.clear(); touchUpdate();
  lastT = performance.now();
  requestAnimationFrame(tick);
  setInterval(() => flush(false), CHUNK_MS);
}
function stepFrame() {
  const m = readMask();
  if (m !== lastMask) { rec.inputs.push([frame, m]); lastMask = m; }
  M._s9_run(m);
  pushAudio(M);
  if (frame % STATE_EVERY === 0) { readWatch(M); checkStop(M); }
  if (frame % SYNC_EVERY === 0) { const w = M._s9_mem(2); rec.sync.push([frame, crc32(M.HEAPU8.subarray(w, w + M._s9_mem_size(2)))]); }
  if (frame % 60 === 0) rec.wall.push([frame, Math.round(performance.now() - t0)]);
  frame++;
}
function draw() {
  const w = M._s9_fb_w(), h = M._s9_fb_h();
  if (!img || img.width !== w || img.height !== h) { cv.width = w; cv.height = h; img = cx.createImageData(w, h); }
  const p = M._s9_fb() >> 2;
  img.data.set(new Uint8Array(M.HEAPU8.buffer, p << 2, w * h * 4));
  cx.putImageData(img, 0, 0);
}
function tick(t) {
  if (state !== 'running' && state !== 'ending' && state !== 'snap') return;
  requestAnimationFrame(tick);
  if (paused) { lastT = t; return; }
  acc += Math.min(100, t - lastT) * fps / 1000; lastT = t;
  let n = 0;
  while (acc >= 1 && n < 4) { stepFrame(); acc -= 1; n++; }
  if (acc > 4) acc = 0;
  if (n) {
    draw();
    if ((frame - n) % SHOT_EVERY > frame % SHOT_EVERY || frame - n === 0) shot();
  }
}
function shot() { try { rec.shots.push([frame, cv.toDataURL('image/jpeg', 0.6)]); } catch (e) {} }
function setPaused(p, why) {
  if (paused === p) return; paused = p; keyMask = 0; touches.clear(); touchUpdate(); logEvent(p ? 'pause' : 'resume', why);
  if (actx) p ? actx.suspend() : actx.resume();
}
document.addEventListener('visibilitychange', () => {
  if (state !== 'running') return;
  if (document.hidden) { setPaused(true, 'hidden'); flush(false); } else setPaused(false, 'visible');
});
addEventListener('pagehide', () => { if (rec) { logEvent('pagehide'); flush(false); } });

function resize() {
  const st = $('stage'), land = document.body.classList.contains('touch') && innerWidth > innerHeight;
  const side = land ? Math.max(...[...document.querySelectorAll('#pad .cl')].map(c => c.offsetWidth)) * 2 + 24 : 0;
  const W = st.clientWidth - 16 - side, H = st.clientHeight - 16;
  let h = Math.min(H, W * 3 / 4);
  cv.style.height = Math.floor(h) + 'px'; cv.style.width = Math.floor(h * 4 / 3) + 'px';
}

$('startBtn').addEventListener('click', begin);
$('keysBtn').addEventListener('click', () => {
  const k = $('keys'), open = k.classList.toggle('hide') === false;
  $('keysBtn').setAttribute('aria-expanded', open); logEvent('keys', open); $('keysBtn').blur();
});
if (!document.documentElement.requestFullscreen) $('fullBtn').classList.add('hide');
$('fullBtn').addEventListener('click', async () => {
  $('fullBtn').blur();
  try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen(); }
  catch (e) { status('Full screen is not available here'); }
  setTimeout(resize, 200);
});
document.addEventListener('fullscreenchange', () => { logEvent('fullscreen', !!document.fullscreenElement); setTimeout(resize, 100); });
$('finishBtn').addEventListener('click', () => {
  $('finishBtn').blur();
  if (state !== 'running') return;
  state = 'ending'; setPaused(true, 'finish'); $('end').classList.remove('hide'); $('note').focus();
});
$('backBtn').addEventListener('click', () => {
  $('end').classList.add('hide'); state = 'running'; setPaused(false, 'back');
});
$('sendBtn').addEventListener('click', async () => {
  const note = $('note').value.slice(0, 20000);
  logEvent('finish', null);
  await flush(true);
  let ok = false;
  try { if (session) { await session.update({ comment: note, ended: true, ended_at: new Date().toISOString() }); ok = true; } } catch (e) {}
  if (!ok) try { localStorage.setItem('pt-' + sid + '-comment', note); } catch (e) {}
  const m = $('endMsg'); m.classList.remove('hide');
  m.textContent = ok ? 'Thank you. Everything is saved; you can close this page.' : 'Thank you. Saving did not work from here; please leave this page open a little longer.';
  $('sendBtn').disabled = true;
});

// ---- snapshot: picture of the screen + drawing + comment, saved to notes/<sid>-<nn> ----
let snapN = 0, snapBase = null, snapStrokes = [], snapColor = '#ff3b3b', snapFrame = 0, snapDraw = null;
const scv = $('snapCv'), scx = scv.getContext('2d');
function snapRedraw() {
  scx.imageSmoothingEnabled = false; scx.drawImage(snapBase, 0, 0, 512, 448);
  scx.lineCap = scx.lineJoin = 'round'; scx.lineWidth = 5;
  for (const s of snapStrokes) {
    scx.strokeStyle = s.c; scx.fillStyle = s.c; scx.beginPath();
    if (s.p.length === 1) { scx.arc(s.p[0][0], s.p[0][1], 3, 0, 7); scx.fill(); continue; }
    s.p.forEach(([x, y], i) => i ? scx.lineTo(x, y) : scx.moveTo(x, y)); scx.stroke();
  }
}
function snapXY(e) { const r = scv.getBoundingClientRect(); return [(e.clientX - r.left) * 512 / r.width, (e.clientY - r.top) * 448 / r.height]; }
scv.addEventListener('pointerdown', e => {
  e.preventDefault(); scv.setPointerCapture(e.pointerId);
  snapDraw = { id: e.pointerId, s: { c: snapColor, p: [snapXY(e)] } }; snapStrokes.push(snapDraw.s); snapRedraw();
});
scv.addEventListener('pointermove', e => { if (snapDraw && e.pointerId === snapDraw.id) { snapDraw.s.p.push(snapXY(e)); snapRedraw(); } });
const snapEnd = e => { if (snapDraw && e.pointerId === snapDraw.id) snapDraw = null; };
scv.addEventListener('pointerup', snapEnd); scv.addEventListener('pointercancel', snapEnd);
document.querySelectorAll('#snap .sw').forEach(b => b.addEventListener('click', () => {
  snapColor = b.dataset.c; document.querySelectorAll('#snap .sw').forEach(o => o.setAttribute('aria-pressed', o === b));
}));
$('snapUndo').addEventListener('click', () => { snapStrokes.pop(); snapRedraw(); });
$('snapClear').addEventListener('click', () => { snapStrokes = []; snapRedraw(); });
$('snapBtn').addEventListener('click', () => {
  $('snapBtn').blur();
  if (state !== 'running') return;
  snapBase = document.createElement('canvas'); snapBase.width = 256; snapBase.height = 224;
  snapBase.getContext('2d').drawImage(cv, 0, 0, 256, 224);
  snapStrokes = []; snapFrame = frame; $('snapNote').value = '';
  state = 'snap'; setPaused(true, 'snap'); logEvent('snap_open', snapN + 1);
  $('snap').classList.remove('hide'); snapRedraw();
});
function snapClose(why) { $('snap').classList.add('hide'); state = 'running'; setPaused(false, why); }
$('snapCancel').addEventListener('click', () => { logEvent('snap_cancel', null); snapClose('snap'); });
$('snapSave').addEventListener('click', async () => {
  const n = ++snapN, id = sid + '-' + String(n).padStart(2, '0');
  const doc = { sid, n, frame: snapFrame, t_ms: Math.round(performance.now() - t0), at: new Date().toISOString(),
    comment: $('snapNote').value.slice(0, 5000), strokes: snapStrokes.length, watch: { ...watchPrev },
    img: scv.toDataURL('image/jpeg', 0.85) };
  logEvent('snap', n); snapClose('snap');
  let ok = false;
  try { if (!db && !dbFailed) await getDb(); if (db) { await db.doc('notes/' + id).set(doc); ok = true; } } catch (e) { console.warn('snap', e); }
  if (!ok) try { localStorage.setItem('pt-note-' + id, JSON.stringify(doc)); } catch (e) {}
  status(ok ? 'Snapshot saved' : 'Snapshot kept in this browser');
});

boot();
}

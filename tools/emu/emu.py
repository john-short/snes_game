#!/usr/bin/env python3
"""Headless SNES emulator harness: drives a libretro core (snes9x or bsnes) from Python.

    from emu import Emulator
    e = Emulator('build/game.sfc')          # core chosen via $SNES_CORE or default snes9x
    e.run(60)                                # run 60 frames
    e.press('start', frames=2); e.run(30)
    e.screenshot('shot.png')
    e.wram[0x0100]                           # bytes of 128 KB work RAM
    e.save_wav('out.wav')                    # audio captured so far

CLI:
    emu.py game.sfc --frames 300 --shot out.png [--input "60:start:2,120:a"] [--wav out.wav]
"""

import argparse
import ctypes as C
import os
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
EXT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'ext'))
CORES = {
    'snes9x': os.path.join(EXT, 'snes9x', 'libretro', 'snes9x_libretro.so'),
    'bsnes': os.path.join(EXT, 'bsnes', 'bsnes_libretro.so'),
}

BUTTONS = {'b': 0, 'y': 1, 'select': 2, 'start': 3, 'up': 4, 'down': 5, 'left': 6,
           'right': 7, 'a': 8, 'x': 9, 'l': 10, 'r': 11}

ENV_GET_CAN_DUPE = 3
ENV_GET_SYSTEM_DIRECTORY = 9
ENV_SET_PIXEL_FORMAT = 10
ENV_GET_VARIABLE = 15
ENV_GET_VARIABLE_UPDATE = 17
ENV_GET_LOG_INTERFACE = 27
ENV_GET_SAVE_DIRECTORY = 31
ENV_GET_INPUT_BITMASKS = 51 | 0x10000


class GameInfo(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]


class Variable(C.Structure):
    _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]


ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIO_BATCH_CB = C.CFUNCTYPE(C.c_size_t, C.POINTER(C.c_int16), C.c_size_t)
POLL_CB = C.CFUNCTYPE(None)
INPUT_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
LOG_CB = C.CFUNCTYPE(None, C.c_int, C.c_char_p)  # variadic in reality; we ignore args


class LogInterface(C.Structure):
    _fields_ = [('log', C.c_void_p)]


_loaded = {}


class Emulator:
    def __init__(self, rom, core=None, capture_audio=True):
        core = core or os.environ.get('SNES_CORE', 'snes9x')
        path = CORES.get(core, core)
        # each core library may only be initialised once per process; copy to a unique path
        if path in _loaded:
            import shutil
            import tempfile
            tmp = tempfile.NamedTemporaryFile(suffix='.so', delete=False)
            tmp.close()
            shutil.copy(path, tmp.name)
            path = tmp.name
        _loaded[path] = True
        self.lib = C.CDLL(path)
        self.core_name = core
        self.pixel_format = 0
        self.frame = None
        self.width = 256
        self.height = 224
        self.pitch = 0
        self.buttons = 0
        self.audio = bytearray() if capture_audio else None
        self.frames_run = 0
        self._sysdir = C.c_char_p(os.path.join(EXT, 'system').encode())
        self._variables = {b'bsnes_region': b'NTSC', b'snes9x_region': b'ntsc'}
        self._var_bufs = []

        self._env = ENV_CB(self._env_cb)
        self._video = VIDEO_CB(self._video_cb)
        self._asample = AUDIO_CB(self._audio_cb)
        self._abatch = AUDIO_BATCH_CB(self._audio_batch_cb)
        self._poll = POLL_CB(lambda: None)
        self._input = INPUT_CB(self._input_cb)

        L = self.lib
        L.retro_set_environment(self._env)
        L.retro_set_video_refresh(self._video)
        L.retro_set_audio_sample(self._asample)
        L.retro_set_audio_sample_batch(self._abatch)
        L.retro_set_input_poll(self._poll)
        L.retro_set_input_state(self._input)
        L.retro_init()
        with open(rom, 'rb') as f:
            self.rom = f.read()
        self._rombuf = C.create_string_buffer(self.rom, len(self.rom))
        info = GameInfo(os.path.abspath(rom).encode(), C.cast(self._rombuf, C.c_void_p), len(self.rom), None)
        L.retro_load_game.restype = C.c_bool
        if not L.retro_load_game(C.byref(info)):
            raise RuntimeError('core refused to load ROM')
        L.retro_get_memory_data.restype = C.c_void_p
        L.retro_get_memory_size.restype = C.c_size_t
        L.retro_serialize_size.restype = C.c_size_t
        L.retro_serialize.restype = C.c_bool
        L.retro_unserialize.restype = C.c_bool
        self._palcheck = int(os.environ.get('LS_PALCHECK', '0') or 0)
        self._pleaks = 0
        self._bstale = 0
        self._tbprev = False
        if self._palcheck:
            import json
            self._psym = {k: v & 0x1FFFF for k, v in json.load(open(os.path.splitext(rom)[0] + '.sym')).items()}

    # ---- callbacks ----
    def _env_cb(self, cmd, data):
        if cmd == ENV_SET_PIXEL_FORMAT:
            self.pixel_format = C.cast(data, C.POINTER(C.c_int))[0]
            return True
        if cmd == ENV_GET_CAN_DUPE:
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        if cmd in (ENV_GET_SYSTEM_DIRECTORY, ENV_GET_SAVE_DIRECTORY):
            C.cast(data, C.POINTER(C.c_char_p))[0] = self._sysdir
            return True
        if cmd == ENV_GET_VARIABLE:
            var = C.cast(data, C.POINTER(Variable))[0]
            if var.key in self._variables:
                buf = C.c_char_p(self._variables[var.key])
                self._var_bufs.append(buf)
                C.cast(data, C.POINTER(Variable))[0].value = buf
                return True
            return False
        if cmd == ENV_GET_VARIABLE_UPDATE:
            C.cast(data, C.POINTER(C.c_bool))[0] = False
            return True
        return False

    def _video_cb(self, data, w, h, pitch):
        if not data:
            return  # duped frame
        self.width, self.height, self.pitch = w, h, pitch
        self.frame = C.string_at(data, pitch * h)

    def _audio_cb(self, l, r):
        if self.audio is not None:
            self.audio += struct.pack('<hh', l, r)

    def _audio_batch_cb(self, data, frames):
        if self.audio is not None:
            self.audio += C.string_at(data, frames * 4)
        return frames

    def _input_cb(self, port, device, index, id_):
        if port != 0 or device != 1:
            return 0
        if id_ == 256:  # bitmask request
            return self.buttons
        return 1 if (self.buttons >> id_) & 1 else 0

    # ---- control ----
    def set_buttons(self, *names):
        m = 0
        for n in names:
            m |= 1 << BUTTONS[n]
        self.buttons = m

    def run(self, frames=1, buttons=None):
        if buttons is not None:
            self.set_buttons(*buttons)
        for _ in range(frames):
            if self._palcheck and self.frames_run % self._palcheck == 0:
                self.palcheck()
            self.lib.retro_run()
            self.frames_run += 1
            if self._palcheck:
                self.boxcheck()
                self.topbandcheck()

    def boxcheck(self):
        """Stale box map (runs with LS_PALCHECK, every frame): while a dialogue box is up in the field, the BG3 map
        in VRAM should catch up with bg3_buf within a frame or two. Ten frames or more behind (a clear and the lag of drawing a whole page take ~5) means the box shows
        an old map: review r10 found a face's hole in the box under a whole narration page (the NMI held the map
        back while 48+ text tiles waited). Logged as BOXSTALE, like PALLEAK."""
        y = self._psym
        w = self.wram
        if w is None or not (w[y['text_open']] and not w[y['bt_active']] and not w[y['bg3_alt']]):
            self._bstale = 0
            return
        b = y['bg3_buf']
        A, B = bytes(w[b:b + 2048]), bytes(self.mem('vram')[0x9800:0x9800 + 2048])
        # a few cells may lag a frame every frame (the continue arrow animates in the map): a stale box is a page
        # or a face's 6x6 hole
        if A == B or sum(A[i:i + 2] != B[i:i + 2] for i in range(0, 2048, 2)) <= 4:
            self._bstale = 0
            return
        self._bstale += 1
        if self._bstale == 10:
            mid = w[y['map_id']] | w[y['map_id'] + 1] << 8
            msg = f'BOXSTALE frame {self.frames_run} map {mid}: the box map in VRAM is 10 frames behind bg3_buf'
            log = os.environ.get('LS_PALCHECK_LOG')
            if log:
                open(log, 'a').write(msg + '\n')
            else:
                sys.stderr.write(msg + '\n')

    def _black_rows(self, rows):
        """True per row index in rows if that screen row is fully black (raw frame, any pixel format)."""
        import numpy as np
        h, p, wd = self.height, self.pitch, self.width
        if self.pixel_format == 1:
            arr = np.frombuffer(self.frame, dtype=np.uint32).reshape(h, p // 4)[:, :wd] & 0x00FFFFFF
        else:
            arr = np.frombuffer(self.frame, dtype=np.uint16).reshape(h, p // 2)[:, :wd]
        return [not arr[r].any() for r in rows]

    def topbandcheck(self):
        """Top black band (runs with LS_PALCHECK, every frame): review r11 found the top 10-24 lines black on the
        first frame of a new speaker's page (the NMI's uploads ran past vblank, so the PPU drew those lines in
        forced blank). Field frames, fully lit, with a box up: rows 0-9 black while rows 30-200 are not, and row 0
        was not black the frame before (dark maps and letterboxes are black every frame). Logged as TOPBAND."""
        y = self._psym
        w = self.wram
        if w is None or self.frame is None or w[y['bt_active']] or w[y['vista_on']] or w[y['inidisp_shadow']] != 0x0F:
            self._tbprev = False
            return
        sc = self.height // 224 if self.height >= 448 else 1
        r = self._black_rows([0, 4 * sc, 9 * sc] + [x * sc for x in range(30, 200, 10)])
        top = all(r[:3])
        if top and not self._tbprev and not all(r[3:]) and w[y['text_open']]:
            mid = w[y['map_id']] | w[y['map_id'] + 1] << 8
            msg = f'TOPBAND frame {self.frames_run} map {mid}: top screen lines black (NMI uploads ran past vblank)'
            log = os.environ.get('LS_PALCHECK_LOG')
            if log:
                open(log, 'a').write(msg + '\n')
            else:
                sys.stderr.write(msg + '\n')
            out = os.environ.get('LS_PALCHECK_OUT', '/tmp/palcheck')
            if self._pleaks < 20:
                os.makedirs(out, exist_ok=True)
                self.screenshot(f'{out}/topband_{self.frames_run}.png')
                self._pleaks += 1
        self._tbprev = r[0]

    def palcheck(self):
        """Palette-leak check (LS_PALCHECK=N: every N frames). CGRAM should equal pal_buf whenever the field is
        fully lit and no upload is pending. Run one frame as is, then the same frame from the same state with a
        forced whole-palette upload (pal_dirty): any pixel that differs means a colour in CGRAM was not the one
        in pal_buf (a stray CGRAM write, review r9: ep_veil green after the flood). Field only (battles and
        vistas write CGRAM by design). Logged to LS_PALCHECK_LOG (default stderr) with both frames saved."""
        y = self._psym
        w = self.wram
        if w is None or self.frame is None:
            return
        if (w[y['inidisp_shadow']] != 0x0F or w[y['pal_dirty']] or w[y['bt_active']] or w[y['vista_on']]
                or not w[y['nmi_ready']]):
            return
        # nothing else waiting to go up: the extra 512 bytes would make the field NMI's upload budget (nmi.asm
        # NMI_BUDGET) hold the box map or text tiles back a frame in the second run only (a timing difference)
        g = lambda n: w[y[n]] | w[y[n] + 1] << 8
        if w[y['bg3_dirty']] or g('dmaq_bytes') or g('vwf_lo') <= g('vwf_hi'):
            return
        st = self.save_state()
        frame, fr = self.frame, self.frames_run
        self.lib.retro_run()
        a = self.frame
        self.load_state(st)
        self.wram[y['pal_dirty']] = 1
        self.lib.retro_run()
        b = self.frame
        self.load_state(st)
        self.frame = frame
        if a == b:
            return
        # rows the extra upload itself pushed past vblank come out black (forced blank) in b: not a leak
        imgs = []
        for data in (a, b):
            self.frame = data
            imgs.append(self.image().convert('RGB'))
        self.frame = frame
        ia, ib = imgs
        W, H = ia.size
        pa, pb = ia.tobytes(), ib.tobytes()
        rb = W * 3
        if not any(pa[r * rb:(r + 1) * rb] != pb[r * rb:(r + 1) * rb] and any(pb[r * rb:(r + 1) * rb])
                   and any(pa[r * rb:(r + 1) * rb]) for r in range(H)):
            return
        mid = self.wram[y['map_id']] | self.wram[y['map_id'] + 1] << 8
        out = os.environ.get('LS_PALCHECK_OUT', '/tmp/palcheck')
        os.makedirs(out, exist_ok=True)
        msg = f'PALLEAK frame {fr} map {mid}: CGRAM differs from pal_buf ({out}/leak_{fr}_a/b.png)'
        log = os.environ.get('LS_PALCHECK_LOG')
        if log:
            open(log, 'a').write(msg + '\n')
        else:
            sys.stderr.write(msg + '\n')
        if self._pleaks < 20:
            for tag, data in (('a', a), ('b', b)):
                self.frame = data
                self.screenshot(f'{out}/leak_{fr}_{tag}.png')
            self.frame = frame
        self._pleaks += 1

    def press(self, *names, frames=2, release=2):
        """Hold buttons for `frames` frames, then release for `release` frames."""
        self.run(frames, buttons=names)
        self.run(release, buttons=())

    def mem(self, kind):
        ids = {'sram': 0, 'wram': 2, 'vram': 3}
        i = ids[kind]
        p = self.lib.retro_get_memory_data(i)
        n = self.lib.retro_get_memory_size(i)
        if not p or not n:
            return None
        return (C.c_uint8 * n).from_address(p)

    @property
    def wram(self):
        return self.mem('wram')

    @property
    def sram(self):
        return self.mem('sram')

    def read16(self, addr):
        w = self.wram
        return w[addr] | (w[addr + 1] << 8)

    def reset(self):
        self.lib.retro_reset()

    def save_state(self):
        n = self.lib.retro_serialize_size()
        buf = C.create_string_buffer(n)
        if not self.lib.retro_serialize(buf, n):
            raise RuntimeError('serialize failed')
        return buf.raw

    def load_state(self, data):
        buf = C.create_string_buffer(data, len(data))
        if not self.lib.retro_unserialize(buf, len(data)):
            raise RuntimeError('unserialize failed')

    def image(self):
        """Return the current frame as a PIL Image (RGB)."""
        from PIL import Image
        if self.frame is None:
            raise RuntimeError('no frame yet')
        w, h, p = self.width, self.height, self.pitch
        if self.pixel_format == 1:  # XRGB8888
            img = Image.frombuffer('RGBA', (w, h), self.frame, 'raw', 'BGRA', p, 1)
            return img.convert('RGB')
        # 565 or 1555 -> convert manually
        import numpy as np
        arr = np.frombuffer(self.frame, dtype=np.uint16).reshape(h, p // 2)[:, :w]
        if self.pixel_format == 2:
            r = (arr >> 11) & 0x1F
            g = (arr >> 5) & 0x3F
            b = arr & 0x1F
            rgb = np.dstack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)]).astype(np.uint8)
        else:
            r = (arr >> 10) & 0x1F
            g = (arr >> 5) & 0x1F
            b = arr & 0x1F
            rgb = np.dstack([(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2)]).astype(np.uint8)
        return Image.fromarray(rgb, 'RGB')

    def screenshot(self, path, scale=1):
        img = self.image()
        if scale != 1:
            from PIL import Image
            img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        img.save(path)
        return path

    def save_wav(self, path, rate=32040):
        with wave.open(path, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(bytes(self.audio or b''))

    def close(self):
        try:
            self.lib.retro_unload_game()
            self.lib.retro_deinit()
        except Exception:
            pass


def parse_inputs(spec):
    """'60:start:2,120:a' -> list of (frame, [buttons], hold)"""
    out = []
    if not spec:
        return out
    for item in spec.split(','):
        parts = item.split(':')
        frame = int(parts[0])
        btns = parts[1].split('+') if len(parts) > 1 else []
        hold = int(parts[2]) if len(parts) > 2 else 2
        out.append((frame, btns, hold))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom')
    ap.add_argument('--core', default=None)
    ap.add_argument('--frames', type=int, default=120)
    ap.add_argument('--shot')
    ap.add_argument('--shots', help='comma list of frame numbers; saved as <shot>_<n>.png')
    ap.add_argument('--scale', type=int, default=1)
    ap.add_argument('--input')
    ap.add_argument('--wav')
    ap.add_argument('--dump-wram')
    a = ap.parse_args()
    e = Emulator(a.rom, core=a.core)
    events = parse_inputs(a.input)
    shots = set(int(x) for x in a.shots.split(',')) if a.shots else set()
    held = {}
    for f in range(a.frames):
        for (fr, btns, hold) in events:
            if fr == f:
                for b in btns:
                    held[b] = f + hold
        e.set_buttons(*[b for b, until in held.items() if until > f])
        e.run(1)
        if f in shots and a.shot:
            base, ext = os.path.splitext(a.shot)
            e.screenshot(f'{base}_{f}{ext}', a.scale)
    if a.shot:
        e.screenshot(a.shot, a.scale)
    if a.wav:
        e.save_wav(a.wav)
    if a.dump_wram:
        with open(a.dump_wram, 'wb') as fh:
            fh.write(bytes(e.wram))


if __name__ == '__main__':
    main()

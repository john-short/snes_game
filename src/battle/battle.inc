; ---------------------------------------------------------------------------
; Battle system RAM and constants. Battlers are stored as parallel word arrays
; indexed by slot*2: slots 0-3 party, 4-7 enemies.
; ---------------------------------------------------------------------------
NB = 8
MAX_LEVEL = 50
NB_PARTY = 4
SLOT_ENEMY = 4

; b_flags
BF_PRESENT = $0001
BF_ALIVE   = $0002
BF_ENEMY   = $0004
BF_BOSS    = $0008
BF_UNDEAD  = $0010
BF_GONE    = $0020      ; enemy picture erased
BF_BEAST   = $0040      ; claws or beak: its attack plays SFX_CLAW, not SFX_THUD
BF_BLADE   = $0080      ; sword or cutlass: its attack plays SFX_SLASH (enemy data flag 8)
BF_PHASE   = $0100      ; its second AI table (ai2, half HP) is in use: the change was shown (BtPhaseSignal)
M7_EYET    = $7E8F90    ; the Warden's eye flare: frames left (FX RAM; BtM7Eye in bt_mode7.asm)
BT_AFADE   = $7E9A04    ; nonzero: the NMI raises the brightness a step every vblank to 15, then clears it (StartBattle)
BT_SONG    = $7E9A00    ; the fight's song, picked by BtInit, started after the fade-in (StartBattle; Ch8 art r38)
BT_MISSM   = $7E8F94    ; plain/physical hits: misses rolled before the animation (bit per slot, $8000 = valid; BtPreRollMiss)
BT_TLDT    = $7E8F96    ; a minor enemy's step-out lunge: its column offset in tiles, 0 = home (BtEnemyTileLunge)
BT_TLDY    = $7E8F9C    ; the step-out's row offset drawn now (BtEnemyCells), 0 = home
BT_TLDYN   = $7E8F9E    ; ... and the one the next BtEnemyCells call draws
BT_FXIMP   = $7E8FA0    ; an Art script's 'impact' op: 1 = resolve now (BtFxWait), 2 = resolved (FX review r19 P2-1)
BD_QD      = $7E8FA2    ; lines the hit quake drops the backdrop this frame (FxQuake; 0 = none, multiples of 4)
BD_SHOW    = $7E8FA4    ; the parallax table BdBuild shows (BD_TBL buffer address)
BD_QKS     = $7E8FA6    ; BD_QTBL was built from this shown table ...
BD_QKD     = $7E8FA8    ; ... shifted this many lines (0 = not built)
BT_POPW    = $7E8FAA    ; extra frames before the next number shows (0; BtHitDrain's caster heal)
BT_CAPHIDE = $7E8F9A    ; frames until the caption closes (BtActionEnd defers MsgHide; MsgShow keeps the box up)
BT_STDEF   = $7E8F98    ; a hit's HP rows go up next frame (BtResolve -> BtFrame; FX review r15 P2-3)
BT_HITNOW  = $7E8F92    ; plain attack: resolve at BtAttackAnim's impact frame (BtImpact; FX RAM)
M7_EYEN    = 28

; b_status
ST_POISON  = $0001
ST_SLEEP   = $0002
ST_BLIND   = $0004
ST_SILENCE = $0008
ST_WEAK    = $0010
ELEM_FIRE  = 2             ; tools/data/datac.py ELEM
ST_SWALLOW = $0020         ; inside the Mire Mother: not drawn, enemies can't target, digested each round; fire on any enemy frees

; b_buff
BU_ATK     = $0001
BU_DEF     = $0002
BU_DOWN    = $0004      ; agi + def down
BU_GUARD   = $0008

; commands
CMD_FIGHT = 0
CMD_ART   = 1
CMD_ITEM  = 2
CMD_GUARD = 3
CMD_RUN   = 4
CMD_SING  = 5             ; the Warden's last phase: Mira sings the next verse (bt_rule RULE_SING)
CMD_NONE  = $FF

; bt_rule: the formation's end rules (FormationTable+3, enemies.py F())
RULE_WIN   = $0007          ; won once this many enemies are down (0 = all)
RULE_STOP  = $0008          ; won when the first enemy drops to 25% HP
RULE_SING  = $0010          ; Mira's only command is Sing; the others hold; enemies don't act
RULE_QUIET = $0020          ; no fanfare, EXP or gold: the script carries on
BFL_NOFLEE = $0100          ; bt_bflags: a scripted story fight (StartBattle A bit 14): Run is refused like a boss's
RULE_STOPPED = $0040        ; set at run time: the stop sequence (FX_STOP) has played
RULE_LAMP  = $0080          ; the first enemy lights a lamp at half HP: weak to light, +25% attack (Corvane's duel)
RULE_LIT   = $0100          ; set at run time: the lamp is lit

; targets: 0-6 slot, or one of these
TGT_ALL_ENEMIES = $10
TGT_ALL_PARTY   = $11

; enemy record offsets (EnemyTable, 32 bytes)
EN_HP = 0
EN_ATK = 4
EN_DEF = 6
EN_MAG = 8
EN_RES = 10
EN_AGI = 12
EN_XP = 14
EN_GOLD = 16
EN_DROP = 18
EN_RATE = 19
EN_WEAK = 20
EN_RESIST = 21
EN_GFX = 22
EN_FLAGS = 23
EN_AI = 24
EN_LEVEL = 26
EN_AI2 = 30

; art record offsets (ArtTable, 8 bytes)
AR_LP = 0
AR_KIND = 1
AR_POWER = 2
AR_ELEM = 4
AR_TARGET = 5
AR_STATUS = 6
AR_USER = 7
AK_MAGIC = 0
AK_HEAL = 1
AK_BUFF = 2
AK_DEBUFF = 3
AK_STATUS = 4
AK_REVIVE = 5
AK_PHYS = 6
AK_DRAIN = 7

; item record offsets (ItemTable, 8 bytes)
IT_PRICE = 0
IT_TYPE = 2
IT_KIND = 3
IT_POWER = 4
IT_P2 = 6
IT_USERS = 7

; VRAM in battle
BT_ENEMY_TILE0 = 640                 ; first BG tile for enemy pictures (1-639 are the backdrop's)
OBJ_DIGIT0 = 128                     ; battle OBJ tiles (see tools/art/battle_obj.py)
OBJ_MISS = 138
OBJ_CURSOR = 160
OBJ_SPARK = 162
OBJ_SLASH = 170
OBJ_MARK = 204
OBJ_SHADOW = 192                      ; 8x8 left, middle (repeat), right
PAL_UI = 7                           ; sprite palette for cursor / white digits
POSE_IDLE = 0
BT_STRIKE_X = 116         ; hero centre x at the strike (BtAttackAnim dash; sprite review r4). r5 P1-1: was 150,
                          ; inside Mira's slot (160): runners now stop 30 px in front of her body
POSE_READY = 1
POSE_WINDUP = 2
POSE_STRIKE = 3
POSE_CAST = 4
POSE_HURT = 5
POSE_KO = 6
POSE_VICTORY = 7
POSE_GUARD = 8
POSE_WEAK = 9
POSE_BREATH = 10                     ; idle, chest down (BtMemberPose alternates it with idle)
POSE_SMEAR = 11                      ; mid-swing with the weapon blur (bank $F1 frames, battle party r3)
POSE_FOLLOW = 12                     ; follow-through after the hit
POSE_VICTORY2 = 13                   ; victory pump (BtMemberPose alternates it with POSE_VICTORY)
PAL_HURT = 5                         ; sprite palette 5: grey digits for resisted hits (was the red hurt palette)
PAL_DIGIT_GREY = PAL_HURT
; Command memory (playtest p04 #13: picking the same move and foe every turn was tedious, so he hit whoever
; the cursor started on). Long WRAM, a word per party slot (index = member * 2), cleared by BtInit:
BTM_CMD = $7EA648            ; command row picked last (Run is not kept)
BTM_ART = $7EA650            ; Art id + 1 picked last (0 none)
BTM_ITEM = $7EA658           ; item id + 1 picked last (0 none); must follow BTM_ART by 8 (BtListMemX)
BTM_FOE = $7EA660            ; foe slot * 2 aimed at last (0 none): the cursor starts there, or on the next
BTM_END = $7EA66C            ; living foe after it (BtNextFoe0); the clear covers SAY_TALL/AUTO_TAG ($A668/$A66A, game.inc) too

PAL_FX = 6                           ; sprite palette for green digits / effects

.virtual $1800
b_flags:   .res 16
b_id:      .res 16
b_hp:      .res 16
b_mhp:     .res 16
b_lp:      .res 16
b_mlp:     .res 16
b_atk:     .res 16
b_def:     .res 16
b_mag:     .res 16
b_res:     .res 16
b_agi:     .res 16
b_luck:    .res 16
b_status:  .res 16
b_buff:    .res 16
b_weak:    .res 16
b_resist:  .res 16
b_cmd:     .res 16
b_arg:     .res 16
b_target:  .res 16
b_x:       .res 16       ; centre x (pixels) for effects
b_y:       .res 16       ; top y (pixels) for numbers
b_tile:    .res 16       ; enemy: first VRAM tile; party: sprite sheet id
b_w:       .res 16       ; enemy picture size (tiles)
b_h:       .res 16
b_tx:      .res 16       ; enemy picture position (tiles)
b_ty:      .res 16
b_ai:      .res 16
b_ai2:     .res 16
b_speed:   .res 16
b_xp:      .res 16
b_gold:    .res 16
b_drop:    .res 16       ; item | rate << 8
b_gfx:     .res 16
b_pose:    .res 16       ; party: sprite frame
b_offx:    .res 16       ; party: x offset (step forward / shake)
b_blink:   .res 16       ; frames left blinking
b_hit:     .res 16       ; party: hit reaction timer (shake, red tint, hurt pose)
b_upl:     .res 16       ; party: frame in VRAM
b_charm:   .res 16       ; party: charm effect id
b_tick:    .res 16       ; turns asleep etc.
b_fade:    .res 16       ; enemy death fade timer
b_flash:   .res 16       ; enemy hit flash timer
b_fly:     .res 16       ; enemy: picture hovers (small shadow drawn below)
b_fdur:    .res 16       ; enemy: frames of its scanline dissolve (bt_fx.asm FxShred; 0 = none)
b_fmode:   .res 16       ; enemy: dissolve order (0 random, 1 top down, 2 bottom up); FM_BOSS = boss death pending
b_end:
; enemy slots reuse b_upl (party-only: the member's frame in VRAM): a swinging part below line lo (px from
; the picture top), shear k = hi (bt_motion pendulum; battle RAM is full to $1DF0)
b_pend = b_upl

bt_form:     .res 2
bt_round_x:  .res 2     ; BtEndRound's loop index
bt_bflags:   .res 2
bt_result:   .res 2
bt_order:    .res 16
bt_norder:   .res 2
bt_cur:      .res 2      ; acting battler * 2
bt_member:   .res 2      ; party member choosing a command * 2
bt_cursor:   .res 2
bt_top:      .res 2
bt_list:     .res 64     ; ids of list entries (words)
bt_list_n:   .res 2
bt_sel:      .res 2      ; generic selection result
bt_choice:   .res 2      ; art / item chosen in a sub-menu
bt_msg:      .res 64     ; message buffer (zero terminated)
bt_msg_len:  .res 2
bt_xp_sum:   .res 4
bt_gold_sum: .res 2
bt_drop_item: .res 2
bt_drop_list: .res 8
bt_frame:    .res 2
bt_backdrop: .res 2
bt_kind:     .res 2      ; action being resolved: art kind
bt_power:    .res 2
bt_elem:     .res 2
bt_tgtmode:  .res 2
bt_stat:     .res 2
bt_dmg:      .res 2
bt_ntargets: .res 2
bt_targets:  .res 16
bt_heal:     .res 2      ; nonzero: numbers shown as healing (green)
bt_flash_slot: .res 2
bt_flash_t:  .res 2
bt_fade_slot: .res 2
bt_fade_t:   .res 2
bt_runs:     .res 2
bt_temp:     .res 8
pop_x:       .res 16     ; damage number popups (8)
pop_y:       .res 16
pop_val:     .res 16
pop_t:       .res 16
pop_pal:     .res 16
fx_kind:     .res 2      ; 0 none, 1 slash, 2 sparkle
fx_t:        .res 2
fx_x:        .res 16
fx_y:        .res 16
fx_n:        .res 2
cursor_x:    .res 2
cursor_y:    .res 2
cursor_on:   .res 2
bt_canlose:  .res 2      ; bit 15: losing returns to the script
bt_tname:    .res 2      ; target shown in the message bar (+1)
bt_gain:     .res 10     ; level-up gains: hp, lp, str, def, mag
bt_active:   .res 2      ; member highlighted in the status box ($FFFF none)
bt_mcur:     .res 2      ; menu cursor position (col | row << 8), 0 = none, $FFFF = in the command canvas      ; 0 off, 1 pointing left (enemy), 2 pointing right (party)
bt_dlock:    .res 2      ; nonzero: ignore the d-pad until it is released (held from the field)
bt_lcur:     .res 2      ; list row whose cursor is drawn ($FFFF none)
bt_ccur:     .res 2      ; row of the cursor drawn in the command canvas ($FFFF none)
m7_t:        .res 2      ; Mode 7 battle (bt_mode7.asm): animation clock
m7_punch:    .res 2      ; frames left of the zoom-in punch (an enemy acts)
m7_fall:     .res 2      ; frames since the lens fell (0 = standing)
m7_inv:      .res 2      ; 1 / zoom, 8.8
m7_ang:      .res 2      ; angle, 256 a turn
m7_s0:       .res 2      ; BtM7Tick scratch (runs inside WaitFrame, so no t0-t7)
m7_s1:       .res 2
m7_s2:       .res 2
m7_s3:       .res 2
m7_fz:       .res 2      ; FX op m7jolt: signed zoom-in (1/zoom offset, 8.8), eases back to 0
m7_fa:       .res 2      ; and signed angle offset (256 a turn)
m7_fd:       .res 2      ; ease: each frame both lose 1/2^m7_fd of themselves
bt_try:      .res 2      ; BtRandomPartyTarget: tries left before a swallowed member may be picked
bt_avg_lv:   .res 2      ; victory: the formation's average enemy level (XP gap scale, BtGainXp)
bt_xp_mem:   .res 4      ; victory: one member's share of bt_xp_sum after the gap scale
bt_crit:     .res 2      ; nonzero: the hit being resolved is a critical (gold number, burst, freeze)
bt_rule:     .res 2      ; RULE_* of the formation
bt_verse:    .res 2      ; verses sung (RULE_SING)
; battle FX engine (bt_fx.asm)
fx_on:       .res 2      ; a script runs
fx_pc:       .res 2      ; script pointer (bank FX_BANK)
fx_wait:     .res 2
fx_ret:      .res 2      ; 'sub' return address (0 = none)
fx_slot:     .res 2      ; battler*2 a death script works on
fx_add:      .res 2      ; CGADSUB for the tint (0 = no tint)
fx_cgw:      .res 2      ; CGWSEL for the tint
fx_cr:       .res 6      ; fixed colour r, g, b (8.8)
fx_cd:       .res 6      ; per-frame change (8.8, signed)
fx_ct:       .res 6      ; target (0-31)
fx_cn:       .res 2      ; frames of the ramp left
fx_coff:     .res 2      ; nonzero: colour math off when the ramp ends
fx_qa:       .res 2      ; quake amplitude, frames
fx_qt:       .res 2
fx_mos:      .res 2      ; mosaic size (8.8), step, frames
fx_mosd:     .res 2
fx_mosn:     .res 2
fx_cyc:      .res 2      ; fire colour cycling on
fx_flt:      .res 2      ; white flash frames, strength
fx_fls:      .res 2
fx_wk:       .res 2      ; window shape (W_* in battle_fx.py), its parameters, its clock
fx_wp1:      .res 2
fx_wp2:      .res 2
fx_wt:       .res 2
fx_wbuf:     .res 2      ; window table buffer offset (0 / $400)
fx_wva:      .res 2      ; wave amplitude (8.8), frames left, phase
fx_wvn:      .res 2
fx_wvp:      .res 2
fx_racc:     .res 2      ; rays: the x offset at line 76 for the second half's build
fx_wvt:      .res 2      ; amplitude FX_WAVET was built for ($FFFF: none)
fx_snk:      .res 2      ; sink: current px (8.8), step, frames
fx_snkd:     .res 2
fx_snkn:     .res 2
fx_pk:       .res 2      ; paltint: frame, frames, colour (BGR555)
fx_pn:       .res 2
fx_pcol:     .res 2
fx_blend:    .res 2
fx_vb1:      .res 2      ; BG1/BG2 VOFS before the quake
fx_vb2:      .res 2
fx_lim:      .res 2      ; window lines drawn (160 in battle, 224 for the entry wipe)
fx_s:        .res 32     ; FX scratch (FxTick runs inside BtFrame: t0-t7 belong to callers)
fx_shacc:    .res 2      ; FxShredLines: line position down the picture (8.8 of 0-256)
fx_shstp:    .res 2      ; and its step per line (65535 / lines)
fx_shrun:    .res 2      ; and the open run of hidden lines (its first line, $FFFF none)
bt_vexp:     .res 2      ; victory panel (BtVicPanel): EXP and gold shown while counting up
bt_vgold:    .res 2
bt_vxt:      .res 2      ; EXP to show (bt_xp_sum capped at 65535)
bt_vlv:      .res 8      ; each party slot's level before the EXP
bt_vgain:    .res 40     ; per slot: HP, LP, Str, Def, Mag gained over all its level-ups
bt_varts:    .res 24     ; per slot: up to 3 arts learned (ids)
bt_vnart:    .res 8      ; per slot: arts learned
bt_vline:    .res 2      ; panel line being written
; enemy motion (bt_motion.asm; EmBuild runs inside WaitFrame, so its own scratch, no t0-t7)
b_shk:       .res 16     ; per slot: frames left of the hit shake
em_y0:       .res 16     ; per enemy slot: first scanline of its band
em_y1:       .res 16     ; one past the last scanline (0 = no band)
em_bot:      .res 16     ; picture bottom (scanline)
em_th1:      .res 16     ; breathing: lines more than th1 / th2 above the bottom rise 1 / 2 px
em_th2:      .res 16
em_hv:       .res 16     ; BG1HOFS delta (lunge, shake)
em_fv:       .res 16     ; hover bob (BG1VOFS delta) for flyers
em_mode:     .res 16     ; 0 breathe, 1 hover, 2 pendulum (th1 = pivot line, fv = signed k * swing)
em_t:        .res 2
em_buf:      .res 2
em_y:        .res 2
em_h:        .res 2
em_v:        .res 2
em_rh:       .res 2
em_rv:       .res 2
em_cnt:      .res 2
em_s0:       .res 2
em_s1:       .res 2
em_s2:       .res 2
em_sig:      .res 2      ; hash of last frame's bands and offsets (skip the rebuild when equal)
em_ok:       .res 2      ; nonzero once a table was built this battle
bt_upl_busy: .res 2      ; BtDrawMember: a party frame was queued this video frame
bt_ram_end:
.endv
.assert bt_ram_end <= $1E00, "battle RAM overflows into stack"

; battle FX in bank $7E (bt_fx.asm): $7E8000-$7E8FFF
FX_WTBL  = $7E8000                   ; ch6 window tables, two 899-byte buffers ($8000, $8400)
FX_PART  = $7E8800                   ; particle arrays (FXN words each)
FX_WAVEH = $7E8C00                   ; per-line BG1 HOFS add (signed bytes, 224), read by the motion hook
FX_WAVEV = $7E8D00                   ; per-line BG1 VOFS add (signed bytes, 224)
FM_BOSS  = $4000                     ; b_fmode: a scripted dissolve (no palette work, erased at the end)
FM_PEND  = $2000                     ; b_fmode: boss death script still to run (BtActionEnd)
FX_HIT_ENEMY = 4                     ; HitFxTable entries (battle_fx.py)
FX_HIT_BEAST = 5
FX_HIT_GUN = 16                      ; a gun's plain shot (EnemyHitTable)
FX_BURN = 17                         ; a heal burning an undead foe (BtHeal)
FX_PHASE = 18                        ; a boss's half-HP turn (BtPhaseSignal)
FX_HIT_WHEEL = 19                    ; the Wheel Arm's plain blow: a cog thrown at the target (EnemyHitTable)
FX_HIT_CLAW = 20                     ; the Claw Arm's: frost talons fly and rake
FX_HIT_HOOK = 21                     ; the Hook Arm's: the hook swings out on its chain
FX_HIT_WARDEN = 22                   ; the Warden face's: brass shards fly to the target
FX_HIT_CORVANE = 23                  ; Admiral Corvane's thrust: the cut flies from the sabre tip
FX_SLACK   = 24                      ; a win-rule fight's foes left standing go slack and sink (BtWinRest)
FX_CRIT = 6
FX_ITEM = 7
FX_BOSS_IN = 8
FX_BOSS_OUT = 9
FX_VICTORY = 10
FX_SING1 = 11                        ; the Warden's song: verses 1-4 (11-14)
FX_STOP = 15                         ; RULE_STOP: the first enemy's clock stops
ART_SPARK = 12                       ; gamedata.ARTS index (a fire bomb item plays Spark's effect)
BT_BG1MAP = $7E6800                  ; 32x32 BG1 tilemap shadow (2 KB; after mt_tiles, which ends at $7E6200)
BT_POSE1 = $7E9800                   ; per enemy slot (x = slot*2): first VRAM tile of its wind-up pose (0 = no poses)
BT_POSE2 = $7E9840                   ; ... and of its thrust pose (BtPlacePoses, BtEnemyPose; sprite review r7)

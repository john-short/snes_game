"""Scripted driver helpers for ROM tests: tile-precise walking, button taps."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from emu import Emulator

class Driver:
    def __init__(self, rom='build/lantern.sfc', sym='build/lantern.sym', core=None):
        self.e = Emulator(rom, core=core)
        self.sym = json.load(open(sym))
    def r16(self, name, off=0):
        return self.e.read16(self.sym[name] + off)
    def r8(self, name, off=0):
        return self.e.wram[self.sym[name] + off]
    def pos(self):
        return self.r16('actor_tx'), self.r16('actor_ty')
    def wait(self, n):
        self.e.set_buttons(); self.e.run(n)
    # JOY1L bits as the game's pad_held holds them
    PAD_BITS = {'b': 0x8000, 'y': 0x4000, 'select': 0x2000, 'start': 0x1000, 'up': 0x0800,
                'down': 0x0400, 'left': 0x0200, 'right': 0x0100, 'a': 0x0080, 'x': 0x0040,
                'l': 0x0020, 'r': 0x0010}

    def tap(self, b, hold=2, after=6):
        """Press b for at least `hold` frames and until the game loop has read it (pad_held),
        then release until the game has seen the release, then run `after` frames. The game
        reads the pad once per game loop (WaitFrame), so a fixed 2-frame hold was lost
        whenever a loop took longer than 2 frames (lag) and the bot picked the wrong command.
        last_extra = the frames this tap waited past `hold` (playkit's lag meter reads it for taps
        made while a battle menu waits, when the game is surely polling the pad)."""
        e, bit = self.e, self.PAD_BITS[b]
        e.set_buttons(b); e.run(hold)
        extra = 0
        while not self.r16('pad_held') & bit and extra < 30:
            e.run(1); extra += 1
        e.set_buttons()
        k = 0
        while self.r16('pad_held') & bit and k < 30:
            e.run(1); k += 1
        e.run(after)
        self.last_extra = extra

    last_extra = 0
    def step(self, d, n=1, limit=60):
        """walk n tiles in direction d; returns tiles actually moved"""
        moved = 0
        for _ in range(n):
            start = self.pos(); f = 0
            self.e.set_buttons(d)
            while self.pos() == start and f < limit:
                self.e.run(1); f += 1
            if self.pos() == start:
                break
            moved += 1
            # wait until arrived (actor_move == 0)
            self.e.set_buttons()
            f = 0
            while self.r16('actor_move') and f < limit:
                self.e.run(1); f += 1
        self.e.set_buttons(); self.e.run(1)
        return moved
    def face(self, d):
        self.tap(d, hold=1, after=2)
    def shot(self, path, scale=1):
        self.e.screenshot(path, scale)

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
    def tap(self, b, hold=2, after=6):
        self.e.set_buttons(b); self.e.run(hold); self.e.set_buttons(); self.e.run(after)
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

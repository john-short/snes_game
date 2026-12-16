"""Battle and menu text that must fit its canvas (UI review r3 layout, Options help)."""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), '..')
for p in ('tools', 'tools/art', 'tools/data'):
    sys.path.insert(0, os.path.join(ROOT, p))

import font       # noqa: E402
import gamedata as G   # noqa: E402
import datac      # noqa: E402
import enemies as E    # noqa: E402

BTD_PX = 17 * 8      # bt_menu.asm BTD_W: the battle description strip (cols 2-18, clear of the heroes)
MSG_PX = 28 * 8      # bt_draw.asm MsgShow canvas


class BattleText(unittest.TestCase):
    def test_battle_descriptions_fit_strip(self):
        # the battle Item list shows ids 1-49 (bt_menu BtCmdItem), the Arts list every Art
        descs = {k: v for k, v in datac.item_descs().items() if k < 50}
        for v in list(descs.values()) + list(G.ART_DESC.values()):
            self.assertLessEqual(font.text_width(v), BTD_PX, v)

    def test_enemy_messages_fit_bar(self):
        sufs = [' attacks!', " can't use Arts!", ' is fast asleep.', ' stands guard.', ' wakes up!']
        for e in E.ENEMIES:
            for s in sufs:
                self.assertLessEqual(font.text_width(e['name'] + s), MSG_PX, e['name'] + s)


if __name__ == '__main__':
    unittest.main()


class MenuText(unittest.TestCase):
    def test_options_help_fits_box(self):
        # menu_opts.asm help lines print at col 3 in the description window (cols 1-30): cols 3-29
        import re
        src = open(os.path.join(ROOT, 'src/menu/menu_opts.asm')).read()
        helps = re.findall(r'^MStrOpt\w*H: \.db "([^"]*)"', src, re.M)
        self.assertTrue(helps)
        for h in helps:
            self.assertLessEqual(font.text_width(h), 27 * 8 - 4, h)

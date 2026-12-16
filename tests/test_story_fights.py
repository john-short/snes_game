"""Story fights can't be fled (cutscene review r19: the kennel fight could be run from and the story
carried on as if won). Every scripted `battle` goes through OpBattle, which passes StartBattle bit 14;
StartBattle turns it into BFL_NOFLEE and both Run paths refuse it. This guards that wiring, so no
scripted fight needs (or can forget) a per-formation flag. Random encounters (field/world) pass no bit 14."""
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def src(p):
    return open(os.path.join(R, p)).read()


def routine(text, name):
    m = re.search(rf'^{name}:\n(.*?)(?=^[A-Za-z_]\w*:)', text, re.S | re.M)
    assert m, name
    return m.group(1)


def test_opbattle_marks_story_fights():
    body = routine(src('src/field/script.asm'), 'OpBattle')
    i = body.index('jsl StartBattle')
    assert 'ora #$4000' in body[:i], 'OpBattle must pass bit 14 (story fight) to StartBattle'


def test_startbattle_sets_noflee():
    body = routine(src('src/battle/battle.asm'), 'StartBattle')
    assert 'and #$3FFF' in body and 'BFL_NOFLEE' in body


def test_run_paths_refuse_noflee():
    assert 'BFL_NOFLEE' in routine(src('src/battle/bt_menu.asm'), 'BtCmdRun')
    assert 'BFL_NOFLEE' in routine(src('src/battle/bt_action.asm'), 'BtActRun')


def test_random_encounters_stay_escapable():
    for p in ('src/field/field.asm', 'src/field/world.asm'):
        t = src(p)
        for m in re.finditer(r'jsl StartBattle', t):
            assert 'ora #$4000' not in t[max(0, m.start() - 200):m.start()], p

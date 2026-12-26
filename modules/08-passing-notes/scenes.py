"""Module 08 lessons (Kitson ch. VIII): unaccented passing notes in major —
filling a third, the direction rule, the harsh fourth, two in a row, and
the fifths a passing note can make.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules by tests/test_scene_examples.py; every passing note shown is listed in
PASSING_EXAMPLES and checked by tests/test_kitson08.py.

Passing notes sit between the chords (`ChordStaff.note_between`), on the
weak beat — the video says which beat is strong and which weak — and sound
while the other voices hold (`perform_steps`).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/08-passing-notes/scenes.py ThePassingNote -w -l
"""

import numpy as np
from manimlib import FadeIn, FadeOut, Line, VGroup

from theoria.audio import add_events_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, bold, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

KEY = "C"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_UNDER_G = ("C3", "G3", "E4", "G4")  # Ex. 109: G (A) B, I to V
V_OVER_G = ("G2", "G3", "D4", "B4")
I_UNDER_C = ("C3", "G3", "E4", "C5")  # C (B) A, I to IV
IV_UNDER_A = ("F2", "F3", "C4", "A4")
I6_UNDER_G = ("E3", "G3", "C4", "G4")  # G (F) E over two positions of I
I_UNDER_E = ("C3", "G3", "C4", "E4")
I_LOW_G = ("C3", "C4", "E4", "G4")  # G (A B) C and back
I_HIGH_C = ("C3", "G3", "E4", "C5")
I_TRAP = ("C3", "C4", "G4", "E5")  # Ex. 113: E (D) C, I to IV
IV_TRAP = ("F3", "A3", "F4", "C5")  # the alto falls G-F under it: fifths
IV_FIX = ("F3", "C4", "A4", "C5")  # re-arranged: the alto rises G-A
II_PARALLEL = ("D3", "A3", "F4", "A4")  # bass and tenor in fifths from I

CHORD_EXAMPLES = {
    "i-v": {"key": KEY, "chords": [("I", I_UNDER_G), ("V", V_OVER_G)]},
    "i-iv": {"key": KEY, "chords": [("I", I_UNDER_C), ("IV", IV_UNDER_A)]},
    "i6-i": {"key": KEY, "chords": [("I6", I6_UNDER_G), ("I", I_UNDER_E)]},
    "i-i-up": {"key": KEY, "chords": [("I", I_LOW_G), ("I", I_HIGH_C)]},
    "i-i-down": {"key": KEY, "chords": [("I", I_HIGH_C), ("I", I_LOW_G)]},
    "trap": {"key": KEY, "chords": [("I", I_TRAP), ("IV", IV_TRAP)]},
    "fix": {"key": KEY, "chords": [("I", I_TRAP), ("IV", IV_FIX)]},
    "wrong-anyway": {"key": KEY, "chords": [("I", I_HIGH_C), ("ii", II_PARALLEL)], "expect": {"KIT-PAR-5"}},
}

# every passing note shown: (first chord, second chord, voice, passing
# tone(s)) — `expect` lists the passing-note rules it exists to break
PASSING_EXAMPLES = {
    "a-between-i-and-v": {"chords": "i-v", "voice": "soprano", "notes": ("A4",)},
    "b-falling": {"chords": "i-iv", "voice": "soprano", "notes": ("B4",)},
    "d-turning-back": {"chords": "i-iv", "voice": "soprano", "notes": ("D5",), "expect": {"KIT-PASS-STEP"}},
    "harsh-fourth": {"chords": "i6-i", "voice": "soprano", "notes": ("F4",)},  # harsh, but no fault
    "bass-in-thirds": {"chords": "i6-i", "voice": "bass", "notes": ("D3",)},
    "two-up": {"chords": "i-i-up", "voice": "soprano", "notes": ("A4", "B4")},
    "two-down": {"chords": "i-i-down", "voice": "soprano", "notes": ("B4", "A4")},
    "fifths": {"chords": "trap", "voice": "soprano", "notes": ("D5",), "expect": {"KIT-PASS-5"}},
    "re-arranged": {"chords": "fix", "voice": "soprano", "notes": ("D5",)},
    "still-wrong": {"chords": "wrong-anyway", "voice": "soprano", "notes": ("B4",)},
}

VOICES = ("bass", "tenor", "alto", "soprano")
BEAT = 0.8  # seconds per beat
PAIR = {"width": 10.5, "spacing_ss": 14.0, "bounds": (2.6, -2.45)}  # two chords, a passing note between, beat words above


# --- sound and light for notes moving inside a voice ------------------------


def _snapshot(mob):
    return [(m, m.get_fill_color(), m.get_stroke_color()) for m in mob.family_members_with_points()]


def _put_back(saved):
    for m, fill, stroke in saved:
        m.set_fill(fill, recurse=False)
        m.set_stroke(stroke, recurse=False)


def perform_steps(scene, staff, steps, beat=BEAT, last=1.8, color=HIGHLIGHT):
    """Sound chords with notes moving inside a voice, each lit as it sounds.

    `steps` = [(i, {voice: [(pitch, mob), ...]}), ...]: chord i of the staff;
    each listed voice sings its notes one beat each (mob None = the chord's
    own head), the last one held to the end of the step; the other voices
    hold through the step. A step without moving voices lasts one beat
    (the final step `last` seconds)."""
    events, cues, t = [], [], 0.0
    for k, (i, lines) in enumerate(steps):
        final = k == len(steps) - 1
        n = max((len(notes) for notes in lines.values()), default=1)
        length = (n - 1) * beat + (last if final else beat)
        held = [v for v in VOICES if v not in lines and staff.chords[i][VOICES.index(v)] is not None]
        if held:
            events.append((t, tuple(staff.chords[i][VOICES.index(v)] for v in held), length * 0.97))
        for notes in lines.values():
            for b, (pitch, _) in enumerate(notes):
                end = t + (b + 1) * beat if b < len(notes) - 1 else t + length
                events.append((t + b * beat, (pitch,), (end - t - b * beat) * 0.97))
        for b in range(n):
            mobs = [staff.voice(i, v) for v in held]
            for v, notes in lines.items():
                _, mob = notes[min(b, len(notes) - 1)]
                mobs.append(mob if mob is not None else staff.voice(i, v))
            cues.append((t + b * beat, mobs))
        t += length
    add_events_sound(scene, events)
    clock, lit = 0.0, []
    for start, mobs in cues:
        if start > clock + 1e-3:
            scene.wait(start - clock)
            clock = start
        for saved in lit:
            _put_back(saved)
        lit = [_snapshot(m) for m in mobs]
        for m in mobs:
            m.set_color(color)
    scene.wait(max(t - clock, 0.0))
    for saved in lit:
        _put_back(saved)


def play_passing(scene, staff, voice, notes, mobs, i=0, **kwargs):
    """Chord i — the voice's own note on the strong beat, the passing
    note(s) on the weak beat(s) while the others hold — then chord i+1."""
    own = staff.chords[i][VOICES.index(voice)]
    line = [(own, None)] + list(zip(notes, mobs))
    perform_steps(scene, staff, [(i, {voice: line}), (i + 1, {})], **kwargs)


def head_x(mob) -> float:
    return mob[0].get_center()[0]


def beat_marks(scene, staff, xs_kinds, extra=()) -> VGroup:
    """'strong' / 'weak' over the beats, on one line above the music:
    xs_kinds = [(x, 'strong' | 'weak')]."""
    top = max([staff.notes_top()] + [m.get_top()[1] for m in extra])
    group = VGroup()
    for x, kind in xs_kinds:
        text = scene.t(f"{kind}-beat")
        mob = bold(text, 34, INK) if kind == "strong" else words(text, 34, MUTED)
        group.add(mob.move_to(np.array([x, top + 0.45, 0.0])))
    return group


def span(x, y_low, y_high, text=None, color=RED) -> VGroup:
    """A bracket from y_low to y_high at x, labelled on its right."""
    bracket = VGroup(
        Line(np.array([x, y_low, 0]), np.array([x, y_high, 0])),
        Line(np.array([x - 0.12, y_low, 0]), np.array([x, y_low, 0])),
        Line(np.array([x - 0.12, y_high, 0]), np.array([x, y_high, 0])),
    ).set_stroke(color, width=4)
    if text is None:
        return bracket
    label = bold(text, 30, color).next_to(bracket, np.array([1.0, 0.0, 0.0]), buff=0.12)
    return VGroup(bracket, label)


def tag_at(bracket, y, text, color=RED):
    """A bracket's label off the staff lines, at height y under (or over) it."""
    return bold(text, 30, color).move_to(np.array([bracket.get_center()[0] + 0.1, y, 0.0]))


def figured(staff: ChordStaff, i: int, roman: str, color=INK) -> VGroup:
    """A roman numeral under chord i; a trailing inversion figure ('I6/4')
    is stacked small to its right, as printed (ChordStaff.numeral figures)."""
    base = roman.rstrip("0123456789/")
    figure = roman[len(base):].replace("/", " ")
    return staff.numeral(i, base, color=color, figures=figure or None)


def numerals(staff, labels) -> VGroup:
    return VGroup(*(figured(staff, i, label) for i, label in enumerate(labels)))


# ---------------------------------------------------------------------------


class ThePassingNote(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to V, the soprano leaps a third
        self.title(tag=True)
        staff = ChordStaff([I_UNDER_G, V_OVER_G], key=KEY, **PAIR)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "V"])), run_time=0.5)
        leap = staff.arrow(0, 1, "soprano", color=BLUE)
        self.say("leap")
        self.play(FadeIn(leap), run_time=0.3)
        perform_steps(self, staff, [(0, {}), (1, {})], beat=1.3, last=1.6)
        self.settle(0.4)

        # {[2]} Checkpoint: fill the gap with A
        passing = staff.note_between(0, "soprano", "A4")
        self.say("fill")
        self.play(FadeOut(leap), FadeIn(passing, scale=0.8), run_time=0.4)
        play_passing(self, staff, "soprano", ["A4"], [passing])
        self.settle(0.6)

        # {[3]} Checkpoint: strong beat, weak beat — the others hold
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")],
                           extra=[passing])
        self.say("weak")
        self.play(FadeIn(marks), run_time=0.4)
        play_passing(self, staff, "soprano", ["A4"], [passing])
        self.settle(0.6)

        # {[4]} Checkpoint: it passes on — a passing note
        self.say("name")
        line = VGroup(staff.connect(0, 1, "soprano", color=HIGHLIGHT, width=5))
        self.play(FadeIn(line), run_time=0.3)
        play_passing(self, staff, "soprano", ["A4"], [passing])
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class SameDirection(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; falling C (B) A from I to IV
        self.title(tag=True)
        staff = ChordStaff([I_UNDER_C, IV_UNDER_A], key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", "B4")
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")])
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "IV"])), FadeIn(marks), run_time=0.5)
        self.play(FadeIn(passing, scale=0.8), run_time=0.3)
        self.say("fall")
        play_passing(self, staff, "soprano", ["B4"], [passing])
        self.settle(0.4)

        # {[2]} Checkpoint: in by step, out by step, one way
        a = staff.head(0, "soprano")
        b = passing[0].get_center()
        c = staff.head(1, "soprano")
        steps = VGroup(
            Line(a + np.array([0.25, -0.03, 0]), b + np.array([-0.2, 0.03, 0])),
            Line(b + np.array([0.2, -0.03, 0]), c + np.array([-0.25, 0.03, 0])),
        ).set_stroke(GREEN, width=6)
        self.say("through")
        self.play(FadeIn(steps), run_time=0.3)
        play_passing(self, staff, "soprano", ["B4"], [passing])
        self.settle(0.6)

        # {[3]} Checkpoint: a D that leaps away — no passing note
        wrong = staff.note_between(0, "soprano", "D5", color=RED)
        d = wrong[0].get_center()
        bad = VGroup(
            Line(a + np.array([0.25, 0.03, 0]), d + np.array([-0.2, -0.03, 0])),
            Line(d + np.array([0.2, -0.05, 0]), c + np.array([-0.25, 0.06, 0])),
        ).set_stroke(RED, width=6)
        self.play(FadeOut(steps), FadeOut(passing), FadeIn(wrong, scale=0.8), run_time=0.4)
        self.say("wrong")
        self.play(FadeIn(bad), run_time=0.3)
        play_passing(self, staff, "soprano", ["D5"], [wrong])
        self.settle(0.6)

        # {[4]} Checkpoint: one direction
        self.play(FadeOut(VGroup(wrong, bad)), FadeIn(passing), FadeIn(steps), run_time=0.4)
        self.say("rule")
        play_passing(self, staff, "soprano", ["B4"], [passing])
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheHarshFourth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; G (F) E over the bass's E — harsh
        self.title(tag=True)
        staff = ChordStaff([I6_UNDER_G, I_UNDER_E], key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", "F4", color=RED)
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")])
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I6", "I"])), FadeIn(marks), run_time=0.5)
        staff.voice(0, "bass").set_color(RED)
        rub = span(head_x(passing) + 0.4, staff.head(0, "bass")[1], passing[0].get_center()[1], self.t("rub"))
        self.play(FadeIn(passing, scale=0.8), FadeIn(rub), run_time=0.4)
        self.say("harsh")
        play_passing(self, staff, "soprano", ["F4"], [passing])
        staff.voice(0, "bass").set_color(RED)
        self.settle(0.6)

        # {[2]} Checkpoint: the cure — the bass passes too, in thirds
        bass_note = staff.note_between(0, "bass", "D3", color=GREEN)
        good = staff.note_between(0, "soprano", "F4", color=GREEN)
        staff.voice(0, "bass").set_color(INK)
        pair = VGroup(staff.connect(0, 1, "soprano", color=GREEN, width=5), staff.connect(0, 1, "bass", color=GREEN, width=5))
        self.play(FadeOut(VGroup(rub, passing)), FadeIn(good), FadeIn(bass_note, scale=0.8), FadeIn(pair), run_time=0.5)
        self.say("cure")
        own_s, own_b = staff.chords[0][3], staff.chords[0][0]
        perform_steps(self, staff, [(0, {"soprano": [(own_s, None), ("F4", good)], "bass": [(own_b, None), ("D3", bass_note)]}),
                                    (1, {})])
        self.settle(0.6)

        # {[3]} Checkpoint: two parts may pass together
        self.say("together")
        perform_steps(self, staff, [(0, {"soprano": [(own_s, None), ("F4", good)], "bass": [(own_b, None), ("D3", bass_note)]}),
                                    (1, {})])
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TwoInARow(LessonScene):
    def walk(self, chords, notes, key_line, key_hold):
        staff = ChordStaff(chords, key=KEY, **PAIR)
        mobs = [staff.note_between(0, "soprano", p, frac=f) for p, f in zip(notes, (1 / 3, 2 / 3))]
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(mobs[0]), "weak"),
                                         (head_x(mobs[1]), "weak"), (staff.x(1), "strong")], extra=mobs)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "I"])), FadeIn(marks), run_time=0.5)
        self.play(*(FadeIn(m, scale=0.8) for m in mobs), run_time=0.3)
        self.say(key_line)
        play_passing(self, staff, "soprano", notes, mobs)
        self.settle(0.4)
        if key_hold:
            self.say(key_hold)
            play_passing(self, staff, "soprano", notes, mobs)
            self.settle(0.5)
        return staff

    def construct(self):
        # {[1]} Checkpoint: title; G (A B) C over I
        self.title(tag=True)
        self.walk([I_LOW_G, I_HIGH_C], ["A4", "B4"], "up", "hold")
        self.clear_stage()

        # {[2]} Checkpoint: C (B A) G — root down to fifth
        self.walk([I_HIGH_C, I_LOW_G], ["B4", "A4"], "down", None)

        # {[3]} Checkpoint: the narrow licence
        self.caption("only", extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class ThePassingTrap(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to IV, clean as chords
        self.title(tag=True)
        staff = ChordStaff([I_TRAP, IV_TRAP], key=KEY, **PAIR)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "IV"])), run_time=0.5)
        self.say("clean")
        perform_steps(self, staff, [(0, {}), (1, {})], beat=1.3, last=1.6)
        self.settle(0.4)

        # {[2]} Checkpoint: the passing D makes fifths with the alto
        passing = staff.note_between(0, "soprano", "D5", color=RED)
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")],
                           extra=[passing])
        alto_y = staff.head(0, "alto")[1]
        below = staff.staves["treble"].get_bottom()[1] - 0.4
        during = span(head_x(passing) + 0.4, alto_y, passing[0].get_center()[1])
        after = staff.interval(1, "alto", "soprano", None, color=RED)
        during.add(tag_at(during, below, self.t("fifth")))
        after.add(tag_at(after, below, self.t("fifth")))
        self.play(FadeIn(passing, scale=0.8), FadeIn(marks), run_time=0.4)
        for i in (0, 1):
            staff.voice(i, "alto").set_color(RED)
        self.say("fifths")
        self.play(FadeIn(during), FadeIn(after), run_time=0.4)
        play_passing(self, staff, "soprano", ["D5"], [passing])
        for i in (0, 1):
            staff.voice(i, "alto").set_color(RED)
        self.settle(0.8)
        self.clear_stage()

        # {[3]} Checkpoint: re-arranged — the alto rises to A
        staff = ChordStaff([I_TRAP, IV_FIX], key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", "D5")
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")],
                           extra=[passing])
        rise = staff.arrow(0, 1, "alto", color=GREEN)
        staff.voice(1, "alto").set_color(GREEN)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "IV"])), FadeIn(marks), FadeIn(passing), run_time=0.5)
        self.say("fix")
        self.play(FadeIn(rise), run_time=0.3)
        play_passing(self, staff, "soprano", ["D5"], [passing])
        staff.voice(1, "alto").set_color(GREEN)
        self.settle(0.6)
        self.clear_stage()

        # {[4]} Checkpoint: wrong chords stay wrong
        staff = ChordStaff([I_HIGH_C, II_PARALLEL], key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", "B4")
        over = staff.staves["bass"].get_top()[1] + 0.45
        fifths = VGroup()
        for i in (0, 1):
            bracket = staff.interval(i, "bass", "tenor", None, color=RED)
            fifths.add(bracket, tag_at(bracket, over, self.t("fifth")))
        for i in (0, 1):
            for v in ("bass", "tenor"):
                staff.voice(i, v).set_color(RED)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["I", "ii"])), FadeIn(passing), run_time=0.5)
        self.say("converse")
        self.play(FadeIn(fifths), run_time=0.3)
        play_passing(self, staff, "soprano", ["B4"], [passing])
        self.settle(0.8)

        # {[5]} Checkpoint: remember
        self.remember()

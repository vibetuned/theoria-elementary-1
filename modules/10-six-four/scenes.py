"""Module 10 lessons (Kitson ch. X): the chord of the six-four — what it
is, the cadential six-four and the closes it decorates, the passing,
auxiliary and arpeggio six-fours, and the warning to be sparing.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules (including the ch. X classification, check_six_four) by
tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/10-six-four/scenes.py TheCadentialSixFour -w -l
"""

import numpy as np
from manimlib import FadeIn, FadeOut, Transform, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.chords import play_chords, play_voice
from theoria.notation.lesson import LessonScene, bold, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

KEY = "C"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_ROOT = ("C3", "G3", "E4", "C5")  # the three positions of I
I_FIRST = ("E3", "G3", "C4", "C5")
I_SECOND = ("G2", "G3", "E4", "C5")
IV_CAD = ("F3", "C4", "F4", "A4")  # IV, I6/4, V, I: the decorated perfect close
I64_CAD = ("G3", "C4", "E4", "G4")
V_CAD = ("G3", "B3", "D4", "G4")
I_CAD = ("C3", "C4", "E4", "G4")
I_HALF = ("C3", "C4", "E4", "G4")  # I, I6/4, V: the decorated half close
I64_HALF = ("G2", "C4", "E4", "G4")
V_HALF = ("G2", "B3", "D4", "G4")
IV_PLAGAL = ("F2", "C4", "F4", "A4")  # IV, IV6/4, I: the decorated plagal close
IV64_PLAGAL = ("C3", "C4", "F4", "A4")
I_PLAGAL = ("C3", "C4", "E4", "G4")
I_PASS = ("C3", "C4", "G4", "E5")  # I, V6/4, I6: bass C-D-E, soprano E-D-C
V64_PASS = ("D3", "B3", "G4", "D5")
I6_PASS = ("E3", "C4", "G4", "C5")
I_AUX = ("C3", "C4", "E4", "G4")  # I, IV6/4, I over a held C
IV64_AUX = ("C3", "C4", "F4", "A4")
I_ARP = ("C3", "C4", "E4", "G4")  # the bass walks C-E-G, then steps to A
I6_ARP = ("E3", "C4", "E4", "G4")
I64_ARP = ("G3", "C4", "E4", "G4")
IV6_ARP = ("A3", "C4", "F4", "C5")
VI_STRAY = ("A2", "C4", "A4", "C5")  # after V6/4: a six-four of no kind

CHORD_EXAMPLES = {
    "positions": {"key": KEY, "connect": False,
                  "chords": [("I", I_ROOT), ("I6", I_FIRST), ("I6/4", I_SECOND)]},
    "cadential": {"key": KEY, "chords": [("IV", IV_CAD), ("I6/4", I64_CAD), ("V", V_CAD), ("I", I_CAD)]},
    "half-close": {"key": KEY, "chords": [("I", I_HALF), ("I6/4", I64_HALF), ("V", V_HALF)]},
    "plagal-close": {"key": KEY, "chords": [("IV", IV_PLAGAL), ("IV6/4", IV64_PLAGAL), ("I", I_PLAGAL)]},
    "passing": {"key": KEY, "chords": [("I", I_PASS), ("V6/4", V64_PASS), ("I6", I6_PASS)]},
    "auxiliary": {"key": KEY, "chords": [("I", I_AUX), ("IV6/4", IV64_AUX), ("I", I_AUX)]},
    "arpeggio": {"key": KEY, "chords": [("I", I_ARP), ("I6", I6_ARP), ("I6/4", I64_ARP), ("IV6", IV6_ARP)]},
    "stray": {"key": KEY, "chords": [("I", I_PASS), ("V6/4", V64_PASS), ("vi", VI_STRAY)], "expect": {"KIT-64-USE"}},
}

CHORD_SECONDS = 1.3


def chords_of(name):
    return [chord for _, chord in CHORD_EXAMPLES[name]["chords"]]


def labels_of(name):
    return [label for label, _ in CHORD_EXAMPLES[name]["chords"]]


def figured(staff: ChordStaff, i: int, roman: str, color=INK) -> VGroup:
    """A roman numeral under chord i; a trailing inversion figure ('I6/4')
    is stacked small to its right, as printed (ChordStaff.numeral figures)."""
    base = roman.rstrip("0123456789/")
    figure = roman[len(base):].replace("/", " ")
    return staff.numeral(i, base, color=color, figures=figure or None)


def numerals(staff, labels) -> VGroup:
    return VGroup(*(figured(staff, i, label) for i, label in enumerate(labels)))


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


def falls(staff, i, voices, color=HIGHLIGHT) -> VGroup:
    """Arrows for the leaning notes of chord i resolving into chord i+1."""
    return VGroup(*(staff.arrow(i, i + 1, v, color=color) for v in voices))


# ---------------------------------------------------------------------------


class TheSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; root in the bass
        self.title(tag=True)
        staff = ChordStaff(chords_of("positions"), key=KEY)
        marks = numerals(staff, labels_of("positions"))
        self.play(FadeIn(staff.frame), run_time=0.4)

        def reveal(i, key):
            staff.voice(i, "bass").set_color(BLUE)
            self.play(FadeIn(staff.chord(i)), FadeIn(marks[i]), run_time=0.4)
            add_pitches_sound(self, staff.pitches(i), duration=1.4)
            self.caption(key)

        reveal(0, "root")

        # {[2]} Checkpoint: third in the bass
        reveal(1, "third")

        # {[3]} Checkpoint: fifth in the bass
        reveal(2, "fifth")

        # {[4]} Checkpoint: a sixth and a fourth above the bass
        sixth = staff.interval(2, "bass", "alto", self.t("sixth"), color=HIGHLIGHT)
        fourth = staff.interval(2, "bass", "soprano", self.t("fourth"), color=HIGHLIGHT, side=-1)
        sixth[-1].shift(np.array([0.0, 0.15, 0.0]))  # the label clear of the bass staff's top line
        for v in ("alto", "soprano"):
            staff.voice(2, v).set_color(HIGHLIGHT)
        marks[2].set_color(HIGHLIGHT)
        self.say("intervals")
        self.play(FadeIn(sixth), FadeIn(fourth), run_time=0.4)
        add_pitches_sound(self, staff.pitches(2), duration=1.6)
        self.settle(0.6)

        # {[5]} Checkpoint: the most restricted chord
        self.say("restricted")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TheCadentialSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the decorated perfect cadence
        self.title(tag=True)
        staff = ChordStaff(chords_of("cadential"), key=KEY, bounds=(2.6, -2.45))  # room for beat words
        marks = numerals(staff, labels_of("cadential"))
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        marks[1].set_color(HIGHLIGHT)
        self.say("close")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.4)

        # {[2]} Checkpoint: the sixth and fourth lean on V
        for v in ("tenor", "alto"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.say("lean")
        play_chords(self, staff, order=[1, 2], seconds=1.6, last=1.8)
        for v in ("tenor", "alto"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.4)

        # {[3]} Checkpoint: 6 falls to 5, 4 falls to 3
        arrows = falls(staff, 1, ("tenor", "alto"))
        self.say("fall")
        self.play(FadeIn(arrows), run_time=0.3)
        play_chords(self, staff, order=[1, 2], seconds=1.6, last=1.8)
        for v in ("tenor", "alto"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.4)

        # {[4]} Checkpoint: the bass note held and doubled
        held = VGroup(staff.connect(1, 2, "bass", color=GREEN, width=6), staff.connect(1, 2, "soprano", color=GREEN, width=6))
        for i in (1, 2):
            for v in ("bass", "soprano"):
                staff.voice(i, v).set_color(GREEN)
        self.say("double")
        self.play(FadeIn(held), run_time=0.3)
        self.settle(0.6)

        # {[5]} Checkpoint: strong beat, weak beat
        beats = beat_marks(self, staff, [(staff.x(1), "strong"), (staff.x(2), "weak")])
        self.say("accent")
        self.play(FadeIn(beats), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class DecoratedCloses(LessonScene):
    def close(self, name, leaning, key):
        staff = ChordStaff(chords_of(name), key=KEY, width=11.0)
        marks = numerals(staff, labels_of(name))
        marks[1].set_color(HIGHLIGHT)
        for v in leaning:
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        arrows = falls(staff, 1, leaning)
        self.say(key)
        self.play(FadeIn(arrows), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        for v in leaning:
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.6)
        return staff

    def construct(self):
        # {[1]} Checkpoint: title; the half close, final V decorated
        self.title(tag=True)
        self.close("half-close", ("tenor", "alto"), "half")
        self.clear_stage()

        # {[2]} Checkpoint: the plagal close, final I decorated
        staff = self.close("plagal-close", ("alto", "soprano"), "plagal")

        # {[3]} Checkpoint: one pattern — the bass holds, the sixth and fourth fall
        held = staff.connect(1, 2, "bass", color=GREEN, width=6)
        self.say("same")
        self.play(FadeIn(held), run_time=0.3)
        play_chords(self, staff, order=[1, 2], seconds=1.6, last=2.0)
        for v in ("alto", "soprano"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class ThePassingSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the bass walks C, D, E
        self.title(tag=True)
        staff = ChordStaff(chords_of("passing"), key=KEY)
        marks = numerals(staff, labels_of("passing"))
        marks[1].set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        walk = VGroup(*(staff.arrow(i, i + 1, "bass", color=BLUE) for i in (0, 1)))
        self.say("walk")
        self.play(FadeIn(walk), run_time=0.3)
        play_voice(self, staff, "bass", seconds=0.8)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.6)
        self.settle(0.4)

        # {[2]} Checkpoint: the soprano answers E, D, C — an exchange
        answer = VGroup(*(staff.arrow(i, i + 1, "soprano", color=HIGHLIGHT) for i in (0, 1)))
        self.say("exchange")
        self.play(FadeIn(answer), run_time=0.3)
        play_voice(self, staff, "soprano", seconds=0.8)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.6)
        self.settle(0.4)

        # {[3]} Checkpoint: between two positions of one chord
        marks[0].set_color(GREEN)
        marks[2].set_color(GREEN)
        self.say("between")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheAuxiliarySixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the bass holds C
        self.title(tag=True)
        staff = ChordStaff(chords_of("auxiliary"), key=KEY)
        marks = numerals(staff, labels_of("auxiliary"))
        marks[1].set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        held = VGroup(*(staff.connect(i, i + 1, v, color=GREEN, width=6) for i in (0, 1) for v in ("bass", "tenor")))
        self.say("still")
        self.play(FadeIn(held), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.4)

        # {[2]} Checkpoint: the upper voices step up and back
        wave = VGroup(*(staff.arrow(i, i + 1, v, color=HIGHLIGHT) for i in (0, 1) for v in ("alto", "soprano")))
        for v in ("alto", "soprano"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.say("wave")
        self.play(FadeIn(wave), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        for v in ("alto", "soprano"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.4)

        # {[3]} Checkpoint: tonic or dominant bass only
        self.say("only")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        for v in ("alto", "soprano"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheArpeggioSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the bass walks its own chord
        self.title(tag=True)
        staff = ChordStaff(chords_of("arpeggio"), key=KEY)
        marks = numerals(staff, labels_of("arpeggio"))
        marks[2].set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        walk = VGroup(*(staff.arrow(i, i + 1, "bass", color=BLUE) for i in (0, 1)))
        self.say("arpeggio")
        self.play(FadeIn(walk), run_time=0.3)
        play_chords(self, staff, order=[0, 1, 2], seconds=1.1, last=1.6)
        self.settle(0.4)

        # {[2]} Checkpoint: leaving the six-four by step
        leave = staff.arrow(2, 3, "bass", color=GREEN)
        self.say("leave")
        self.play(FadeIn(leave), run_time=0.3)
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(0.6)

        # {[3]} Checkpoint: hear the bass line alone, then the whole
        self.say("hear")
        play_voice(self, staff, "bass", seconds=0.8)
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class BeSparing(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a six-four of no kind
        self.title(tag=True)
        staff = ChordStaff(chords_of("stray"), key=KEY)
        marks = numerals(staff, labels_of("stray"))
        staff.chord(1).set_color(RED)
        marks[1].set_color(RED)
        verdict = staff.above(1, self.t("wrong"), color=RED, size=30)
        self.play(FadeIn(staff), FadeIn(marks), FadeIn(verdict), run_time=0.5)
        self.say("stray")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        staff.chord(1).set_color(RED)
        self.settle(0.6)

        # {[2]} Checkpoint: the fix — on to I6, a passing six-four
        fixed = ChordStaff(chords_of("passing"), key=KEY)
        fixed_marks = numerals(fixed, labels_of("passing"))
        fixed.chord(2).set_color(GREEN)
        fixed_marks[2].set_color(GREEN)
        self.play(FadeOut(verdict), Transform(staff.chord(2), fixed.chord(2)), Transform(marks[2], fixed_marks[2]),
                  staff.chord(1).animate.set_color(INK), marks[1].animate.set_color(INK), run_time=0.6)
        self.remove(staff, marks)
        self.add(fixed, fixed_marks)
        walk = VGroup(*(fixed.arrow(i, i + 1, "bass", color=BLUE) for i in (0, 1)))
        self.say("fix")
        self.play(FadeIn(walk), run_time=0.3)
        play_chords(self, fixed, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.6)

        # {[3]} Checkpoint: four kinds, nothing else
        self.say("kinds")
        play_chords(self, fixed, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.8)

        # {[4]} Checkpoint: remember
        self.remember()

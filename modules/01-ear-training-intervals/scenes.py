"""Module 01 lessons (Kitson ch. I): ear-training in the major scale — the
degrees and their names, melodic and harmonic intervals, the intervals
from the tonic, consonance, compound intervals, intervals from the other
degrees, the tritone pair F–B, and the book's own ear-tests.

One idea per video; every word on screen comes from content/<lang>/. No
four-part chords here (so no CHORD_EXAMPLES): single notes and intervals on
one staff, with named noteheads — the lessons that first introduce pitches.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/01-ear-training-intervals/scenes.py TheScaleDegrees -w -l
"""

import numpy as np
from manimlib import LEFT, RIGHT, UP, Arrow, FadeIn, FadeOut, SurroundingRectangle, VGroup

from theoria.audio import add_events_sound, add_pitches_sound, add_sequence_sound
from theoria.notation.lesson import (
    Keyboard,
    LessonScene,
    NoteRow,
    big,
    bracket,
    half_step_count,
    note_on,
    play_row,
    split_list,
    words,
)
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, ORANGE

SCALE = ("C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5")
NAMES = ("tonic", "supertonic", "mediant", "subdominant", "dominant", "submediant", "leading")

# the intervals from the tonic (Ex. 2): upper note, content key
FROM_TONIC = (("D4", "M2"), ("E4", "M3"), ("F4", "P4"), ("G4", "P5"), ("A4", "M6"), ("B4", "M7"), ("C5", "P8"))
CONSONANT = {"M3", "P5", "M6", "P8"}  # ch. I §5 — the 4th is a dissonance


def _row(entries, staff_space: float = 0.42, spacing: float = 3.4, **kwargs) -> NoteRow:
    """A whole-note row with named noteheads (pitches introduced here)."""
    return NoteRow(entries, named=True, duration="whole", staff_space=staff_space, spacing_ss=spacing, **kwargs)


def _two_lines(text: str) -> str:
    """'major 2nd' -> 'major\\n2nd': interval names under narrow columns."""
    return text.replace(" ", "\n", 1)


def _interval_sound(scene, low: str, high: str, step: float = 0.45, hold: float = 0.9):
    """Melodic, then harmonic: the way Kitson's Ex. 2 presents each interval."""
    add_events_sound(scene, [(0.0, (low,), step), (step, (high,), step), (2 * step + 0.05, (low, high), hold)])


def _countdown(scene, seconds: int = 3, y: float = 0.4):
    """Big 3-2-1 in the middle of the stage: the student's turn."""
    for k in range(seconds, 0, -1):
        number = words(str(k), 120, MUTED, weight="BOLD").move_to(np.array([0.0, y, 0.0]))
        scene.add(number)
        scene.wait(1.0)
        scene.remove(number)


# ---------------------------------------------------------------------------


class TheScaleDegrees(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the scale heard once
        self.title()
        row = _row(list(SCALE), staff_space=0.4, spacing=3.4)
        row.place(0.0, 0.85)
        self.play(FadeIn(row), run_time=0.5)
        self.say("hear")
        play_row(self, row, list(SCALE), seconds=0.55)
        self.settle()

        # {[2]} Checkpoint: a number for every step
        numbers = row.labels_under([str(i) for i in range(1, 9)], size=40, color=INK)
        self.say("numbers")
        add_sequence_sound(self, list(SCALE), note_duration=0.45, qpm=60)
        for i in range(8):
            row.notes[i].set_color(HIGHLIGHT)
            self.play(FadeIn(numbers[i], shift=UP * 0.1), run_time=0.25)
            self.wait(0.2)
            row.notes[i].set_color(INK)
        self.settle()

        # {[3]} Checkpoint: the 8th step is the 1st again
        for i in (0, 7):
            row.notes[i].set_color(BLUE)
            numbers[i].set_color(BLUE)
        self.say("octave")
        add_sequence_sound(self, ["C4", "C5"], note_duration=0.8, qpm=60)
        self.wait(1.6)
        add_pitches_sound(self, ["C4", "C5"], duration=1.2)
        self.settle()
        for i in (0, 7):
            row.notes[i].set_color(INK)
            numbers[i].set_color(INK)

        # {[4]} Checkpoint: the seven names, degree by degree
        self.caption("names")
        name = None
        for i, key in enumerate(NAMES):
            new = big(self.t(f"name-{key}"), HIGHLIGHT, 50).move_to(np.array([0.0, -1.75, 0.0]))
            self.clear_caption()
            row.notes[i].set_color(HIGHLIGHT)
            numbers[i].set_color(HIGHLIGHT)
            add_pitches_sound(self, [SCALE[i]], duration=1.0)
            if name is None:
                self.play(FadeIn(new, shift=UP * 0.1), run_time=0.35)
            else:
                self.play(FadeOut(name), FadeIn(new, shift=UP * 0.1), run_time=0.35)
            name = new
            self.caption(key, extra=0.2)
            row.notes[i].set_color(INK)
            numbers[i].set_color(INK)
        self.play(FadeOut(name), run_time=0.3)

        # {[5]} Checkpoint: the two pillars, tonic and dominant
        for i in (0, 4, 7):
            row.notes[i].set_color(BLUE)
            numbers[i].set_color(BLUE)
        self.say("pillars")
        add_sequence_sound(self, ["C4", "G4", "C5", "G4", "C4"], note_duration=0.6, qpm=60)
        self.wait(3.0)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class MelodicAndHarmonic(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; two notes, one distance
        self.title()
        row = _row(["C4", "E4", None, ["C4", "E4"]], staff_space=0.46, spacing=5.0)
        row.place(0.0, 0.7)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[0]), FadeIn(row.notes[1]), run_time=0.5)
        self.say("distance")
        play_row(self, row, ["C4", "E4", None, None], order=[0, 1], seconds=0.9)
        self.settle()

        # {[2]} Checkpoint: one after the other — melodic
        low = min(row.notes[0].get_bottom()[1], row.staff.get_bottom()[1]) - 0.35
        melodic = bracket(row.note_x(0) - 0.35, row.note_x(1) + 0.35, low, self.t("label-melodic"), color=BLUE)
        self.say("melodic")
        self.play(FadeIn(melodic), run_time=0.4)
        play_row(self, row, ["C4", "E4", None, None], order=[0, 1], seconds=0.9, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: both together — harmonic
        harmonic = bracket(row.note_x(3) - 0.5, row.note_x(3) + 0.5, low, self.t("label-harmonic"), color=HIGHLIGHT)
        self.play(FadeIn(row.notes[3]), FadeIn(harmonic), run_time=0.4)
        self.say("harmonic")
        row.notes[3].set_color(HIGHLIGHT)
        add_pitches_sound(self, ["C4", "E4"], duration=1.6)
        self.wait(1.8)
        row.notes[3].set_color(INK)
        self.settle()

        # {[4]} Checkpoint: the same interval either way
        self.say("same")
        add_events_sound(self, [(0.0, ("C4",), 0.7), (0.7, ("E4",), 0.7), (1.6, ("C4", "E4"), 1.4)])
        for i in (0, 1):
            row.notes[i].set_color(BLUE)
            self.wait(0.7)
            row.notes[i].set_color(INK)
        row.notes[3].set_color(HIGHLIGHT)
        self.wait(1.6)
        row.notes[3].set_color(INK)
        self.settle()

        # {[5]} Checkpoint: reckoned upwards, from the lower note
        ghost = note_on(row.staff, "D4", (row.x_ss(0) + row.x_ss(1)) / 2, named=True, color=MUTED)
        third = big(self.t("third"), HIGHLIGHT, 48)
        third.move_to(np.array([(row.note_x(0) + row.note_x(1)) / 2, row.staff.get_top()[1] + 0.5, 0.0]))
        self.play(FadeIn(ghost), FadeOut(melodic), FadeOut(harmonic), run_time=0.4)
        self.say("upwards")
        add_sequence_sound(self, ["C4", "D4", "E4"], note_duration=0.7, qpm=60)
        for k, mob in enumerate((row.notes[0], ghost[0], row.notes[1]), start=1):
            mob.set_color(HIGHLIGHT)
            count = words(str(k), 40, HIGHLIGHT, weight="BOLD")
            count.move_to(np.array([mob.get_center()[0], low - 0.25, 0.0]))
            self.add(count)
            self.wait(0.7)
        self.play(FadeIn(third, scale=1.2), run_time=0.3)
        self.settle(extra=0.8)

        # {[6]} Checkpoint: remember
        self.remember()


class IntervalsFromTheTonic(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the staff
        self.title()
        row = _row([["C4", upper] for upper, _ in FROM_TONIC], staff_space=0.38, spacing=4.4)
        row.place(0.0, 0.75)
        labels = row.labels_under([_two_lines(self.t(f"name-{name}")) for _, name in FROM_TONIC], size=32, color=INK)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)

        # {[2]} Checkpoint: each interval from the tonic, melodic then harmonic
        self.say("tour")
        for i, (upper, _) in enumerate(FROM_TONIC):
            self.play(FadeIn(row.notes[i]), FadeIn(labels[i]), run_time=0.3)
            row.notes[i].set_color(HIGHLIGHT)
            _interval_sound(self, "C4", upper)
            self.wait(1.9)
            row.notes[i].set_color(INK)
        self.settle()

        def family(key, color, letter):
            picked = [i for i, (_, n) in enumerate(FROM_TONIC) if n.startswith(letter)]
            self.say(key)
            self.play(*(row.notes[i].animate.set_color(color) for i in picked),
                      *(labels[i].animate.set_color(color) for i in picked), run_time=0.4)
            for i in picked:
                add_pitches_sound(self, ["C4", FROM_TONIC[i][0]], duration=0.8)
                self.wait(0.8)
            self.settle(extra=0.8)

        # {[3]} Checkpoint: the major ones
        family("major", BLUE, "M")

        # {[4]} Checkpoint: then the perfect ones
        family("perfect", HIGHLIGHT, "P")

        # {[5]} Checkpoint: remember
        self.remember()


class ConsonantAndDissonant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the seven intervals from the tonic
        self.title()
        row = _row([["C4", upper] for upper, _ in FROM_TONIC], staff_space=0.38, spacing=4.4)
        row.place(0.0, 0.55)
        short = split_list(self.t("names"))
        labels = row.labels_under(short, size=36, color=INK)
        self.play(FadeIn(row), FadeIn(labels), run_time=0.5)
        self.say("all")
        add_events_sound(self, [(k * 0.75, ("C4", upper), 0.7) for k, (upper, _) in enumerate(FROM_TONIC)])
        for i in range(len(FROM_TONIC)):
            row.notes[i].set_color(HIGHLIGHT)
            self.wait(0.75)
            row.notes[i].set_color(INK)
        self.settle()

        def family(names, color, key, tag_key, side):
            picked = [i for i, (_, n) in enumerate(FROM_TONIC) if n in names]
            tag = big(self.t(tag_key), color, 40)
            tag.move_to(np.array([side * 3.2, row.staff.get_top()[1] + 0.7, 0.0]))
            self.say(key)
            self.play(*(row.notes[i].animate.set_color(color) for i in picked),
                      *(labels[i].animate.set_color(color) for i in picked), FadeIn(tag), run_time=0.4)
            for i in picked:
                add_pitches_sound(self, ["C4", FROM_TONIC[i][0]], duration=1.0)
                self.wait(1.0)
            self.settle(extra=0.6)

        # {[2]} Checkpoint: the consonant family
        family(CONSONANT, BLUE, "consonant", "label-consonant", -1)

        # {[3]} Checkpoint: the dissonant family
        family({n for _, n in FROM_TONIC} - CONSONANT, ORANGE, "dissonant", "label-dissonant", 1)

        # {[4]} Checkpoint: the fourth, counted a dissonance
        fourth = 2
        ring = SurroundingRectangle(VGroup(row.notes[fourth], labels[fourth]), buff=0.15)
        ring.set_stroke(ORANGE, width=5)
        self.play(FadeIn(ring), run_time=0.4)
        self.say("fourth")
        add_pitches_sound(self, ["C4", "F4"], duration=1.6)
        self.wait(1.8)
        add_pitches_sound(self, ["C4", "F4"], duration=1.4)
        self.settle(extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class CompoundIntervals(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; C up to D, a 2nd
        self.title()
        entries = [["C4", "D4"], ["C4", "D5"], ["C4", "E4"], ["C4", "E5"], ["C4", "G5"]]
        row = _row(entries, staff_space=0.42, spacing=4.6)
        row.place(0.0, 0.9)
        names = row.labels_under([self.t(k) for k in ("name-2", "name-9", "name-3", "name-10", "name-5")], size=40)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[0]), FadeIn(names[0]), run_time=0.4)
        self.say("second")
        _interval_sound(self, "C4", "D4")
        self.wait(1.9)
        self.settle()

        def lift(simple: int, compound: int, low: str, high: str, key: str):
            """The upper note lifted an octave: the compound interval."""
            upper_simple = row.tones(simple)[-1][0].get_center()
            upper_compound = row.tones(compound)[-1][0].get_center()
            arrow = Arrow(upper_simple + RIGHT * 0.45, upper_compound + LEFT * 0.45, buff=0.05,
                          fill_color=BLUE, thickness=4)
            plus = words(self.t("octave"), 32, BLUE, weight="BOLD").next_to(arrow.get_center(), UP + LEFT, buff=0.1)
            row.notes[compound].set_color(BLUE)
            names[compound].set_color(BLUE)
            self.play(FadeIn(row.notes[compound]), FadeIn(arrow), FadeIn(plus), FadeIn(names[compound]), run_time=0.4)
            self.say(key)
            _interval_sound(self, low, high)
            self.wait(1.9)
            self.settle()
            return VGroup(arrow, plus)

        # {[2]} Checkpoint: the D an octave higher — a 9th
        marks = lift(0, 1, "C4", "D5", "ninth")

        # {[3]} Checkpoint: C up to E, then the 10th
        self.play(FadeIn(row.notes[2]), FadeIn(names[2]), run_time=0.3)
        self.say("third")
        _interval_sound(self, "C4", "E4")
        self.wait(1.9)
        self.settle()
        marks.add(lift(2, 3, "C4", "E5", "tenth"))

        # {[4]} Checkpoint: wider ones keep the simple name
        self.play(FadeIn(row.notes[4]), FadeIn(names[4]), run_time=0.3)
        row.notes[4].set_color(HIGHLIGHT)
        names[4].set_color(HIGHLIGHT)
        self.say("simple")
        _interval_sound(self, "C4", "G5")
        self.wait(2.0)
        self.settle(extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class FromTheSecondDegree(LessonScene):
    def compare(self, low: str, given: str, raised: str, small_key: str, large_key: str, high_key: str):
        """D–X in C major beside D–X♯ in D major, with the keyboard counting
        the half steps of each."""
        row = _row([[low, given], None, [low, raised]], staff_space=0.42, spacing=3.6)
        row.place(-3.4, 0.55)
        keyboard = Keyboard("C4", high_key, white_width=0.6, height=2.0)
        keyboard.move_to(np.array([3.6, 0.3, 0.0]))
        heads = VGroup(*(words(self.t(k), 32, c, weight="BOLD").move_to(np.array([row.note_x(i), row.staff.get_top()[1] + 0.75, 0.0]))
                         for k, i, c in (("key-c", 0, INK), ("key-d", 2, BLUE))))
        names = row.labels_under([_two_lines(self.t(small_key)), None, _two_lines(self.t(large_key))], size=30)
        names[2].set_color(BLUE)
        row.notes[2].set_color(BLUE)
        return row, keyboard, heads, names

    def count(self, keyboard, low, high, color):
        keyboard.press(low, color)
        keyboard.press(high, color)
        numbers = half_step_count(keyboard, low, high, color=color, size=32)
        self.play(FadeIn(numbers, lag_ratio=0.15), run_time=0.6)
        return numbers

    def construct(self):
        # {[1]} Checkpoint: title; in C major, D up to F
        self.title()
        row, keyboard, heads, names = self.compare("D4", "F4", "F#4", "name-m3", "name-M3", "C5")
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keyboard), FadeIn(row.notes[0]), FadeIn(heads[0]), run_time=0.5)
        self.say("in-c")
        _interval_sound(self, "D4", "F4")
        numbers = self.count(keyboard, "D4", "F4", HIGHLIGHT)
        self.wait(1.2)
        self.settle()

        # {[2]} Checkpoint: D as a tonic — its 3rd is F sharp
        keyboard.release("D4"), keyboard.release("F4")
        self.play(FadeOut(numbers), FadeIn(row.notes[2]), FadeIn(heads[1]), run_time=0.4)
        self.say("as-tonic")
        _interval_sound(self, "D4", "F#4")
        numbers = self.count(keyboard, "D4", "F#4", BLUE)
        self.wait(1.2)
        self.settle()

        # {[3]} Checkpoint: so D–F is minor
        self.play(FadeIn(names[0]), FadeIn(names[2]), run_time=0.4)
        row.notes[0].set_color(HIGHLIGHT)
        names[0].set_color(HIGHLIGHT)
        self.say("verdict")
        add_events_sound(self, [(0.0, ("D4", "F4"), 1.1), (1.3, ("D4", "F#4"), 1.1), (2.6, ("D4", "F4"), 1.3)])
        row.notes[2].set_color(INK)
        self.wait(1.3)
        row.notes[0].set_color(INK)
        row.notes[2].set_color(BLUE)
        self.wait(1.3)
        row.notes[0].set_color(HIGHLIGHT)
        row.notes[2].set_color(INK)
        self.wait(1.4)
        row.notes[2].set_color(BLUE)
        self.settle()
        self.play(FadeOut(VGroup(row, keyboard, heads, names, numbers)), run_time=0.4)

        # {[4]} Checkpoint: the same with the 7th
        row, keyboard, heads, names = self.compare("D4", "C5", "C#5", "name-m7", "name-M7", "D5")
        row.notes[0].set_color(HIGHLIGHT)
        names[0].set_color(HIGHLIGHT)
        self.play(FadeIn(VGroup(row, keyboard, heads, names)), run_time=0.5)
        self.say("seventh")
        add_events_sound(self, [(0.0, ("D4", "C#5"), 1.2), (1.4, ("D4", "C5"), 1.4)])
        row.notes[0].set_color(INK)
        keyboard.press("D4", BLUE), keyboard.press("C#5", BLUE)
        self.wait(1.4)
        keyboard.release("C#5")
        row.notes[0].set_color(HIGHLIGHT)
        keyboard.press("D4", HIGHLIGHT), keyboard.press("C5", HIGHLIGHT)
        self.wait(1.6)
        self.settle()

        # {[5]} Checkpoint: the method for every degree
        self.caption("method", extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TheOddFourthAndFifth(LessonScene):
    def pair(self, low_perfect, high_perfect, low_odd, high_odd, key_low, key_high, perfect_key, odd_key,
             perfect_caption, odd_caption):
        row = _row([[low_perfect, high_perfect], None, [low_odd, high_odd]], staff_space=0.42, spacing=3.6)
        row.place(-3.4, 0.75)
        keyboard = Keyboard(key_low, key_high, white_width=0.54, height=2.0)
        keyboard.move_to(np.array([3.7, 0.4, 0.0]))
        names = row.labels_under([_two_lines(self.t(perfect_key)), None, _two_lines(self.t(odd_key))], size=30)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keyboard), FadeIn(row.notes[0]), FadeIn(names[0]), run_time=0.5)

        self.say(perfect_caption)
        _interval_sound(self, low_perfect, high_perfect)
        keyboard.press(low_perfect, BLUE), keyboard.press(high_perfect, BLUE)
        numbers = half_step_count(keyboard, low_perfect, high_perfect, color=BLUE, size=32)
        self.play(FadeIn(numbers, lag_ratio=0.15), run_time=0.6)
        self.wait(1.4)
        self.settle()

        keyboard.release(low_perfect), keyboard.release(high_perfect)
        row.notes[2].set_color(HIGHLIGHT)
        names[2].set_color(HIGHLIGHT)
        self.play(FadeOut(numbers), FadeIn(row.notes[2]), FadeIn(names[2]), run_time=0.4)
        self.say(odd_caption)
        _interval_sound(self, low_odd, high_odd)
        keyboard.press(low_odd, HIGHLIGHT), keyboard.press(high_odd, HIGHLIGHT)
        numbers = half_step_count(keyboard, low_odd, high_odd, color=HIGHLIGHT, size=32)
        self.play(FadeIn(numbers, lag_ratio=0.15), run_time=0.6)
        self.wait(1.4)
        self.settle()
        return VGroup(row, keyboard, names, numbers)

    def construct(self):
        # {[1]} Checkpoint: title; a perfect 4th, then F up to B
        self.title()
        first = self.pair("C4", "F4", "F4", "B4", "C4", "C5", "name-P4", "name-A4", "fourths", "f-b")
        self.play(FadeOut(first), run_time=0.4)

        # {[2]} Checkpoint: a perfect 5th, then B up to F
        second = self.pair("C4", "G4", "B4", "F5", "C4", "F5", "name-P5", "name-d5", "fifths", "b-f")
        self.play(FadeOut(second), run_time=0.4)

        # {[3]} Checkpoint: both are the tritone
        row = _row([["F4", "B4"], None, ["B4", "F5"]], staff_space=0.46, spacing=4.4)
        row.place(0.0, 0.95)
        names = row.labels_under([_two_lines(self.t("name-A4")), None, _two_lines(self.t("name-d5"))], size=32)
        self.play(FadeIn(row), FadeIn(names), run_time=0.4)
        self.say("tritone")
        add_events_sound(self, [(0.0, ("F4", "B4"), 1.3), (1.5, ("B4", "F5"), 1.3)])
        for i in (0, 2):
            row.notes[i].set_color(HIGHLIGHT)
            names[i].set_color(HIGHLIGHT)
            self.wait(1.5)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


# Kitson's Ex. 8 (ch. I §8): melodic ear-tests — tonic given, then a tune
EAR_TESTS = (
    ("G", "G4", ("G4", "B4", "C5", "A4", "G4"), ("1", "3", "4", "2", "1")),
    ("G", "G4", ("G4", "D5", "C5", "A4", "B4"), ("1", "5", "4", "2", "3")),
    ("D", "D4", ("G4", "B4", "A4", "F#4", "D4"), ("4", "6", "5", "3", "1")),
    ("A", "A4", ("F#4", "E4", "C#5", "B4", "A4"), ("6", "5", "3", "2", "1")),
)


class DegreeEarTest(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title and how the test works
        self.title()
        self.caption("how", extra=0.5)
        for number, (key, tonic, tune, degrees) in enumerate(EAR_TESTS, start=1):
            # {[2]} Checkpoint: the tonic, the tune, a pause, the answer
            tag = words(f"{number} / {len(EAR_TESTS)}", 34, MUTED).move_to(np.array([5.8, 2.6, 0.0]))
            self.play(FadeIn(tag), run_time=0.2)
            self.caption("question", wait=False)
            add_events_sound(self, [(0.0, (tonic,), 1.4)] + [(2.0 + 0.75 * k, (p,), 0.72) for k, p in enumerate(tune)])
            self.wait(2.0 + 0.75 * len(tune) + 0.8)
            self.caption("again", wait=False)
            add_events_sound(self, [(0.0, (tonic,), 1.0)] + [(1.4 + 0.75 * k, (p,), 0.72) for k, p in enumerate(tune)])
            self.wait(1.4 + 0.75 * len(tune) + 0.6)
            self.caption("pause", wait=False)
            _countdown(self)
            row = _row([tonic, None, *tune], staff_space=0.42, spacing=3.4)
            row.place(0.0, 1.0)
            row.notes[0].set_color(MUTED)
            labels = row.labels_under(["1", None, *degrees], size=44, color=HIGHLIGHT)
            labels[0].set_color(MUTED)
            key_name = words(self.t(f"key-{key}"), 32, MUTED, weight="BOLD")
            key_name.move_to(np.array([-6.4 + key_name.get_width() / 2, 2.6, 0.0]))
            self.play(FadeIn(row), FadeIn(labels), FadeIn(key_name), run_time=0.5)
            play_row(self, row, [tonic, None, *tune], order=[0, 2, 3, 4, 5, 6], seconds=0.75,
                     after=lambda i: MUTED if i == 0 else INK)
            self.wait(1.6)
            self.play(FadeOut(VGroup(row, labels, key_name, tag)), run_time=0.3)

        # {[3]} Checkpoint: the habit
        self.caption("tip", extra=0.5)

        # {[4]} Checkpoint: remember
        self.remember()

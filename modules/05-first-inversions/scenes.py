"""Module 05 lessons (Kitson ch. V): first inversions in the major key —
what an inversion is, the figure 6, the ear-test (root or third in the
bass), doubling, the passing vii°6, 5/3 to 6 on one bass, consecutive
sixth chords, the banned vii°6–V, and the new cadence approaches.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/05-first-inversions/scenes.py ThePassingSixth -w -l
"""

import numpy as np
from manimlib import DOWN, UP, Arrow, FadeIn, FadeOut, VGroup

from theoria.audio import add_chord_sequence_sound, add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import LessonScene, NoteRow, big, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), C major ---
I_ROOT = ("C3", "G3", "E4", "C5")
I6 = ("E3", "G3", "C4", "C5")  # root doubled
I6_THIRD = ("E3", "C4", "G4", "E5")  # bass (the major third) doubled: avoid
V6_LEADING = ("B2", "G3", "D4", "B4")  # leading note doubled: never
IV = ("F3", "A3", "F4", "C5")
II6 = ("F3", "A3", "F4", "D5")
# the passing vii°6 (§6): bass C-D-E, the alto in tenths with it
PASS_I = ("C3", "G3", "E4", "C5")
PASS_VII6 = ("D3", "D4", "F4", "B4")
PASS_I6 = ("E3", "C4", "G4", "C5")
# 5/3 to 6/3 on one bass (§7): the soprano from the 5th to the 6th
SAME_I = ("C3", "C4", "E4", "G4")
SAME_VI6 = ("C3", "C4", "E4", "A4")
SAME_IV = ("F3", "A3", "F4", "C5")
SAME_II6 = ("F3", "A3", "F4", "D5")
# consecutive sixths (§9): bass A-B-C, soprano in sixths, doublings alternate
CONSEC = (("IV6", ("A2", "F3", "C4", "F4")), ("V6", ("B2", "D3", "D4", "G4")), ("vi6", ("C3", "E3", "A3", "A4")))
# vii°6 to V (§15) — and the good direction
VII6 = ("D3", "D4", "F4", "B4")
V_ROOT = ("G2", "D4", "G4", "B4")
# new cadence approaches (§§18-21)
PERFECT = (("ii6", ("F3", "D4", "A4", "D5")), ("V", ("G3", "D4", "G4", "B4")), ("I", ("C3", "E4", "G4", "C5")))
FALSE = (("ii6", ("F2", "A3", "D4", "D5")), ("V", ("G2", "G3", "D4", "B4")), ("vi", ("A2", "E3", "C4", "C5")))
PLAGAL = (("I6", ("E3", "C4", "G4", "G5")), ("IV", ("F3", "C4", "A4", "F5")), ("I", ("C3", "C4", "G4", "E5")))
# the ear-test chords (§4)
QUIZ = ((I6, "I6", "first"), (IV, "IV", "root"), (II6, "ii6", "first"), (I_ROOT, "I", "root"))

CHORD_EXAMPLES = {
    "quiz": {"key": "C", "connect": False, "chords": [("I6", I6), ("IV", IV), ("ii6", II6), ("I", I_ROOT)]},
    "doubling-good": {"key": "C", "connect": False, "chords": [("I6", I6)]},
    "doubled-third": {"key": "C", "connect": False, "chords": [("I6", I6_THIRD)], "expect": {"KIT-DBL-3RD"}},
    "doubled-leading-note": {"key": "C", "connect": False, "chords": [("V6", V6_LEADING)], "expect": {"KIT-DBL-LN"}},
    "passing": {"key": "C", "chords": [("I", PASS_I), ("vii°6", PASS_VII6), ("I6", PASS_I6)]},
    "same-bass-c": {"key": "C", "chords": [("I", SAME_I), ("vi6", SAME_VI6)]},
    "same-bass-f": {"key": "C", "chords": [("IV", SAME_IV), ("ii6", SAME_II6)]},
    "consecutive": {"key": "C", "chords": list(CONSEC)},
    "kills": {"key": "C", "chords": [("vii°6", VII6), ("V", V_ROOT)], "expect": {"KIT-VIIB-V"}},
    # V to vii°6: §15 calls it good; the generic §14 caution (bass leap at
    # a first inversion) still warns
    "v-vii6": {"key": "C", "chords": [("V", V_ROOT), ("vii°6", VII6)]},
    "perfect": {"key": "C", "chords": list(PERFECT)},
    "false": {"key": "C", "chords": list(FALSE)},
    "plagal": {"key": "C", "chords": list(PLAGAL)},
}

CHORD_SECONDS = 1.3


def _countdown(scene, seconds: int = 3, y: float = 0.5):
    """Big 3-2-1 in the middle of the stage: the student's turn."""
    for k in range(seconds, 0, -1):
        number = words(str(k), 120, MUTED, weight="BOLD").move_to(np.array([0.0, y, 0.0]))
        scene.add(number)
        scene.wait(1.0)
        scene.remove(number)


def _play_voices(scene, staff: ChordStaff, voices, seconds: float = 0.9, color=HIGHLIGHT):
    """Sound some voices together across the chords (a two-voice skeleton),
    each chord's notes in those voices lit while they sound."""
    events = [(k * seconds, tuple(staff.chords[k][("bass", "tenor", "alto", "soprano").index(v)] for v in voices),
               seconds * 0.95) for k in range(len(staff.chords))]
    add_events_sound(scene, events)
    for k in range(len(staff.chords)):
        for v in voices:
            staff.voice(k, v).set_color(color)
        scene.wait(seconds)
        for v in voices:
            staff.voice(k, v).set_color(INK)


def _figures(row: NoteRow, i: int, upper: str, colors=(HIGHLIGHT, BLUE), size: float = 40) -> VGroup:
    """Figured-bass digits stacked under column i ('5' over '3')."""
    top = words(upper, size, colors[0], weight="BOLD")
    low = words("3", size, colors[1], weight="BOLD")
    stack = VGroup(top, low).arrange(DOWN, buff=0.08)
    bottom = min(row.staff.get_bottom()[1], row.notes[i].get_bottom()[1])
    stack.move_to(np.array([row.note_x(i), bottom - 0.4 - stack.get_height() / 2, 0.0]))
    return stack


# ---------------------------------------------------------------------------


class TheFirstInversion(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; root position — the root in the bass
        self.title()
        chords = (["C4", "E4", "G4"], ["E4", "G4", "C5"])
        row = NoteRow(list(chords), duration="whole", staff_space=0.46, spacing_ss=9.0)
        row.place(0.0, 0.85)
        labels = row.labels_under([self.t("root-label"), self.t("third-label")], size=36)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[0]), run_time=0.5)
        root = row.tones(0)[0]
        root.set_color(HIGHLIGHT)
        labels[0].set_color(HIGHLIGHT)
        self.play(FadeIn(labels[0]), run_time=0.3)
        self.say("root")
        add_events_sound(self, [(0.0, ("C4",), 0.6), (0.6, ("E4",), 0.6), (1.2, ("G4",), 0.6), (1.9, tuple(chords[0]), 1.4)])
        self.wait(3.4)
        self.settle()

        # {[2]} Checkpoint: the root lifted an octave — E is the bass
        lifted = row.tones(1)[2]
        lifted.set_color(HIGHLIGHT)
        bass = row.tones(1)[0]
        bass.set_color(BLUE)
        labels[1].set_color(BLUE)
        lift = Arrow(root[0].get_center(), lifted[0].get_center(), buff=0.4, fill_color=HIGHLIGHT, thickness=4)
        self.play(FadeIn(row.notes[1]), FadeIn(lift), FadeIn(labels[1]), run_time=0.5)
        self.say("lift")
        add_events_sound(self, [(0.0, ("E4",), 0.6), (0.6, ("G4",), 0.6), (1.2, ("C5",), 0.6), (1.9, tuple(chords[1]), 1.4)])
        self.wait(3.4)
        self.settle()

        # {[3]} Checkpoint: the same chord either way
        self.say("same")
        add_chord_sequence_sound(self, [chords[0], chords[1], chords[0], chords[1]], chord_duration=1.1)
        for i in (0, 1, 0, 1):
            row.notes[i].set_color(HIGHLIGHT)
            self.wait(1.1)
            row.notes[i].set_color(INK)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


SIXTHS = (("I6", ["E4", "G4", "C5"]), ("ii6", ["F4", "A4", "D5"]), ("IV6", ["A3", "C4", "F4"]),
          ("V6", ["B3", "D4", "G4"]), ("vi6", ["C4", "E4", "A4"]), ("vii°6", ["D4", "F4", "B4"]))


class FiguringTheSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; root position, a 3rd and a 5th over the bass
        self.title()
        chords = (["C4", "E4", "G4"], ["E4", "G4", "C5"])
        row = NoteRow(list(chords), duration="whole", staff_space=0.46, spacing_ss=9.0)
        row.place(0.0, 1.0)
        self.play(FadeIn(row), run_time=0.5)
        figures = [_figures(row, 0, "5"), _figures(row, 1, "6")]

        def stack(i, top_index, figure_key):
            tones = row.tones(i)
            tones[0].set_color(MUTED)
            tones[1].set_color(BLUE)
            tones[top_index].set_color(HIGHLIGHT)
            self.play(FadeIn(figures[i], shift=UP * 0.1), run_time=0.4)
            self.say(figure_key)
            pitches = chords[i]
            add_events_sound(self, [(0.0, (pitches[0], pitches[1]), 1.0), (1.2, (pitches[0], pitches[top_index]), 1.0),
                                    (2.4, tuple(pitches), 1.4)])
            self.wait(4.0)
            self.settle()

        stack(0, 2, "root")

        # {[2]} Checkpoint: first inversion, a 3rd and a 6th — figured 6
        stack(1, 2, "sixth")

        # {[3]} Checkpoint: the figure joins the numeral — I6
        names = VGroup(big("I", INK, 54), big("I6", HIGHLIGHT, 54))
        for i, name in enumerate(names):
            name.move_to(np.array([row.note_x(i), figures[i].get_bottom()[1] - 0.5, 0.0]))
        self.play(FadeIn(names), run_time=0.4)
        self.say("name")
        add_chord_sequence_sound(self, list(chords), chord_duration=1.3)
        self.wait(2.6)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: the six first inversions in use
        six = NoteRow([c for _, c in SIXTHS], duration="whole", staff_space=0.4, spacing_ss=4.6)
        six.place(0.0, 0.9)
        numerals = six.labels_under([n for n, _ in SIXTHS], size=40)
        numerals[5].set_color(HIGHLIGHT)
        self.play(FadeIn(six), FadeIn(numerals), run_time=0.5)
        self.say("six")
        add_chord_sequence_sound(self, [c for _, c in SIXTHS], chord_duration=0.8)
        for i in range(len(SIXTHS)):
            six.notes[i].set_color(HIGHLIGHT)
            self.wait(0.8)
            six.notes[i].set_color(INK)
        self.settle(extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class RootOrFirstInversion(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title and how the test works
        self.title()
        self.caption("how", extra=0.5)
        for number, (chord, label, answer) in enumerate(QUIZ, start=1):
            # {[2]} Checkpoint: the chord, its notes from the bass up, the answer
            tag = words(f"{number} / {len(QUIZ)}", 34, MUTED).move_to(np.array([5.8, 2.6, 0.0]))
            self.play(FadeIn(tag), run_time=0.2)
            self.say("question")
            events = [(0.0, tuple(chord), 1.4)] + [(1.7 + 0.6 * k, (p,), 0.6) for k, p in enumerate(chord)]
            events.append((1.7 + 0.6 * 4 + 0.3, tuple(chord), 1.6))
            add_events_sound(self, events)
            self.wait(6.2)
            self.settle(extra=0.0)
            self.caption("pause", wait=False)
            _countdown(self)
            color = BLUE if answer == "root" else HIGHLIGHT
            staff = ChordStaff([chord], width=6.0, center=(-2.8, 0.5), bounds=(2.3, -2.45))
            numeral = staff.numeral(0, label, color=color)
            staff.voice(0, "bass").set_color(color)
            verdict = big(self.t(answer), color, 50).move_to(np.array([3.3, 0.5, 0.0]))
            self.play(FadeIn(staff), FadeIn(numeral), FadeIn(verdict, scale=1.2), run_time=0.5)
            add_events_sound(self, [(0.0, (chord[0],), 0.9), (1.0, tuple(chord), 1.8)])
            self.wait(3.2)
            self.play(FadeOut(VGroup(staff, numeral, verdict, tag)), run_time=0.3)

        # {[3]} Checkpoint: remember
        self.remember()


class DoublingInTheSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the rules stay the same
        self.title(tag=True)
        staff = ChordStaff([I6, I6_THIRD, V6_LEADING])
        numerals = staff.numerals(["I6", "I6", "V6"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(numerals[0]), run_time=0.4)
        self.say("same")
        add_pitches_sound(self, list(I6), duration=1.6)
        self.wait(1.8)
        self.settle()

        def show(i, doubled, color, verdict_key, caption, fade=True):
            if fade:
                self.play(FadeIn(staff.chord(i)), FadeIn(numerals[i]), run_time=0.4)
            for voice in doubled:
                staff.voice(i, voice).set_color(color)
            verdict = staff.above(i, self.t(verdict_key), color=color)
            self.play(FadeIn(verdict), run_time=0.3)
            self.say(caption)
            add_pitches_sound(self, staff.pitches(i), duration=1.6)
            self.wait(1.8)
            self.settle()

        # {[2]} Checkpoint: I6 with the root doubled — good
        show(0, ("alto", "soprano"), GREEN, "good", "root", fade=False)

        # {[3]} Checkpoint: I6 with the bass (the major third) doubled — avoid
        show(1, ("bass", "soprano"), RED, "avoid", "third")

        # {[4]} Checkpoint: V6 — never double the leading note in the bass
        show(2, ("bass", "soprano"), RED, "never", "leading")

        # {[5]} Checkpoint: remember
        self.remember()


class ThePassingSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the bass walks C, D, E
        self.title(tag=True)
        staff = ChordStaff([PASS_I, PASS_VII6, PASS_I6], width=10.5)
        numerals = staff.numerals(["I", "vii°6", "I6"])
        self.play(FadeIn(staff), run_time=0.5)
        steps = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(1, 2, "bass", color=BLUE))
        self.play(FadeIn(steps), run_time=0.3)
        self.say("walk")
        add_chord_sequence_sound(self, [[c[0]] for c in (PASS_I, PASS_VII6, PASS_I6)], chord_duration=0.8)
        for k in range(3):
            staff.voice(k, "bass").set_color(BLUE)
            self.wait(0.8)
        self.settle()

        # {[2]} Checkpoint: I, vii°6, I6
        numerals[1].set_color(HIGHLIGHT)
        self.play(FadeIn(numerals), run_time=0.4)
        self.say("passing")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        for k in range(3):
            staff.voice(k, "bass").set_color(BLUE)
        self.settle()

        # {[3]} Checkpoint: one voice in parallel tenths with the bass
        tenths = VGroup(staff.connect(0, 1, "alto", color=HIGHLIGHT), staff.connect(1, 2, "alto", color=HIGHLIGHT))
        self.play(FadeIn(tenths), run_time=0.3)
        self.say("tenths")
        _play_voices(self, staff, ("bass", "alto"), seconds=1.0)
        for k in range(3):
            staff.voice(k, "alto").set_color(HIGHLIGHT)
            staff.voice(k, "bass").set_color(BLUE)
        self.wait(0.6)
        self.settle(extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class SameBassNewFigure(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; over C — I, then vi6
        self.title(tag=True)
        staff = ChordStaff([SAME_I, SAME_VI6, SAME_IV, SAME_II6])
        numerals = staff.numerals(["I", "vi6", "IV", "ii6"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        held = VGroup(staff.connect(0, 1, "bass", color=BLUE, width=8))
        self.play(FadeIn(held), run_time=0.3)
        self.say("c")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0)
        self.settle()

        # {[2]} Checkpoint: over F — IV, then ii6
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        held.add(staff.connect(2, 3, "bass", color=BLUE, width=8))
        self.play(FadeIn(held[1]), run_time=0.3)
        self.say("f")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.0)
        self.settle()

        # {[3]} Checkpoint: the soprano from the 5th to the 6th
        marks = VGroup(*(staff.interval(i, "bass", "soprano", figure, color=HIGHLIGHT)
                         for i, figure in ((0, "5"), (1, "6"), (2, "5"), (3, "6"))))
        self.play(FadeIn(marks), run_time=0.4)
        self.say("soprano")
        _play_voices(self, staff, ("bass", "soprano"), seconds=1.0)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class ConsecutiveSixths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV6, V6, vi6 over a climbing bass
        self.title(tag=True)
        staff = ChordStaff([c for _, c in CONSEC], width=10.5)
        numerals = staff.numerals([n for n, _ in CONSEC])
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        steps = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(1, 2, "bass", color=BLUE))
        self.play(FadeIn(steps), run_time=0.3)
        self.say("walk")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the soprano in sixths with the bass
        sixths = VGroup(*(staff.interval(i, "bass", "soprano", self.t("sixth"), color=HIGHLIGHT) for i in range(3)))
        self.play(FadeIn(sixths), run_time=0.4)
        self.say("sixths")
        _play_voices(self, staff, ("bass", "soprano"), seconds=1.0)
        self.settle()

        # {[3]} Checkpoint: the doublings change from chord to chord
        self.play(FadeOut(sixths), run_time=0.3)
        doubled = (("tenor", "soprano"), ("tenor", "alto"), ("alto", "soprano"))
        colors = (GREEN, BLUE, GREEN)
        for i, (voices, color) in enumerate(zip(doubled, colors)):
            for v in voices:
                staff.voice(i, v).set_color(color)
        self.say("inner")
        add_chord_sequence_sound(self, [list(c) for _, c in CONSEC], chord_duration=1.3)
        self.wait(3.9)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class NeverVii6ToV(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; vii°6 to V — the one kills the other
        self.title(tag=True)
        staff = ChordStaff([VII6, V_ROOT, V_ROOT, VII6])
        numerals = staff.numerals(["vii°6", "V", "V", "vii°6"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        numerals[1].set_color(RED)
        verdict = staff.above(1, self.t("never"), color=RED)
        self.play(FadeIn(verdict), run_time=0.3)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0, color=RED)
        self.settle()

        # {[2]} Checkpoint: both lead to I
        self.say("why")
        for voice in ("alto", "soprano"):
            staff.voice(0, voice).set_color(HIGHLIGHT)
            staff.voice(1, voice).set_color(HIGHLIGHT)
        add_chord_sequence_sound(self, [list(VII6), list(V_ROOT)], chord_duration=1.4)
        self.wait(2.8)
        self.settle()
        for voice in ("alto", "soprano"):
            staff.voice(0, voice).set_color(INK)
            staff.voice(1, voice).set_color(INK)

        # {[3]} Checkpoint: V to vii°6 is fine
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        numerals[3].set_color(GREEN)
        fine = staff.above(3, self.t("fine"), color=GREEN)
        self.play(FadeIn(fine), run_time=0.3)
        self.say("good")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.0, color=GREEN)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class NewCadenceApproaches(LessonScene):
    def phrase(self, chords, key, first_color=HIGHLIGHT):
        staff = ChordStaff([c for _, c in chords], width=10.5)
        numerals = staff.numerals([n for n, _ in chords])
        numerals[0].set_color(first_color)
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        steps = VGroup(staff.arrow(0, 1, "bass", color=BLUE))
        self.play(FadeIn(steps), run_time=0.3)
        self.say(key)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()
        self.clear_stage()

    def construct(self):
        # {[1]} Checkpoint: title; ii6, V, I
        self.title(tag=True)
        self.phrase(PERFECT, "perfect")

        # {[2]} Checkpoint: ii6, V, vi — into the false close
        self.phrase(FALSE, "false")

        # {[3]} Checkpoint: I6, IV, I — the plagal close
        self.phrase(PLAGAL, "plagal")

        # {[4]} Checkpoint: remember
        self.remember()

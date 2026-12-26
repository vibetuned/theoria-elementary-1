"""Module 03 lessons (Kitson ch. III): the primary triads of the minor key —
the harmonic minor scale, i iv V, the forbidden augmented second, the
cadences in minor, the Tierce de Picardie, and an ear-test.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/03-primary-triads-minor/scenes.py TheTierceDePicardie -w -l
"""

import numpy as np
from manimlib import DOWN, LEFT, FadeIn, FadeOut, VGroup

from theoria.audio import add_chord_sequence_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.lesson import LessonScene, NoteRow, big, play_row, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), A minor ---
V_CADENCE = ("E3", "B3", "E4", "G#4")
I_MINOR = ("A2", "C4", "E4", "A4")
I_PICARDY = ("A2", "C#4", "E4", "A4")  # the same close, third raised
IV_PLAGAL = ("D3", "A3", "F4", "D5")
I_PLAGAL = ("A2", "A3", "E4", "C5")
I_HALF = ("A2", "A3", "E4", "C5")
V_HALF = ("E3", "G#3", "E4", "B4")
IV_SIXTH = ("D3", "A3", "D4", "F4")  # soprano on the 6th degree, F
V_AUG2 = ("E3", "E3", "B3", "G#4")  # soprano F -> G#: the augmented second
V_AROUND = ("E3", "G#3", "B3", "E4")  # soprano F -> E, G# from A in the tenor
I_QUIZ_MINOR = ("A2", "A3", "C4", "E4")  # plagal close after IV_SIXTH
I_QUIZ_PICARDY = ("A2", "A3", "C#4", "E4")

CHORD_EXAMPLES = {
    "perfect": {"key": "a", "chords": [("V", V_CADENCE), ("i", I_MINOR)]},
    "picardy": {"key": "a", "chords": [("V", V_CADENCE), ("I", I_PICARDY)]},
    "plagal": {"key": "a", "chords": [("iv", IV_PLAGAL), ("i", I_PLAGAL)]},
    "imperfect": {"key": "a", "chords": [("i", I_HALF), ("V", V_HALF)]},
    "augmented-second": {"key": "a", "chords": [("iv", IV_SIXTH), ("V", V_AUG2)], "expect": {"KIT-AUG2"}},
    "around-it": {"key": "a", "chords": [("iv", IV_SIXTH), ("V", V_AROUND)]},
    "plagal-minor": {"key": "a", "chords": [("iv", IV_SIXTH), ("i", I_QUIZ_MINOR)]},
    "plagal-picardy": {"key": "a", "chords": [("iv", IV_SIXTH), ("I", I_QUIZ_PICARDY)]},
}

HARMONIC_MINOR = ("A4", "B4", "C5", "D5", "E5", "F5", "G#5", "A5")
A_MAJOR = ("A4", "B4", "C#5", "D5", "E5", "F#5", "G#5", "A5")
CHORD_SECONDS = 1.3


def _countdown(scene, seconds: int = 3, y: float = 0.5):
    """Big 3-2-1 in the middle of the stage: the student's turn."""
    for k in range(seconds, 0, -1):
        number = words(str(k), 120, MUTED, weight="BOLD").move_to(np.array([0.0, y, 0.0]))
        scene.add(number)
        scene.wait(1.0)
        scene.remove(number)


def _figured_sharp(staff: ChordStaff, i: int, color=HIGHLIGHT) -> SmuflGlyph:
    """A figured-bass sharp under chord i's bass note (Bravura glyph, never
    Pango text): 'raise the third above this bass'."""
    sign = SmuflGlyph("accidentalSharp", staff_space=staff.staff_space * 1.3, color=color)
    bottom = min(staff.staves["bass"].get_bottom()[1], staff.voice(i, "bass").get_bottom()[1])
    sign.move_to(np.array([staff.x(i), bottom - 0.45, 0.0]))
    return sign


# ---------------------------------------------------------------------------


class TheHarmonicMinor(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the harmonic minor scale heard
        self.title()
        minor = NoteRow(list(HARMONIC_MINOR), duration="whole", staff_space=0.4, spacing_ss=3.3)
        minor.place(0.0, 0.3)
        major = NoteRow(list(A_MAJOR), duration="whole", staff_space=0.4, spacing_ss=3.3)
        major.place(0.0, 0.3)
        label = words(self.t("label-minor"), 34, MUTED, weight="BOLD")
        label.move_to(np.array([minor.staff.get_left()[0] + label.get_width() / 2, minor.staff.get_top()[1] + 0.95, 0.0]))
        self.play(FadeIn(minor), FadeIn(label), run_time=0.5)
        self.say("hear")
        play_row(self, minor, list(HARMONIC_MINOR), seconds=0.55)
        self.settle()

        # {[2]} Checkpoint: the raised 7th, the leading note
        minor.notes[6].set_color(HIGHLIGHT)
        self.say("raised")
        add_chord_sequence_sound(self, [["G#5"], ["A5"]], chord_duration=0.9)
        self.wait(0.9)
        minor.notes[7].set_color(HIGHLIGHT)
        self.wait(0.9)
        minor.notes[7].set_color(INK)
        self.settle()

        # {[3]} Checkpoint: no key signature holds it — the sharp every time
        self.play(minor.signs(6).animate.scale(1.5), run_time=0.4)
        self.say("sign")
        add_pitches_sound(self, ["G#5"], duration=1.2)
        self.wait(1.4)
        self.play(minor.signs(6).animate.scale(1 / 1.5), run_time=0.3)
        self.settle()

        # {[4]} Checkpoint: the tonic major — 3rd and 6th raised too
        changed = (2, 5)
        major_label = words(self.t("label-major"), 34, BLUE, weight="BOLD").move_to(label.get_center(), aligned_edge=LEFT)
        for i in changed:
            major.notes[i].set_color(BLUE)
        self.play(*(FadeOut(minor.notes[i]) for i in changed), *(FadeIn(major.notes[i]) for i in changed),
                  FadeOut(label), FadeIn(major_label), run_time=0.5)
        self.say("major")
        add_chord_sequence_sound(self, [[p] for p in A_MAJOR], chord_duration=0.5)
        for i in range(8):
            group = major.notes[i] if i in changed else minor.notes[i]
            before = BLUE if i in changed else (HIGHLIGHT if i == 6 else INK)
            group.set_color(BLUE if i in changed else HIGHLIGHT)
            self.wait(0.5)
            group.set_color(before)
        self.settle()

        # {[5]} Checkpoint: back to minor — the 3rd and 6th a half step lower
        for i in changed:
            minor.notes[i].set_color(BLUE)
        self.play(*(FadeOut(major.notes[i]) for i in changed), *(FadeIn(minor.notes[i]) for i in changed),
                  FadeOut(major_label), FadeIn(label), run_time=0.5)
        self.say("lower")
        play_row(self, minor, list(HARMONIC_MINOR), seconds=0.5, keep=True)
        self.settle(extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class MinorPrimaryTriads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the staff
        self.title()
        triads = (["A3", "C4", "E4"], ["D4", "F4", "A4"], ["E4", "G#4", "B4"])
        row = NoteRow(list(triads), duration="whole", staff_space=0.44, spacing_ss=8.0)
        row.place(0.0, 0.9)
        numerals = row.labels_under(["i", "iv", "V"], size=48)
        qualities = VGroup(*(words(self.t(k), 32, c).next_to(numerals[i], DOWN, buff=0.2)
                             for i, (k, c) in enumerate((("minor", BLUE), ("minor", BLUE), ("major", HIGHLIGHT)))))
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)

        def show(i, key, extra=0.0):
            self.play(FadeIn(row.notes[i]), FadeIn(numerals[i]), run_time=0.4)
            self.say(key)
            for tone, pitch in zip(row.tones(i), triads[i]):
                tone.set_color(HIGHLIGHT)
                add_pitches_sound(self, [pitch], duration=0.6)
                self.wait(0.55)
                tone.set_color(INK)
            add_pitches_sound(self, triads[i], duration=1.4)
            self.play(FadeIn(qualities[i]), run_time=0.3)
            self.wait(1.2)
            self.settle(extra=extra)

        # {[2]} Checkpoint: i — a minor triad
        show(0, "i")

        # {[3]} Checkpoint: iv — minor again
        show(1, "iv")

        # {[4]} Checkpoint: V — its third the raised leading note
        show(2, "v")
        sharp_tone = row.tones(2)[1]
        sharp_tone.set_color(HIGHLIGHT)

        # {[5]} Checkpoint: V is the same chord as in the tonic major
        self.say("same")
        add_pitches_sound(self, triads[2], duration=1.6)
        self.wait(1.8)
        self.settle()

        # {[6]} Checkpoint: hear the key: i, iv, V, i
        self.say("hear")
        order = (0, 1, 2, 0)
        add_chord_sequence_sound(self, [triads[i] for i in order], chord_duration=1.0)
        for i in order:
            row.notes[i].set_color(HIGHLIGHT)
            self.wait(1.0)
            row.notes[i].set_color(INK)
        sharp_tone.set_color(HIGHLIGHT)
        self.settle(extra=0.6)

        # {[7]} Checkpoint: remember
        self.remember()


class NoAugmentedSecond(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; iv to V with the soprano F -> G sharp
        self.title(tag=True)
        staff = ChordStaff([IV_SIXTH, V_AUG2, IV_SIXTH, V_AROUND], key="a")
        numerals = staff.numerals(["iv", "V", "iv", "V"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS)
        self.settle()

        # {[2]} Checkpoint: the gap — three half steps in one voice
        staff.voice(0, "soprano").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        leap = staff.arrow(0, 1, "soprano", color=RED)
        self.play(FadeIn(leap), run_time=0.3)
        self.say("gap")
        play_voice(self, staff, "soprano", order=[0, 1], seconds=1.0, color=RED)
        staff.voice(0, "soprano").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        self.settle()

        # {[3]} Checkpoint: forbidden
        verdict = staff.above(1, self.t("forbidden"), color=RED)
        self.play(FadeIn(verdict), run_time=0.3)
        self.say("rule")
        play_voice(self, staff, "soprano", order=[0, 1], seconds=0.9, color=RED)
        staff.voice(0, "soprano").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        self.settle()

        # {[4]} Checkpoint: the way around — F falls to E, G sharp from A
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        moves = VGroup(staff.arrow(2, 3, "soprano", color=GREEN), staff.arrow(2, 3, "tenor", color=GREEN))
        for voice in ("soprano", "tenor"):
            staff.voice(2, voice).set_color(GREEN)
            staff.voice(3, voice).set_color(GREEN)
        self.play(FadeIn(moves), run_time=0.3)
        self.say("good")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, color=HIGHLIGHT)
        for voice in ("soprano", "tenor"):
            staff.voice(2, voice).set_color(GREEN)
            staff.voice(3, voice).set_color(GREEN)
        self.wait(0.5)
        self.settle(extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class MinorCadences(LessonScene):
    def pair(self, chords, labels):
        staff = ChordStaff(chords, key="a", width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(labels)), run_time=0.5)
        return staff

    def construct(self):
        # {[1]} Checkpoint: title; perfect cadence V–i, the leading note rising
        self.title(tag=True)
        staff = self.pair([V_CADENCE, I_MINOR], ["V", "i"])
        rise = staff.arrow(0, 1, "soprano", color=HIGHLIGHT)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("perfect")
        play_chords(self, staff, seconds=1.5, last=2.2)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        play_voice(self, staff, "soprano", seconds=0.9)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: plagal cadence iv–i, A held
        staff = self.pair([IV_PLAGAL, I_PLAGAL], ["iv", "i"])
        held = staff.connect(0, 1, "tenor", color=GREEN, width=8)
        staff.voice(0, "tenor").set_color(GREEN)
        staff.voice(1, "tenor").set_color(GREEN)
        self.play(FadeIn(held), run_time=0.3)
        self.say("plagal")
        play_chords(self, staff, seconds=1.6, last=2.4)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: imperfect cadence — ending on V
        staff = self.pair([I_HALF, V_HALF], ["i", "V"])
        self.say("imperfect")
        play_chords(self, staff, seconds=1.5, last=2.6, color=BLUE, keep=True)
        staff.voice(1, "tenor").set_color(HIGHLIGHT)
        self.wait(0.8)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheTierceDePicardie(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the minor ending
        self.title(tag=True)
        staff = ChordStaff([V_CADENCE, I_MINOR, V_CADENCE, I_PICARDY], key="a")
        numerals = staff.numerals(["V", "i", "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        self.say("minor")
        play_chords(self, staff, order=[0, 1], seconds=1.5, last=2.2)
        self.settle()

        # {[2]} Checkpoint: the same cadence, third raised to C sharp
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        third = staff.voice(3, "tenor")
        third.set_color(HIGHLIGHT)
        numerals[3].set_color(HIGHLIGHT)
        self.say("raised")
        play_chords(self, staff, order=[2, 3], seconds=1.5, last=2.2)
        third.set_color(HIGHLIGHT)
        self.settle()

        # {[3]} Checkpoint: the Tierce de Picardie — minor then major, compared
        self.say("picardy")
        add_pitches_sound(self, list(I_MINOR), duration=1.6)
        staff.light(1, BLUE)
        self.wait(1.8)
        staff.restore(1)
        add_pitches_sound(self, list(I_PICARDY), duration=2.0)
        staff.light(3, HIGHLIGHT)
        self.wait(2.2)
        staff.restore(3)
        third.set_color(HIGHLIGHT)
        self.settle()

        # {[4]} Checkpoint: the old composers never ended minor
        self.caption("history", extra=0.4)

        # {[5]} Checkpoint: the sharp under the bass in figured bass
        sharp = _figured_sharp(staff, 3)
        self.play(FadeOut(numerals), FadeIn(sharp, scale=1.3), run_time=0.4)
        self.say("figure")
        staff.voice(3, "bass").set_color(HIGHLIGHT)
        add_pitches_sound(self, list(I_PICARDY), duration=2.0)
        self.wait(2.2)
        self.settle(extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


QUIZ = (
    ((V_CADENCE, I_PICARDY), ("V", "I"), "major"),
    ((IV_SIXTH, I_QUIZ_MINOR), ("iv", "i"), "minor"),
    ((V_CADENCE, I_MINOR), ("V", "i"), "minor"),
    ((IV_SIXTH, I_QUIZ_PICARDY), ("iv", "I"), "major"),
)


class MinorOrMajorEnding(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title and how the test works
        self.title()
        self.caption("how", extra=0.5)
        for number, (chords, labels, answer) in enumerate(QUIZ, start=1):
            # {[2]} Checkpoint: hear the cadence, answer, check
            tag = words(f"{number} / {len(QUIZ)}", 34, MUTED).move_to(np.array([5.8, 2.6, 0.0]))
            self.play(FadeIn(tag), run_time=0.2)
            self.say("question")
            add_chord_sequence_sound(self, [list(c) for c in chords], chord_duration=1.6)
            self.wait(3.6)
            add_chord_sequence_sound(self, [list(c) for c in chords], chord_duration=1.6)
            self.wait(3.6)
            self.settle(extra=0.0)
            self.caption("pause", wait=False)
            _countdown(self)
            color = HIGHLIGHT if answer == "major" else BLUE
            staff = ChordStaff(list(chords), key="a", width=8.0, center=(-2.6, 0.5), bounds=(2.3, -2.45))
            first = staff.numeral(0, labels[0])
            last = staff.numeral(1, labels[1], color=color)
            verdict = big(self.t(answer), color, 50).move_to(np.array([3.9, 0.5, 0.0]))
            staff.voice(1, "tenor" if chords[1][1][0] == "C" else "alto").set_color(color)
            self.play(FadeIn(staff), FadeIn(first), FadeIn(last), FadeIn(verdict, scale=1.2), run_time=0.5)
            play_chords(self, staff, seconds=1.4, last=2.2, color=color)
            self.wait(0.6)
            self.play(FadeOut(VGroup(staff, first, last, verdict, tag)), run_time=0.3)

        # {[3]} Checkpoint: remember
        self.remember()

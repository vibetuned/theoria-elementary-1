"""Module 04 lessons (Kitson ch. IV): the secondary triads ii and vi in
major, VI in minor — the new half closes, the hidden tritone, the one bad
progression (ii to I), the false cadence in major and minor, exposed
fifths, and the approaches to the full close.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/04-supertonic-submediant/scenes.py TheFalseCadence -w -l
"""

import numpy as np
from manimlib import DOWN, RIGHT, FadeIn, FadeOut, VGroup

from theoria.audio import add_chord_sequence_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LessonScene, NoteRow, big
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
# C major
II = ("D3", "A3", "D4", "F4")
V_AFTER_II = ("G2", "B3", "D4", "G4")
I_AFTER_V = ("C3", "C4", "E4", "G4")
VI = ("A2", "C4", "E4", "C5")
V = ("G2", "D4", "G4", "B4")
I = ("C3", "E4", "G4", "C5")
I_BEFORE = ("C3", "E4", "G4", "C5")
VI_FALSE = ("A2", "C4", "E4", "C5")  # third (C) doubled: the leading note rose to it
II_THIRDS = ("D3", "D4", "F4", "A4")  # alto F, soprano A: a major third
V_THIRDS = ("G2", "D4", "G4", "B4")  # ... both up a tone: G-B (the tritone F-B)
V_APART = ("G2", "D4", "D4", "B4")  # the alto falls instead
IV_EXPOSED = ("F3", "A3", "C4", "F4")
VI_EXPOSED = ("A2", "A3", "C4", "E4")  # bass down a 6th, soprano down: into a 5th
VI_CURED = ("A3", "A3", "C4", "E4")  # bass up a 3rd instead
V_LICENCE = ("G2", "G3", "B3", "D4")  # Kitson's Ex. 54: ii to V into a 5th, allowed
# A minor
V_MINOR = ("E3", "B3", "E4", "G#4")
VI_ROOT_DOUBLED = ("F3", "C4", "F4", "A4")  # every voice climbs: 5ths and 8ves
VI_THIRD_DOUBLED = ("F3", "A3", "C4", "A4")  # the major third A doubled

CHORD_EXAMPLES = {
    "half-closes": {"key": "C", "connect": False, "chords": [("ii", II), ("V", V_AFTER_II), ("vi", VI), ("V", V)]},
    "ii-v": {"key": "C", "chords": [("ii", II), ("V", V_AFTER_II)]},
    "vi-v": {"key": "C", "chords": [("vi", VI), ("V", V)]},
    "tritone": {"key": "C", "chords": [("ii", II_THIRDS), ("V", V_THIRDS)], "expect": {"KIT-TRITONE-STEP"}},
    "tritone-avoided": {"key": "C", "chords": [("ii", II_THIRDS), ("V", V_APART)]},
    "ii-i": {"key": "C", "chords": [("ii", II), ("I", I_AFTER_V)], "expect": {"KIT-II-I"}},
    "ii-v-i": {"key": "C", "chords": [("ii", II), ("V", V_AFTER_II), ("I", I_AFTER_V)]},
    "full-close": {"key": "C", "chords": [("V", V), ("I", I)]},
    "false-close": {"key": "C", "chords": [("V", V), ("vi", VI_FALSE)]},
    "minor-root-doubled": {"key": "a", "chords": [("V", V_MINOR), ("VI", VI_ROOT_DOUBLED)],
                           "expect": {"KIT-PAR-5", "KIT-PAR-8"}},
    "minor-false-close": {"key": "a", "chords": [("V", V_MINOR), ("VI", VI_THIRD_DOUBLED)]},
    "exposed": {"key": "C", "chords": [("IV", IV_EXPOSED), ("vi", VI_EXPOSED)], "expect": {"KIT-EXPOSED-2ND"}},
    "exposed-cured": {"key": "C", "chords": [("IV", IV_EXPOSED), ("vi", VI_CURED)]},
    "licence": {"key": "C", "chords": [("ii", II), ("V", V_LICENCE)]},
    "vi-v-i": {"key": "C", "chords": [("vi", VI), ("V", V), ("I", I)]},
    "i-v-i": {"key": "C", "chords": [("I", I_BEFORE), ("V", V), ("I", I)]},
}

CHORD_SECONDS = 1.3


# ---------------------------------------------------------------------------


class TheSecondaryTriads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the triads on every degree
        self.title()
        triads = (["C4", "E4", "G4"], ["D4", "F4", "A4"], ["E4", "G4", "B4"], ["F4", "A4", "C5"],
                  ["G4", "B4", "D5"], ["A4", "C5", "E5"], ["B4", "D5", "F5"])
        labels = ("I", "ii", "iii", "IV", "V", "vi", "vii°")
        row = NoteRow(list(triads), duration="whole", staff_space=0.38, spacing_ss=4.3)
        row.place(0.0, 0.7)
        numerals = row.labels_under(list(labels), size=44)
        self.play(FadeIn(row), FadeIn(numerals), run_time=0.5)
        self.say("all")
        add_chord_sequence_sound(self, [list(t) for t in triads], chord_duration=0.6)
        for i in range(7):
            row.notes[i].set_color(HIGHLIGHT)
            self.wait(0.6)
            row.notes[i].set_color(INK)
        self.settle()

        def group(indices, color, key):
            for i in indices:
                row.notes[i].set_color(color)
                numerals[i].set_color(color)
            self.say(key)
            add_chord_sequence_sound(self, [list(triads[i]) for i in indices], chord_duration=1.0)
            self.wait(1.0 * len(indices))
            self.settle()

        # {[2]} Checkpoint: the primary triads, already known
        group((0, 3, 4), BLUE, "primary")

        # {[3]} Checkpoint: the secondary triads are minor
        group((1, 2, 5), GREEN, "secondary")

        # {[4]} Checkpoint: ii and vi join now
        self.play(*(numerals[i].animate.scale(1.3).set_color(HIGHLIGHT) for i in (1, 5)),
                  *(row.notes[i].animate.set_color(HIGHLIGHT) for i in (1, 5)), run_time=0.4)
        self.say("new")
        add_chord_sequence_sound(self, [list(triads[1]), list(triads[5])], chord_duration=1.2)
        self.wait(2.4)
        self.settle()

        # {[5]} Checkpoint: iii and vii° wait
        self.play(*(row.notes[i].animate.set_color(MUTED) for i in (2, 6)),
                  *(numerals[i].animate.set_color(MUTED) for i in (2, 6)), run_time=0.4)
        self.say("wait")
        add_chord_sequence_sound(self, [list(triads[2]), list(triads[6])], chord_duration=1.2)
        self.wait(2.4)
        self.settle(extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class NewHalfCloses(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; what a half close is
        self.title(tag=True)
        staff = ChordStaff([II, V_AFTER_II, VI, V])
        numerals = staff.numerals(["ii", "V", "vi", "V"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        self.say("recap")
        staff.light(1, BLUE)
        numerals[1].set_color(BLUE)
        add_pitches_sound(self, list(V_AFTER_II), duration=1.8)
        self.wait(2.0)
        staff.restore(1)
        self.settle()

        # {[2]} Checkpoint: ii to V
        numerals[0].set_color(HIGHLIGHT)
        moves = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(0, 1, "soprano", color=GREEN))
        self.play(FadeIn(moves), run_time=0.3)
        self.say("ii")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[3]} Checkpoint: vi to V
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        numerals[2].set_color(HIGHLIGHT)
        step = staff.arrow(2, 3, "bass", color=BLUE)
        self.play(FadeIn(step), run_time=0.3)
        self.say("vi")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[4]} Checkpoint: four ways into the half close
        self.clear_stage()
        firsts = VGroup(*(big(n, c, 60) for n, c in (("I", INK), ("ii", HIGHLIGHT), ("IV", INK), ("vi", HIGHLIGHT))))
        firsts.arrange(DOWN, buff=0.3)
        board = VGroup(firsts, big("→  V", BLUE, 60)).arrange(RIGHT, buff=1.0).move_to(np.array([0.0, 0.55, 0.0]))
        self.play(FadeIn(board), run_time=0.5)
        self.caption("four", extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheTritoneStep(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; ii to V, alto and soprano climbing in thirds
        self.title(tag=True)
        staff = ChordStaff([II_THIRDS, V_THIRDS, II_THIRDS, V_APART])
        numerals = staff.numerals(["ii", "V", "ii", "V"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        climb = VGroup(staff.arrow(0, 1, "alto", color=RED), staff.arrow(0, 1, "soprano", color=RED))
        self.play(FadeIn(climb), run_time=0.3)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: two major thirds a tone apart — F against B
        thirds = VGroup(staff.interval(0, "alto", "soprano", self.t("third"), color=RED, side=-1),
                        staff.interval(1, "alto", "soprano", self.t("third"), color=RED))
        staff.voice(0, "alto").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        verdict = staff.above(1, self.t("avoid"), color=RED)
        self.play(FadeIn(thirds), FadeIn(verdict), run_time=0.4)
        self.say("tritone")
        add_chord_sequence_sound(self, [["F4", "A4"], ["G4", "B4"], ["F4", "B4"]], chord_duration=1.1)
        self.wait(3.4)
        self.settle()

        # {[3]} Checkpoint: one part goes another way
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        ways = VGroup(staff.arrow(2, 3, "alto", color=GREEN), staff.arrow(2, 3, "soprano", color=GREEN))
        self.play(FadeIn(ways), run_time=0.3)
        self.say("good")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class NeverIIToI(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; ii straight to I
        self.title(tag=True)
        staff = ChordStaff([II, I_AFTER_V, II, V_AFTER_II, I_AFTER_V])
        numerals = staff.numerals(["ii", "I", "ii", "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        staff.light(1, RED)
        numerals[1].set_color(RED)
        verdict = staff.above(1, self.t("bad-label"), color=RED)
        self.play(FadeIn(verdict), run_time=0.3)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0, color=RED, keep=True)
        self.settle()

        # {[2]} Checkpoint: ii leans toward V
        self.say("why")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0, color=RED, keep=True)
        self.settle()

        # {[3]} Checkpoint: the fix — V between them
        self.play(*(FadeIn(staff.chord(i)) for i in (2, 3, 4)), *(FadeIn(numerals[i]) for i in (2, 3, 4)), run_time=0.4)
        numerals[3].set_color(GREEN)
        staff.light(3, GREEN)
        self.say("good")
        play_chords(self, staff, order=[2, 3, 4], seconds=CHORD_SECONDS, last=2.2)
        staff.light(3, GREEN)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheFalseCadence(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V to I, the expected close
        self.title(tag=True)
        staff = ChordStaff([V, I, V, VI_FALSE])
        numerals = staff.numerals(["V", "I", "V", "vi"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        self.say("expected")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0)
        self.settle()

        # {[2]} Checkpoint: V to vi — the bass steps up
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        numerals[3].set_color(HIGHLIGHT)
        up = staff.arrow(2, 3, "bass", color=BLUE)
        self.play(FadeIn(up), run_time=0.3)
        self.say("false")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.2)
        self.settle()

        # {[3]} Checkpoint: its names
        self.say("name")
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle()

        # {[4]} Checkpoint: the leading note rises; the third of vi doubled
        rise = staff.arrow(2, 3, "soprano", color=HIGHLIGHT)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        for voice in ("tenor", "soprano"):
            staff.voice(3, voice).set_color(HIGHLIGHT)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("leading")
        play_voice(self, staff, "soprano", order=[2, 3], seconds=1.0)
        for voice in ("tenor", "soprano"):
            staff.voice(3, voice).set_color(HIGHLIGHT)
        add_pitches_sound(self, list(VI_FALSE), duration=1.8)
        self.wait(2.0)
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class FalseCadenceInMinor(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; VI is major in minor
        self.title(tag=True)
        staff = ChordStaff([V_MINOR, VI_ROOT_DOUBLED, V_MINOR, VI_THIRD_DOUBLED], key="a")
        numerals = staff.numerals(["V", "VI", "V", "VI"])
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.say("major")
        add_pitches_sound(self, ["F3", "A3", "C4"], duration=1.6)
        self.wait(1.8)
        self.settle()

        # {[2]} Checkpoint: the root doubled — every voice climbs
        self.play(FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.4)
        climbs = VGroup(*(staff.arrow(0, 1, v, color=RED) for v in ("bass", "tenor", "alto", "soprano")))
        self.play(FadeIn(climbs), run_time=0.3)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0, color=RED)
        self.settle()

        # {[3]} Checkpoint: consecutive fifths and octaves, marked
        marks = VGroup(*(staff.interval(i, "bass", "tenor", self.t("fifth"), color=RED, side=-1) for i in (0, 1)),
                       *(staff.interval(i, "bass", "alto", self.t("octave"), color=RED) for i in (0, 1)))
        self.play(FadeIn(marks), FadeOut(climbs), run_time=0.4)
        self.say("fifths")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0, color=RED)
        self.settle()

        # {[4]} Checkpoint: the right way — against the bass
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        moves = VGroup(staff.arrow(2, 3, "soprano", color=HIGHLIGHT),
                       *(staff.arrow(2, 3, v, color=GREEN) for v in ("tenor", "alto")),
                       staff.arrow(2, 3, "bass", color=BLUE))
        self.play(FadeIn(moves), run_time=0.3)
        self.say("good")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.2)
        self.settle()

        # {[5]} Checkpoint: the doubled third of VI
        for voice in ("tenor", "soprano"):
            staff.voice(3, voice).set_color(HIGHLIGHT)
        self.say("doubled")
        add_pitches_sound(self, list(VI_THIRD_DOUBLED), duration=2.0)
        self.wait(2.2)
        self.settle(extra=0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class ExposedFifths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV to vi, outer voices falling into a 5th
        self.title(tag=True)
        staff = ChordStaff([IV_EXPOSED, VI_EXPOSED, IV_EXPOSED, VI_CURED])
        numerals = staff.numerals(["IV", "vi", "IV", "vi"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        falls = VGroup(staff.arrow(0, 1, "bass", color=RED), staff.arrow(0, 1, "soprano", color=RED))
        self.play(FadeIn(falls), run_time=0.3)
        self.say("bad")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the exposed 5th, marked
        fifth = staff.interval(1, "bass", "soprano", self.t("fifth"), color=RED)
        verdict = staff.above(1, self.t("inadvisable"), color=RED, size=28)
        self.play(FadeIn(fifth), FadeIn(verdict), run_time=0.4)
        staff.voice(1, "bass").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        self.say("exposed")
        add_chord_sequence_sound(self, [[IV_EXPOSED[0], IV_EXPOSED[3]], [VI_EXPOSED[0], VI_EXPOSED[3]]], chord_duration=1.3)
        self.wait(2.8)
        self.settle()

        # {[3]} Checkpoint: the cure — the bass up a 3rd
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        contrary = VGroup(staff.arrow(2, 3, "bass", color=GREEN), staff.arrow(2, 3, "soprano", color=GREEN))
        self.play(FadeIn(contrary), run_time=0.3)
        self.say("good")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.0)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: the licence — ii to V into a 5th (Ex. 54)
        staff = ChordStaff([II, V_LICENCE], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["ii", "V"])), run_time=0.5)
        falls = VGroup(staff.arrow(0, 1, "bass", color=GREEN), staff.arrow(0, 1, "soprano", color=GREEN))
        fifth = staff.interval(1, "bass", "soprano", self.t("fifth"), color=GREEN)
        verdict = staff.above(1, self.t("allowed"), color=GREEN, size=28)
        self.play(FadeIn(falls), FadeIn(fifth), FadeIn(verdict), run_time=0.4)
        self.say("licence")
        play_chords(self, staff, seconds=1.4, last=2.2)
        self.settle(extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class ApproachingTheFullClose(LessonScene):
    def phrase(self, chords, labels, key, color=HIGHLIGHT, verdict=None):
        staff = ChordStaff(chords, width=11.0)
        numerals = staff.numerals(labels)
        numerals[0].set_color(color)
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        if verdict:
            staff.light(0, color)
            self.play(FadeIn(staff.above(0, self.t(verdict), color=color)), run_time=0.3)
        self.say(key)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2, keep=verdict is not None,
                    color=HIGHLIGHT if verdict is None else color)
        self.settle()
        self.clear_stage()

    def construct(self):
        # {[1]} Checkpoint: title; ii, V, I
        self.title(tag=True)
        self.phrase([II, V_AFTER_II, I_AFTER_V], ["ii", "V", "I"], "ii", color=GREEN)

        # {[2]} Checkpoint: vi, V, I
        self.phrase([VI, V, I], ["vi", "V", "I"], "vi", color=GREEN)

        # {[3]} Checkpoint: I, V, I — avoid
        self.phrase([I_BEFORE, V, I], ["I", "V", "I"], "bad", color=RED, verdict="avoid")

        # {[4]} Checkpoint: the good approaches, listed
        firsts = VGroup(*(big(n, GREEN, 60) for n in ("ii", "IV", "vi"))).arrange(DOWN, buff=0.35)
        close = big("V – I", INK, 60)
        board = VGroup(firsts, close).arrange(RIGHT, buff=1.0).move_to(np.array([0.0, 0.5, 0.0]))
        self.play(FadeIn(board), run_time=0.5)
        self.caption("list", extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()

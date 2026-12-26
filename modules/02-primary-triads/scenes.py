"""Module 02 lessons (Kitson ch. II): the primary triads and four-part
writing — the voices, doubling, spacing, choosing chords, connecting them,
consecutive fifths, and the cadences.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/02-primary-triads/scenes.py DoublingTheRoot -w -l
"""

import numpy as np
from manimlib import DOWN, UP, FadeIn, FadeOut, Line, VGroup

from theoria.audio import add_chord_sequence_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LABEL_SIZE, LessonScene, NoteRow, words
from theoria.notation.staff import STAFF_REFERENCE
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_ROOT = ("C3", "G3", "E4", "C5")  # root doubled
I_ROOT_HIGH = ("C3", "C4", "G4", "E5")  # root doubled, third on top
I_FIFTH = ("C3", "G3", "E4", "G4")  # fifth doubled
I_THIRD = ("C3", "E4", "G4", "E5")  # major third doubled (avoid)
V_LEADING = ("G2", "B3", "D4", "B4")  # leading note doubled (never)
I_WIDE = ("C3", "G3", "C4", "E5")  # alto–soprano more than an octave
I_TENOR_BASS = ("C3", "E4", "G4", "C5")  # tenor–bass a tenth: allowed
I_CROSSED = ("C3", "G4", "E4", "C5")  # tenor above alto
IV_UNDER_C = ("F3", "A3", "F4", "C5")
I_UNDER_G = ("C3", "C4", "E4", "G4")
V_UNDER_G = ("G2", "D3", "B3", "G4")
I_UNDER_E = ("C3", "G3", "C4", "E4")
V_FROM_I = ("G2", "G3", "D4", "B4")
IV_PARALLEL = ("F3", "C4", "F4", "A4")
V_PARALLEL = ("G3", "D4", "G4", "B4")  # every voice up a step: 5ths and 8ves
V_CONTRARY = ("G3", "B3", "D4", "G4")  # upper voices against the bass
V_CADENCE = ("G2", "D4", "G4", "B4")
I_CADENCE = ("C3", "E4", "G4", "C5")
IV_PLAGAL = ("F2", "C4", "F4", "A4")
I_PLAGAL = ("C3", "C4", "E4", "G4")
I_HALF = ("C3", "C4", "E4", "G4")
V_HALF = ("G2", "B3", "D4", "G4")

CHORD_EXAMPLES = {
    "good-doublings": {"key": "C", "connect": False,
                       "chords": [("I", I_ROOT), ("I", I_ROOT_HIGH), ("I", I_FIFTH), ("I", I_TENOR_BASS)]},
    "doubled-third": {"key": "C", "connect": False, "chords": [("I", I_THIRD)], "expect": {"KIT-DBL-3RD"}},
    "doubled-leading-note": {"key": "C", "connect": False, "chords": [("V", V_LEADING)], "expect": {"KIT-DBL-LN"}},
    "too-wide": {"key": "C", "connect": False, "chords": [("I", I_WIDE)], "expect": {"KIT-SPACING"}},
    "crossed": {"key": "C", "connect": False, "chords": [("I", I_CROSSED)], "expect": {"KIT-CROSS"}},
    "melody-choices": {"key": "C", "connect": False, "chords": [
        ("I", I_ROOT), ("IV", IV_UNDER_C), ("I", I_UNDER_G), ("V", V_UNDER_G), ("I", I_UNDER_E)]},
    "i-iv-i": {"key": "C", "chords": [("I", I_ROOT), ("IV", IV_UNDER_C), ("I", I_ROOT)]},
    "i-v-i": {"key": "C", "chords": [("I", I_ROOT), ("V", V_FROM_I), ("I", I_ROOT)]},
    "parallel": {"key": "C", "chords": [("IV", IV_PARALLEL), ("V", V_PARALLEL)],
                 "expect": {"KIT-PAR-5", "KIT-PAR-8"}},
    "contrary": {"key": "C", "chords": [("IV", IV_PARALLEL), ("V", V_CONTRARY)]},
    "perfect": {"key": "C", "chords": [("V", V_CADENCE), ("I", I_CADENCE)]},
    "plagal": {"key": "C", "chords": [("IV", IV_PLAGAL), ("I", I_PLAGAL)]},
    "imperfect": {"key": "C", "chords": [("I", I_HALF), ("V", V_HALF)]},
}

CHORD_SECONDS = 1.3


def _numerals(staff: ChordStaff, labels, **kwargs) -> VGroup:
    return staff.numerals(labels, **kwargs)


# ---------------------------------------------------------------------------


class ThePrimaryTriads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title
        self.title(tag=True)

        # {[2]} Checkpoint: the triad on the 1st degree, tone by tone
        triads = (["C4", "E4", "G4"], ["F4", "A4", "C5"], ["G4", "B4", "D5"])
        row = NoteRow(list(triads), named=True, duration="whole", staff_space=0.42, spacing_ss=8.0)
        row.place(0.0, 1.0)
        numerals = row.labels_under(["I", "IV", "V"], size=46)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        self.caption("build", wait=False)
        parts = list(row.notes[0])
        for k in range(0, len(parts), 2):
            self.play(FadeIn(VGroup(*parts[k:k + 2]), shift=DOWN * 0.1), run_time=0.35)
            add_pitches_sound(self, [triads[0][k // 2]], duration=0.8)
            self.wait(0.6)
        add_pitches_sound(self, triads[0], duration=1.4)
        self.play(FadeIn(numerals[0]), run_time=0.3)
        self.wait(1.6)

        # {[3]} Checkpoint: the same shape on the 4th and 5th degrees
        self.caption("others", wait=False)
        for i in (1, 2):
            self.play(FadeIn(row.notes[i]), FadeIn(numerals[i]), run_time=0.4)
            add_pitches_sound(self, triads[i], duration=1.3)
            self.wait(1.5)
        self.caption("major")

        # {[4]} Checkpoint: together they hold every note of the scale
        colors = (HIGHLIGHT, BLUE, GREEN)
        letters = VGroup(*(words(l, 46, MUTED, weight="BOLD") for l in "CDEFGAB"))
        letters.arrange(np.array([1.0, 0.0, 0.0]), buff=0.75).move_to(np.array([0.0, -1.55, 0.0]))
        owner = {"C": 0, "E": 0, "G": 0, "F": 1, "A": 1, "B": 2, "D": 2}
        self.play(FadeIn(letters), run_time=0.4)
        self.caption("cover", wait=False)
        for i, color in enumerate(colors):
            row.notes[i].set_color(color)
            numerals[i].set_color(color)
            for k, letter in enumerate("CDEFGAB"):
                if owner[letter] == i:
                    letters[k].set_color(color)
            add_pitches_sound(self, triads[i], duration=1.1)
            self.wait(1.3)
        self.wait(2.0)

        # {[5]} Checkpoint: remember
        self.remember()


class HearingIVandV(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to V — the leading note
        self.title(tag=True)
        staff = ChordStaff([I_ROOT, V_FROM_I, I_ROOT])
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "V", "I"])), run_time=0.5)
        self.caption("leading", wait=False)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        rise = staff.arrow(1, 2, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(rise), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        self.wait(1.5)
        self.clear_stage()

        # {[2]} Checkpoint: I to IV — no leading note
        staff = ChordStaff([I_ROOT, IV_UNDER_C, I_ROOT])
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV", "I"])), run_time=0.5)
        self.caption("iv-calm", wait=False)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        self.wait(1.5)
        self.clear_stage()

        # {[3]} Checkpoint: the ear test — I, then IV or V?
        for number, (answer, chord) in enumerate((("v", V_FROM_I), ("iv", IV_UNDER_C), ("iv", IV_UNDER_C), ("v", V_FROM_I)), 1):
            tag = words(f"{number} / 4", 32, MUTED).move_to(np.array([5.9, 3.6, 0.0]))
            self.add(tag)
            self.caption("question", wait=False)
            add_chord_sequence_sound(self, [list(I_ROOT), list(chord)], chord_duration=1.3, qpm=60)
            self.wait(3.0)
            self.caption("pause", wait=False)
            for k in (3, 2, 1):
                count = words(str(k), 110, MUTED, weight="BOLD").move_to(np.array([0.0, 0.6, 0.0]))
                self.add(count)
                self.wait(1.0)
                self.remove(count)
            staff = ChordStaff([I_ROOT, chord])
            color = HIGHLIGHT if answer == "v" else BLUE
            first = staff.numeral(0, "I")
            reveal = staff.numeral(1, self.t(answer), size=60, color=color)
            self.play(FadeIn(staff), FadeIn(first), FadeIn(reveal, scale=1.3), run_time=0.5)
            play_chords(self, staff, seconds=1.1, last=1.6)
            self.play(FadeOut(VGroup(staff, first, reveal, tag)), run_time=0.3)

        # {[4]} Checkpoint: remember
        self.remember()


class FourVoices(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; one chord, four voices
        self.title(tag=True)
        staff = ChordStaff([I_ROOT], width=8.0, center=(-2.6, 0.5))
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.caption("satb", wait=False)
        colors = {"soprano": HIGHLIGHT, "alto": BLUE, "tenor": GREEN, "bass": RED}
        names = VGroup()
        for voice in ("soprano", "alto", "tenor", "bass"):
            mob = staff.voice(0, voice).set_color(colors[voice])
            name = words(self.t(voice), LABEL_SIZE, colors[voice]).next_to(mob[0], np.array([1.0, 0, 0]), buff=0.5)
            names.add(name)
            self.play(FadeIn(mob, shift=DOWN * 0.1), FadeIn(name), run_time=0.35)
            add_pitches_sound(self, [I_ROOT[("bass", "tenor", "alto", "soprano").index(voice)]], duration=0.8)
            self.wait(0.7)
        self.wait(1.0)

        # {[2]} Checkpoint: two staves
        self.caption("staves")

        # {[3]} Checkpoint: each voice's compass, as a bar beside the staff
        from theoria.rules.kitson import VOICE_COMPASS

        self.play(FadeOut(names), run_time=0.3)
        bars = VGroup()
        for k, voice in enumerate(("soprano", "alto", "tenor", "bass")):
            low, high = VOICE_COMPASS[voice]
            clef = "treble" if voice in ("soprano", "alto") else "bass"
            stave = staff.staves[clef]
            x_ss = staff.xs_ss[0] + 6.0 + 3.2 * k
            y_low = stave.point_for(x_ss, diatonic_steps_from(low, STAFF_REFERENCE[clef]))
            y_high = stave.point_for(x_ss, diatonic_steps_from(high, STAFF_REFERENCE[clef]))
            bar = Line(y_low, y_high).set_stroke(colors[voice], width=12)
            label = words(self.t(voice)[0].upper(), 30, colors[voice], weight="BOLD").next_to(bar, UP, buff=0.12)
            bars.add(VGroup(bar, label))
        self.caption("compass", wait=False)
        for bar in bars:
            self.play(FadeIn(bar, shift=UP * 0.1), run_time=0.35)
        self.wait(3.0)

        # {[4]} Checkpoint: four voices, one chord
        self.caption("sound", wait=False)
        add_pitches_sound(self, list(I_ROOT), duration=2.0)
        self.wait(3.0)

        # {[5]} Checkpoint: remember
        self.remember()


class DoublingTheRoot(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three notes, four voices
        self.title(tag=True)
        staff = ChordStaff([I_ROOT, I_FIFTH, I_THIRD, V_LEADING])
        numerals = staff.numerals(["I", "I", "I", "V"])
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.caption("three")

        def show(i, doubled, color, verdict_key, caption):
            self.play(FadeIn(staff.chord(i)), FadeIn(numerals[i]), run_time=0.4)
            for voice in doubled:
                staff.voice(i, voice).set_color(color)
            verdict = staff.above(i, self.t(verdict_key), color=color)
            self.play(FadeIn(verdict), run_time=0.3)
            add_pitches_sound(self, staff.pitches(i), duration=1.6)
            self.caption(caption)

        # {[2]} Checkpoint: double the root, or the fifth
        show(0, ("bass", "soprano"), GREEN, "good", "root")
        show(1, ("tenor", "soprano"), GREEN, "good", "fifth")

        # {[3]} Checkpoint: the doubled third — thick
        show(2, ("alto", "soprano"), RED, "avoid", "third")

        # {[4]} Checkpoint: never the leading note
        show(3, ("tenor", "soprano"), RED, "never", "leading")

        # {[5]} Checkpoint: remember
        self.remember()


class SpacingTheVoices(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; close upper voices
        self.title(tag=True)
        staff = ChordStaff([I_ROOT, I_WIDE, I_TENOR_BASS, I_CROSSED])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), run_time=0.4)
        marks = VGroup(
            staff.interval(0, "alto", "soprano", self.t("octave"), color=GREEN),
            staff.interval(0, "tenor", "alto", None, color=GREEN, side=-1),
        )
        self.caption("close", wait=False)
        self.play(FadeIn(marks), run_time=0.4)
        add_pitches_sound(self, staff.pitches(0), duration=1.5)
        self.wait(3.0)

        # {[2]} Checkpoint: too wide between alto and soprano
        self.play(FadeIn(staff.chord(1)), run_time=0.4)
        wide = staff.interval(1, "alto", "soprano", None, color=RED)
        label = staff.above(1, self.t("too-wide"), color=RED, size=28)
        self.caption("wide", wait=False)
        self.play(FadeIn(wide), FadeIn(label), run_time=0.4)
        add_pitches_sound(self, staff.pitches(1), duration=1.5)
        self.wait(3.0)

        # {[3]} Checkpoint: tenor and bass may be wider
        self.play(FadeIn(staff.chord(2)), run_time=0.4)
        self.caption("bass", wait=False)
        self.play(FadeIn(staff.interval(2, "bass", "tenor", None, color=GREEN)), run_time=0.4)
        add_pitches_sound(self, staff.pitches(2), duration=1.5)
        self.wait(2.5)

        # {[4]} Checkpoint: no crossing
        self.play(FadeIn(staff.chord(3)), run_time=0.4)
        staff.voice(3, "tenor").set_color(RED)
        staff.voice(3, "alto").set_color(RED)
        self.caption("cross", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class OneNoteTwoChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a soprano C — I or IV
        self.title(tag=True)
        staff = ChordStaff([I_ROOT, IV_UNDER_C, I_UNDER_G, V_UNDER_G, I_UNDER_E])
        numerals = staff.numerals(["I", "IV", "I", "V", "I"])
        self.play(FadeIn(staff.frame), run_time=0.4)
        for i in range(5):
            staff.voice(i, "soprano").set_color(HIGHLIGHT)

        def reveal(i, key):
            self.play(FadeIn(staff.chord(i)), FadeIn(numerals[i]), run_time=0.4)
            add_pitches_sound(self, staff.pitches(i), duration=1.4)
            self.caption(key)

        reveal(0, "c")
        reveal(1, "c-iv")

        # {[2]} Checkpoint: a soprano G — I or V
        self.play(FadeIn(staff.chord(2)), FadeIn(numerals[2]), FadeIn(staff.chord(3)), FadeIn(numerals[3]), run_time=0.4)
        self.caption("g", wait=False)
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=1.6, color=BLUE)
        self.wait(1.5)

        # {[3]} Checkpoint: an E — only I
        reveal(4, "e")

        # {[4]} Checkpoint: the choice is harmony
        self.caption("choice", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class ConnectingChords(LessonScene):
    def pair(self, second, label, common_voice, key_common, key_rest):
        staff = ChordStaff([I_ROOT, second], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", label])), run_time=0.5)
        held = staff.connect(0, 1, common_voice, color=GREEN, width=8)
        staff.voice(0, common_voice).set_color(GREEN)
        staff.voice(1, common_voice).set_color(GREEN)
        self.caption(key_common, wait=False)
        self.play(FadeIn(held), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, color=HIGHLIGHT, keep=False)
        staff.voice(0, common_voice).set_color(GREEN)
        staff.voice(1, common_voice).set_color(GREEN)
        self.wait(1.0)
        moves = VGroup(*(
            staff.arrow(0, 1, v, color=BLUE)
            for v in ("bass", "tenor", "alto", "soprano") if v != common_voice
        ))
        self.caption(key_rest, wait=False)
        self.play(FadeIn(moves), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        self.wait(1.5)
        return staff

    def construct(self):
        # {[1]} Checkpoint: title; I to IV — the common tone C
        self.title(tag=True)
        self.pair(IV_UNDER_C, "IV", "soprano", "common", "nearest")
        self.clear_stage()

        # {[2]} Checkpoint: I to V — the common tone G
        staff = self.pair(V_FROM_I, "V", "tenor", "v", "lines")

        # {[3]} Checkpoint: hear the soprano's smooth line
        play_voice(self, staff, "soprano", seconds=0.9)
        self.wait(1.0)

        # {[4]} Checkpoint: remember
        self.remember()


class NoConsecutiveFifths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV to V, every voice up a step
        self.title(tag=True)
        staff = ChordStaff([IV_PARALLEL, V_PARALLEL], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["IV", "V"])), run_time=0.5)
        play_chords(self, staff, seconds=CHORD_SECONDS)

        # {[2]} Checkpoint: the consecutive fifths, marked
        fifths = VGroup(*(staff.interval(i, "bass", "tenor", self.t("fifth"), color=RED) for i in (0, 1)))
        self.caption("fifths", wait=False)
        self.play(FadeIn(fifths), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, color=RED)
        self.wait(1.5)

        # {[3]} Checkpoint: and the octaves
        octaves = VGroup(*(staff.interval(i, "bass", "alto", self.t("octave"), color=RED, side=-1) for i in (0, 1)))
        self.caption("octaves", wait=False)
        self.play(FadeIn(octaves), run_time=0.4)
        self.wait(3.0)
        self.clear_stage()

        # {[4]} Checkpoint: the fix — upper voices against the bass
        staff = ChordStaff([IV_PARALLEL, V_CONTRARY], width=9.5)
        arrows = VGroup(*(staff.arrow(0, 1, v, color=GREEN) for v in ("tenor", "alto", "soprano")))
        arrows.add(staff.arrow(0, 1, "bass", color=BLUE))
        self.play(FadeIn(staff), FadeIn(staff.numerals(["IV", "V"])), run_time=0.5)
        self.caption("fix", wait=False)
        self.play(FadeIn(arrows), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        self.wait(1.0)
        self.caption("clean")

        # {[5]} Checkpoint: remember
        self.remember()


class ThePerfectCadence(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; phrases end with formulas
        self.title(tag=True)
        staff = ChordStaff([V_CADENCE, I_CADENCE], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["V", "I"])), run_time=0.5)
        self.caption("end")

        # {[2]} Checkpoint: V to I, the full stop
        self.caption("v-i", wait=False)
        play_chords(self, staff, seconds=1.5, last=2.4)
        self.wait(1.0)

        # {[3]} Checkpoint: the leading note rises
        rise = staff.arrow(0, 1, "soprano", color=HIGHLIGHT)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        self.caption("leading", wait=False)
        self.play(FadeIn(rise), run_time=0.3)
        play_voice(self, staff, "soprano", seconds=1.0)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        self.wait(1.5)

        # {[4]} Checkpoint: the bass, 5th degree to 1st
        fall = staff.arrow(0, 1, "bass", color=BLUE)
        self.caption("bass", wait=False)
        self.play(FadeIn(fall), run_time=0.3)
        play_voice(self, staff, "bass", seconds=1.0)
        play_chords(self, staff, seconds=1.5, last=2.4)

        # {[5]} Checkpoint: remember
        self.remember()


class PlagalAndHalfCadences(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV to I — the plagal cadence
        self.title(tag=True)
        staff = ChordStaff([IV_PLAGAL, I_PLAGAL], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["IV", "I"])), run_time=0.5)
        self.caption("plagal", wait=False)
        held = staff.connect(0, 1, "tenor", color=GREEN, width=8)
        self.play(FadeIn(held), run_time=0.3)
        play_chords(self, staff, seconds=1.6, last=2.6)
        self.wait(1.5)
        self.clear_stage()

        # {[2]} Checkpoint: ending on V — the imperfect cadence
        staff = ChordStaff([I_HALF, V_HALF], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "V"])), run_time=0.5)
        self.caption("imperfect", wait=False)
        play_chords(self, staff, seconds=1.4, last=2.6)
        self.wait(1.0)

        # {[3]} Checkpoint: a comma — the music goes on
        self.caption("comma", wait=False)
        staff.light(1, BLUE)
        play_chords(self, staff, seconds=1.4, last=2.6, color=BLUE, keep=True)
        self.wait(1.0)

        # {[4]} Checkpoint: remember
        self.remember()

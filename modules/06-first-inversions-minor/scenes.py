"""Module 06 lessons (Kitson ch. VI): first inversions in the minor key —
the six available chords, their colours against the tonic major, V6 with
the leading note in the bass, the two melodic fences (augmented 2nd and
4th), the passing vii°6, and the new cadence approaches through ii°6.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/06-first-inversions-minor/scenes.py TwoMelodicFences -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, VGroup

from theoria.audio import add_chord_sequence_sound, add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), A minor ---
V6_DOUBLED = ("G#2", "B3", "E4", "G#4")  # the leading note doubled: never
V6 = ("G#2", "B3", "E4", "E5")
I_AFTER_V6 = ("A2", "C4", "E4", "E5")
IV6 = ("F3", "A3", "A4", "D5")
V6_AFTER_IV6 = ("G#3", "B3", "E4", "E5")  # bass F -> G#: augmented 2nd
V_AFTER_IV6 = ("E3", "B3", "G#4", "E5")
II6 = ("D3", "B3", "F4", "B4")
V6_AFTER_II6 = ("G#3", "B3", "E4", "B4")  # bass D -> G#: augmented 4th
V_AFTER_II6 = ("E3", "B3", "E4", "G#4")
PASSING = (("i", ("A2", "E3", "C4", "C5")), ("vii°6", ("B2", "G#3", "D4", "B4")), ("i6", ("C3", "A3", "E4", "A4")))
PERFECT = (("ii°6", II6), ("V", V_AFTER_II6), ("i", ("A2", "C4", "E4", "A4")))
FALSE = (("ii°6", ("D3", "B3", "B4", "F5")), ("V", ("E3", "B3", "G#4", "E5")), ("VI", ("F3", "A3", "A4", "C5")))
PLAGAL = (("i6", ("C3", "A3", "E4", "A4")), ("iv", ("D3", "A3", "F4", "A4")), ("i", ("A2", "C4", "E4", "A4")))

CHORD_EXAMPLES = {
    "v6-doubled": {"key": "a", "connect": False, "chords": [("V6", V6_DOUBLED)], "expect": {"KIT-DBL-LN"}},
    "v6-i": {"key": "a", "chords": [("V6", V6), ("i", I_AFTER_V6)]},
    "augmented-second": {"key": "a", "chords": [("iv6", IV6), ("V6", V6_AFTER_IV6)], "expect": {"KIT-AUG2"}},
    "iv6-v": {"key": "a", "chords": [("iv6", IV6), ("V", V_AFTER_IV6)]},
    # the bass leap D -> G# is also a first-inversion leap (§14 warning)
    "augmented-fourth": {"key": "a", "chords": [("ii°6", II6), ("V6", V6_AFTER_II6)], "expect": {"KIT-AUG4"}},
    "ii6-v": {"key": "a", "chords": [("ii°6", II6), ("V", V_AFTER_II6)]},
    "passing": {"key": "a", "chords": list(PASSING)},
    "perfect": {"key": "a", "chords": list(PERFECT)},
    # V to VI doubles the major third of VI (ch. IV §12): the warning is the point
    "false": {"key": "a", "chords": list(FALSE)},
    "plagal": {"key": "a", "chords": list(PLAGAL)},
}

SIXTHS = (("i6", ["C4", "E4", "A4"]), ("ii°6", ["D4", "F4", "B4"]), ("iv6", ["F4", "A4", "D5"]),
          ("V6", ["G#3", "B3", "E4"]), ("VI6", ["A3", "C4", "F4"]), ("vii°6", ["B3", "D4", "G#4"]))

# tonic major against tonic minor (ch. VI §2): (major label, chord, quality), (minor ...), caption
COMPARED = (
    (("I6", ["C#4", "E4", "A4"], "major"), ("i6", ["C4", "E4", "A4"], "minor"), "tonic"),
    (("ii6", ["D4", "F#4", "B4"], "minor"), ("ii°6", ["D4", "F4", "B4"], "dim"), "super"),
    (("IV6", ["F#4", "A4", "D5"], "major"), ("iv6", ["F4", "A4", "D5"], "minor"), "sub"),
    (("vi6", ["A3", "C#4", "F#4"], "minor"), ("VI6", ["A3", "C4", "F4"], "major"), "submed"),
)
QUALITY_COLOR = {"major": HIGHLIGHT, "minor": BLUE, "dim": RED}
CHORD_SECONDS = 1.3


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


# ---------------------------------------------------------------------------


class MinorSixthChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the six first inversions of A minor
        self.title()
        row = NoteRow([c for _, c in SIXTHS], duration="whole", staff_space=0.42, spacing_ss=4.4)
        row.place(0.0, 1.15)
        numerals = row.labels_under([n for n, _ in SIXTHS], size=44)
        self.play(FadeIn(row), FadeIn(numerals), run_time=0.5)
        self.say("six")
        add_chord_sequence_sound(self, [c for _, c in SIXTHS], chord_duration=0.9)
        for i in range(len(SIXTHS)):
            row.notes[i].set_color(HIGHLIGHT)
            row.tones(i)[0].set_color(BLUE)
            self.wait(0.9)
            row.notes[i].set_color(INK)
        self.settle()

        # {[2]} Checkpoint: two diminished triads
        for i in (1, 5):
            row.notes[i].set_color(RED)
            numerals[i].set_color(RED)
        self.say("dim")
        add_chord_sequence_sound(self, [SIXTHS[1][1], SIXTHS[5][1]], chord_duration=1.3)
        self.wait(2.6)
        self.settle()

        # {[3]} Checkpoint: the leading note G sharp, sharp every time
        for i in (1, 5):
            row.notes[i].set_color(INK)
            numerals[i].set_color(INK)
        sharps = [row.tones(3)[0], row.tones(5)[2]]
        for tone in sharps:
            tone.set_color(HIGHLIGHT)
        self.say("sharp")
        add_chord_sequence_sound(self, [SIXTHS[3][1], SIXTHS[5][1]], chord_duration=1.3)
        self.wait(2.6)
        self.settle(extra=0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class MajorAndMinorCompared(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the tonic major's chord beside the minor's
        self.title()
        heads = None
        group = None
        for k, (major, minor, key) in enumerate(COMPARED):
            # {[2]} Checkpoint: each degree compared, major key then minor key
            row = NoteRow([major[1], minor[1]], duration="whole", staff_space=0.46, spacing_ss=8.0)
            row.place(0.0, 1.0)
            numerals = row.labels_under([major[0], minor[0]], size=44)
            qualities = VGroup(*(words(self.t(q), 32, QUALITY_COLOR[q]).next_to(numerals[i], DOWN, buff=0.12)
                                 for i, q in enumerate((major[2], minor[2]))))
            if heads is None:
                heads = VGroup(*(words(self.t(t), 32, MUTED, weight="BOLD").move_to(
                    np.array([row.note_x(i), row.staff.get_top()[1] + 0.55, 0.0]))
                    for i, t in enumerate(("key-major", "key-minor"))))
                self.play(FadeIn(heads), run_time=0.3)
            new = VGroup(row, numerals, qualities)
            if group is None:
                self.play(FadeIn(new), run_time=0.4)
            else:
                self.play(FadeOut(group), FadeIn(new), run_time=0.4)
            group = new
            self.say(key)
            add_chord_sequence_sound(self, [major[1], minor[1]], chord_duration=1.4)
            for i in (0, 1):
                row.notes[i].set_color(QUALITY_COLOR[(major, minor)[i][2]])
                self.wait(1.4)
            self.settle(extra=0.3)

        # {[3]} Checkpoint: remember
        self.remember()


class TheLeadingNoteInTheBass(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V6 — G sharp in the bass
        self.title(tag=True)
        staff = ChordStaff([V6_DOUBLED, V6, I_AFTER_V6], key="a", width=10.5, center=(1.2, 0.5))
        numerals = staff.numerals(["V6", "V6", "i"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(numerals[0]), run_time=0.5)
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        self.say("bass")
        add_events_sound(self, [(0.0, (V6_DOUBLED[0],), 1.0), (1.2, tuple(V6_DOUBLED), 1.6)])
        self.wait(3.0)
        self.settle()

        # {[2]} Checkpoint: doubled in the soprano — never
        for voice in ("bass", "soprano"):
            staff.voice(0, voice).set_color(RED)
        verdict = staff.above(0, self.t("never"), color=RED)
        self.play(FadeIn(verdict), run_time=0.3)
        self.say("doubled")
        add_pitches_sound(self, list(V6_DOUBLED), duration=1.8)
        self.wait(2.0)
        self.settle()

        # {[3]} Checkpoint: double E instead
        self.play(FadeIn(staff.chord(1)), FadeIn(numerals[1]), run_time=0.4)
        for voice in ("alto", "soprano"):
            staff.voice(1, voice).set_color(GREEN)
        self.say("good")
        add_pitches_sound(self, list(V6), duration=1.8)
        self.wait(2.0)
        self.settle()

        # {[4]} Checkpoint: the bass rises a half step to A
        self.play(FadeIn(staff.chord(2)), FadeIn(numerals[2]), run_time=0.4)
        rise = staff.arrow(1, 2, "bass", color=HIGHLIGHT)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("rise")
        play_chords(self, staff, order=[1, 2], seconds=1.4, last=2.2)
        staff.voice(1, "bass").set_color(HIGHLIGHT)
        staff.voice(2, "bass").set_color(HIGHLIGHT)
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TwoMelodicFences(LessonScene):
    def fence(self, first, bad, good, labels, bad_key, good_key):
        staff = ChordStaff([first, bad, first, good], key="a")
        numerals = staff.numerals(labels)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        leap = staff.arrow(0, 1, "bass", color=RED)
        for i in (0, 1):
            staff.voice(i, "bass").set_color(RED)
        verdict = staff.above(1, self.t("forbidden"), color=RED)
        self.play(FadeIn(leap), FadeIn(verdict), run_time=0.3)
        self.say(bad_key)
        add_events_sound(self, [(0.0, (first[0],), 0.9), (1.0, (bad[0],), 0.9),
                                (2.2, tuple(first), 1.2), (3.4, tuple(bad), 1.4)])
        self.wait(5.0)
        self.settle()

        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[2]), FadeIn(numerals[3]), run_time=0.4)
        step = staff.arrow(2, 3, "bass", color=GREEN)
        for i in (2, 3):
            staff.voice(i, "bass").set_color(GREEN)
        self.play(FadeIn(step), run_time=0.3)
        self.say(good_key)
        add_events_sound(self, [(0.0, (first[0],), 0.9), (1.0, (good[0],), 0.9),
                                (2.2, tuple(first), 1.2), (3.4, tuple(good), 1.4)])
        self.wait(5.0)
        self.settle()

    def construct(self):
        # {[1]} Checkpoint: title; iv6 to V6 — F up to G sharp, and the fix
        self.title(tag=True)
        self.fence(IV6, V6_AFTER_IV6, V_AFTER_IV6, ["iv6", "V6", "iv6", "V"], "aug2", "fix2")
        self.clear_stage()

        # {[2]} Checkpoint: ii°6 to V6 — D up to G sharp, and the fix
        self.fence(II6, V6_AFTER_II6, V_AFTER_II6, ["ii°6", "V6", "ii°6", "V"], "aug4", "fix4")

        # {[3]} Checkpoint: remember
        self.remember()


class ThePassingSixthInMinor(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the bass walks A, B, C
        self.title(tag=True)
        staff = ChordStaff([c for _, c in PASSING], key="a", width=10.5)
        numerals = staff.numerals([n for n, _ in PASSING])
        self.play(FadeIn(staff), run_time=0.5)
        steps = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(1, 2, "bass", color=BLUE))
        self.play(FadeIn(steps), run_time=0.3)
        self.say("walk")
        add_chord_sequence_sound(self, [[c[0]] for _, c in PASSING], chord_duration=0.8)
        for k in range(3):
            staff.voice(k, "bass").set_color(BLUE)
            self.wait(0.8)
        self.settle()

        # {[2]} Checkpoint: i, vii°6, i6
        numerals[1].set_color(HIGHLIGHT)
        self.play(FadeIn(numerals), run_time=0.4)
        self.say("passing")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[3]} Checkpoint: the alto in tenths with the bass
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


class MinorCadenceApproaches(LessonScene):
    def phrase(self, chords, key):
        staff = ChordStaff([c for _, c in chords], key="a", width=10.5)
        numerals = staff.numerals([n for n, _ in chords])
        numerals[0].set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        step = staff.arrow(0, 1, "bass", color=BLUE)
        self.play(FadeIn(step), run_time=0.3)
        self.say(key)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()
        self.clear_stage()

    def construct(self):
        # {[1]} Checkpoint: title; ii°6, V, i
        self.title(tag=True)
        self.phrase(PERFECT, "perfect")

        # {[2]} Checkpoint: ii°6, V, VI — the false close
        self.phrase(FALSE, "false")

        # {[3]} Checkpoint: i6, iv, i — the plagal close
        self.phrase(PLAGAL, "plagal")

        # {[4]} Checkpoint: remember
        self.remember()

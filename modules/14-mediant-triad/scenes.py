"""Module 14 lessons (Kitson ch. XIV): the mediant triad of the major key —
what it shares with I and V, its common-tone rule, the falling-scale
exception, the freer first inversion, and iii6 read as a dominant with its
fifth displaced.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/14-mediant-triad/scenes.py TheVeiledDominant -w -l
"""

import re

import numpy as np
from manimlib import DOWN, RIGHT, UP, FadeIn, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, NoteRow, bold
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_ROOT = ("C3", "G3", "E4", "C5")
III = ("E3", "G3", "E4", "B4")  # G and E held from I; E held into vi
VI = ("A2", "A3", "E4", "C5")
II_NO_COMMON = ("D3", "A3", "F4", "D5")  # shares nothing with iii (wrong)
IV_FALLING = ("F3", "C4", "C4", "A4")  # soprano C-B-A-G over I iii IV I
I_FALLING_END = ("C3", "C4", "E4", "G4")
I6 = ("E3", "C4", "G4", "G5")
III6 = ("G3", "B3", "G4", "E5")
IV6 = ("A3", "C4", "F4", "F5")
IV_APPROACH = ("F2", "C4", "A4", "C5")
V_COMPARE = ("G2", "B3", "G4", "D5")
III6_VEILED = ("G2", "B3", "G4", "E5")  # V with E (the sixth) in place of D
I_VEILED = ("C3", "C4", "E4", "C5")  # E fell to C, B rose to C: no fifth left
VI_VEILED = ("A2", "C4", "E4", "C5")

CHORD_EXAMPLES = {
    "no-common-tone": {"key": "C", "chords": [("ii", II_NO_COMMON), ("iii", III), ("vi", VI)], "expect": {"KIT-III"}},
    "common-tones": {"key": "C", "chords": [("I", I_ROOT), ("iii", III), ("vi", VI)]},
    "falling-scale": {"key": "C", "chords": [("I", I_ROOT), ("iii", III), ("IV", IV_FALLING), ("I", I_FALLING_END)]},
    # consecutive first inversions (§2a) need no common tone: I6 -> iii6
    # drops E from the bass, so KIT-COMMON-TONE (a warning) is expected
    "sixths": {"key": "C", "chords": [("I6", I6), ("iii6", III6), ("IV6", IV6)]},
    "v-and-iii6": {"key": "C", "connect": False, "chords": [("V", V_COMPARE), ("iii6", III6_VEILED)]},
    # iii6 read as V (§3): its bass moves like a dominant root (KIT-6-LEAP)
    # and the falling sixth cannot hold the common tone (KIT-COMMON-TONE)
    "veiled-perfect": {"key": "C", "chords": [("IV", IV_APPROACH), ("iii6", III6_VEILED), ("I", I_VEILED)]},
    "veiled-false": {"key": "C", "chords": [("IV", IV_APPROACH), ("iii6", III6_VEILED), ("vi", VI_VEILED)]},
}

CHORD_SECONDS = 1.4

_LABEL = re.compile(r"^([ivIV]+[°ø+]?)(.*)$")


# --- local helpers (as in module 12) -----------------------------------------


def figured(staff: ChordStaff, i: int, label: str, size: float = 42, color=INK) -> VGroup:
    """A roman numeral under chord i with its figure printed small at its
    upper right (iii⁶) — the kit's `numeral` writes 'iii6' on one line.
    Shares the numeral baseline."""
    base, figure = _LABEL.match(label).groups()
    head = bold(base, size, color)
    group = VGroup(head)
    if figure:
        digits = VGroup(*(bold(d, size * 0.62, color) for d in figure.split("/")))
        digits.arrange(DOWN, buff=0.04)
        digits.next_to(head, RIGHT, buff=0.06)
        if len(digits) == 1:
            digits.align_to(head, UP).shift(UP * 0.12)
        group.add(digits)
    y = staff.notes_bottom() - 0.5
    group.shift(np.array([staff.x(i), y, 0.0]) - head.get_center())
    return group


def play(scene, staff: ChordStaff, order=None, seconds: float = CHORD_SECONDS, last: float = 2.0, color=HIGHLIGHT):
    """Sound chords back to back, each lit while it sounds; the colours a
    lesson gave its notes come back afterwards (the kit's play_chords
    restores plain ink)."""
    order = list(range(len(staff.chords)) if order is None else order)
    durations = [seconds] * (len(order) - 1) + [last]
    events, t = [], 0.0
    for i, d in zip(order, durations):
        events.append((t, tuple(staff.pitches(i)), d * 0.97))
        t += d
    add_events_sound(scene, events)
    for i, d in zip(order, durations):
        saved = [(m, m.get_color()) for m in staff.chord(i).family_members_with_points()]
        staff.light(i, color)
        scene.wait(d)
        for m, c in saved:
            m.set_color(c)


def play_line(scene, staff: ChordStaff, voice, seconds: float = 0.9, color=HIGHLIGHT):
    """Sound one voice as a melody, each note lit; its colours come back."""
    notes = [staff.chords[i][("bass", "tenor", "alto", "soprano").index(voice)] for i in range(len(staff.chords))]
    add_events_sound(scene, [(k * seconds, (p,), seconds * 0.95) for k, p in enumerate(notes)])
    for i in range(len(notes)):
        mob = staff.voice(i, voice)
        saved = [(m, m.get_color()) for m in mob.family_members_with_points()]
        mob.set_color(color)
        scene.wait(seconds)
        for m, c in saved:
            m.set_color(c)


def show(scene, staff: ChordStaff, labels, chords=None, run_time: float = 0.5) -> VGroup:
    """Fade in the system (frame + the given chords) with their numerals."""
    chords = list(range(len(staff.chords)) if chords is None else chords)
    numerals = VGroup(*(figured(staff, i, labels[i]) for i in chords))
    scene.play(FadeIn(staff.frame), *(FadeIn(staff.chord(i)) for i in chords), FadeIn(numerals), run_time=run_time)
    return numerals


def reveal(scene, staff: ChordStaff, i: int, label: str, run_time: float = 0.4) -> VGroup:
    numeral = figured(staff, i, label)
    scene.play(FadeIn(staff.chord(i)), FadeIn(numeral), run_time=run_time)
    return numeral


# ---------------------------------------------------------------------------


class TheMediantTriad(LessonScene):
    TRIADS = (["C4", "E4", "G4"], ["E4", "G4", "B4"], ["G4", "B4", "D5"])  # I, iii, V

    def paint(self, row: NoteRow, i: int, letters: str, color):
        """Colour the tones of triad i whose letter is in `letters`."""
        for tone, pitch in zip(row.tones(i), self.TRIADS[i]):
            tone.set_color(color if pitch[0] in letters else INK)

    def construct(self):
        # {[1]} Checkpoint: title; iii on the 3rd degree — the edged tool
        self.title(tag=True)
        row = NoteRow(list(self.TRIADS), duration="whole", staff_space=0.42, spacing_ss=8.0)
        row.place(0.0, 0.9)
        numerals = row.labels_under(["I", "iii", "V"], size=46)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[1]), FadeIn(numerals[1]), run_time=0.5)
        add_pitches_sound(self, self.TRIADS[1], duration=1.8)
        self.caption("edged")

        # {[2]} Checkpoint: two notes shared with I — E and G
        self.play(FadeIn(row.notes[0]), FadeIn(numerals[0]), run_time=0.4)
        self.paint(row, 0, "EG", BLUE)
        self.paint(row, 1, "EG", BLUE)
        add_events_sound(self, [(0.0, tuple(self.TRIADS[0]), 1.3), (1.4, tuple(self.TRIADS[1]), 1.6)])
        self.caption("with-i", extra=0.6)

        # {[3]} Checkpoint: two notes shared with V — G and B
        self.play(FadeIn(row.notes[2]), FadeIn(numerals[2]), run_time=0.4)
        self.paint(row, 0, "", INK)
        self.paint(row, 1, "GB", GREEN)
        self.paint(row, 2, "GB", GREEN)
        add_events_sound(self, [(0.0, tuple(self.TRIADS[1]), 1.3), (1.4, tuple(self.TRIADS[2]), 1.6)])
        self.caption("with-v", extra=0.6)

        # {[4]} Checkpoint: half tonic, half dominant
        self.paint(row, 2, "", INK)
        row.notes[1].set_color(HIGHLIGHT)
        numerals[1].set_color(HIGHLIGHT)
        add_events_sound(self, [(1.4 * k, tuple(t), 1.3) for k, t in enumerate(self.TRIADS)])
        self.caption("between", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class CommonTones(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — ii to iii, nothing shared
        self.title(tag=True)
        staff = ChordStaff([II_NO_COMMON, III, VI])
        show(self, staff, ["ii", "iii", "vi"], chords=[0, 1])
        staff.light(0, RED)
        self.say("wrong", color=RED)
        play(self, staff, order=[0, 1], seconds=1.5, last=2.2)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: right — from I, G and E stay
        staff = ChordStaff([I_ROOT, III, VI])
        show(self, staff, ["I", "iii", "vi"], chords=[0, 1])
        for i in (0, 1):
            for voice in ("tenor", "alto"):
                staff.voice(i, voice).set_color(GREEN)
        held = VGroup(*(staff.connect(0, 1, voice, color=GREEN, width=7) for voice in ("tenor", "alto")))
        self.play(FadeIn(held), run_time=0.3)
        self.say("before")
        play(self, staff, order=[0, 1], seconds=1.5, last=2.2)
        self.settle()

        # {[3]} Checkpoint: into vi, E stays again
        reveal(self, staff, 2, "vi")
        staff.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(staff.connect(1, 2, "alto", color=GREEN, width=7)), run_time=0.3)
        self.say("after")
        play(self, staff, last=2.4)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheFallingScale(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the soprano walks down the scale
        self.title(tag=True)
        staff = ChordStaff([I_ROOT, III, IV_FALLING, I_FALLING_END])
        show(self, staff, ["I", "iii", "IV", "I"])
        for i in range(4):
            staff.voice(i, "soprano").set_color(BLUE)
        self.say("scale")
        play_line(self, staff, "soprano", seconds=1.0)
        play(self, staff, seconds=1.3, last=2.2)
        self.settle()

        # {[2]} Checkpoint: iii to IV — no common tone, yet allowed
        for i in (1, 2):
            staff.light(i, HIGHLIGHT)
        self.say("exception")
        play(self, staff, order=[1, 2], seconds=1.5, last=2.2)
        self.settle()
        for i in (1, 2):
            staff.restore(i)
            staff.voice(i, "soprano").set_color(BLUE)

        # {[3]} Checkpoint: bass and soprano in contrary motion
        for i in range(3):
            staff.voice(i, "bass").set_color(GREEN)
        motion = VGroup(
            *(staff.arrow(i, i + 1, "bass", color=GREEN) for i in (0, 1)),
            *(staff.arrow(i, i + 1, "soprano", color=BLUE) for i in (0, 1)),
        )
        self.play(FadeIn(motion), run_time=0.4)
        self.say("contrary")
        play(self, staff, seconds=1.3, last=2.4)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheMediantSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; iii6 on its own
        self.title(tag=True)
        staff = ChordStaff([I6, III6, IV6])
        show(self, staff, ["I6", "iii6", "IV6"], chords=[1])
        staff.light(1, HIGHLIGHT)
        add_pitches_sound(self, staff.pitches(1), duration=1.8)
        self.caption("freer")
        staff.restore(1)

        # {[2]} Checkpoint: between two other first inversions
        reveal(self, staff, 0, "I6")
        reveal(self, staff, 2, "IV6")
        self.say("sixths")
        play(self, staff, seconds=1.4, last=2.2)
        self.settle()

        # {[3]} Checkpoint: the bass climbs E, G, A
        for i in range(3):
            staff.voice(i, "bass").set_color(BLUE)
        climb = VGroup(*(staff.arrow(i, i + 1, "bass", color=BLUE) for i in (0, 1)))
        self.play(FadeIn(climb), run_time=0.3)
        self.say("bass")
        play_line(self, staff, "bass", seconds=1.0)
        play(self, staff, seconds=1.4, last=2.2)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheVeiledDominant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V — G, B and D
        self.title(tag=True)
        staff = ChordStaff([V_COMPARE, III6_VEILED], width=9.5)
        show(self, staff, ["V", "iii6"], chords=[0])
        staff.voice(0, "soprano").set_color(BLUE)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("v")

        # {[2]} Checkpoint: iii6 — E, the sixth, displaces D, the fifth
        reveal(self, staff, 1, "iii6")
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        for voice in ("bass", "tenor", "alto"):
            for i in (0, 1):
                staff.voice(i, voice).set_color(GREEN)
        swap = staff.arrow(0, 1, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(swap), run_time=0.3)
        self.say("displaced")
        play(self, staff, seconds=1.6, last=2.2)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: as a dominant — the sixth falls, a perfect cadence
        staff = ChordStaff([IV_APPROACH, III6_VEILED, I_VEILED])
        show(self, staff, ["IV", "iii6", "I"])
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        staff.voice(2, "soprano").set_color(GREEN)
        staff.voice(2, "tenor").set_color(BLUE)
        marks = VGroup(staff.arrow(1, 2, "soprano", color=GREEN), staff.arrow(1, 2, "tenor", color=BLUE))
        self.play(FadeIn(marks), run_time=0.3)
        self.say("falls")
        play(self, staff, last=2.4)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: the false cadence — iii6 to vi
        staff = ChordStaff([IV_APPROACH, III6_VEILED, VI_VEILED])
        show(self, staff, ["IV", "iii6", "vi"])
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        staff.voice(2, "soprano").set_color(GREEN)
        self.play(FadeIn(staff.arrow(1, 2, "soprano", color=GREEN)), run_time=0.3)
        self.say("false")
        play(self, staff, last=2.4)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()

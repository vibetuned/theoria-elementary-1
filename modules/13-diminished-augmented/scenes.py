"""Module 13 lessons (Kitson ch. XIII): the discord triads — where the
diminished triads live, how their diminished fifth is prepared, resolved
and never doubled; the augmented triad III+ of the minor key, and its
first inversion read as a dominant.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/13-diminished-augmented/scenes.py PreparingTheDiscord -w -l
"""

import re

import numpy as np
from manimlib import DOWN, RIGHT, UP, Arrow, FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, bold
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
# C major: vii° prepared from IV (F held in the alto), resolved into I
IV_PREPARES = ("F3", "A3", "F4", "C5")
VII = ("B2", "D4", "F4", "D5")  # third doubled, the fifth F single
I_AFTER_VII = ("C3", "G3", "E4", "C5")
I_BEFORE_VII = ("C3", "G3", "E4", "C5")  # E -> F: the fifth unprepared
I_F_RISES = ("C3", "C4", "G4", "E5")  # F rises to G (wrong)
VII_DOUBLED = ("B2", "F3", "D4", "F4")  # F twice (wrong)
I_OCTAVES = ("C3", "E3", "C4", "E4")  # ... both Fs fall to E
# A minor: ii° prepared from iv, resolved into V (then i); vii° on G#
IV_MINOR = ("D3", "A3", "F4", "D5")
II_DIM = ("B2", "B3", "F4", "D5")
V_AFTER_II = ("E3", "B3", "E4", "G#4")
I_MINOR = ("A2", "C4", "E4", "A4")
VII_MINOR = ("G#2", "B3", "D4", "B4")
# A minor: III+ — G# held over from V, rising to A
V_BEFORE_AUG = ("E3", "B3", "G#4", "E5")
III_AUG = ("C3", "C4", "G#4", "E5")
I_AFTER_AUG = ("A2", "C4", "A4", "E5")
VI_AFTER_AUG = ("F2", "C4", "A4", "F5")
# A minor: III+6 = V with C (the sixth) where B (the fifth) would be
IV_CADENCE = ("D3", "D4", "F4", "A4")
V_COMPARE = ("E3", "B3", "E4", "G#4")
III_AUG6 = ("E3", "C4", "E4", "G#4")
I_CADENCE = ("A2", "A3", "C4", "A4")  # fifth omitted: C falls, G# rises

CHORD_EXAMPLES = {
    "vii-in-major": {"key": "C", "connect": False, "chords": [("vii°", VII)]},
    "diminished-in-minor": {"key": "a", "connect": False, "chords": [("ii°", II_DIM), ("vii°", VII_MINOR)]},
    "unprepared": {"key": "C", "chords": [("I", I_BEFORE_VII), ("vii°", VII)], "expect": {"KIT-DIM5-PREP"}},
    "prepared": {"key": "C", "chords": [("IV", IV_PREPARES), ("vii°", VII), ("I", I_AFTER_VII)]},
    # rising, the fifth is never resolved — and it makes d5 -> P5 with the bass
    "fifth-rises": {"key": "C", "chords": [("vii°", VII), ("I", I_F_RISES)], "expect": {"KIT-DIM5-RES", "KIT-5-D5"}},
    "ii-to-v": {"key": "a", "chords": [("iv", IV_MINOR), ("ii°", II_DIM), ("V", V_AFTER_II), ("i", I_MINOR)]},
    "doubled": {"key": "C", "chords": [("vii°", VII_DOUBLED), ("I", I_OCTAVES)], "expect": {"KIT-DIM5-DBL", "KIT-PAR-8"}},
    "single": {"key": "C", "chords": [("vii°", VII), ("I", I_AFTER_VII)]},
    "augmented-to-i": {"key": "a", "chords": [("V", V_BEFORE_AUG), ("III+", III_AUG), ("i", I_AFTER_AUG)]},
    "augmented-to-vi": {"key": "a", "chords": [("V", V_BEFORE_AUG), ("III+", III_AUG), ("VI", VI_AFTER_AUG)]},
    "v-and-iii6": {"key": "a", "connect": False, "chords": [("V", V_COMPARE), ("III+6", III_AUG6)]},
    # the sixth must fall (ch. XIV §3's proviso), so the common tone C cannot
    # be held: KIT-COMMON-TONE (a warning) is the idiom's price
    "augmented-cadence": {"key": "a", "chords": [("iv", IV_CADENCE), ("III+6", III_AUG6), ("i", I_CADENCE)]},
}

PAIR_WIDTH = 9.5
CHORD_SECONDS = 1.4

_LABEL = re.compile(r"^([ivIV]+[°ø+]?)(.*)$")


# --- local helpers (as in module 12) -----------------------------------------


def figured(staff: ChordStaff, i: int, label: str, size: float = 42, color=INK) -> VGroup:
    """A roman numeral under chord i with its figure printed small at its
    upper right (III+⁶) — the kit's `numeral` writes 'III+6' on one line.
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


def interval(staff: ChordStaff, i: int, low, high, text: str, color=HIGHLIGHT, side: float = 1.0) -> VGroup:
    """ChordStaff.interval, with the label moved into the gap between the
    staves when the bracket spans both (the kit centres it on the bracket,
    which can put the words on a staff line)."""
    mark = staff.interval(i, low, high, text, color=color, side=side)
    line = mark[0]  # the bracket's vertical stroke
    top = min(line.get_top()[1], staff.staves["treble"].get_bottom()[1])
    bottom = max(line.get_bottom()[1], staff.staves["bass"].get_top()[1])
    if top - bottom > 0.4:  # the bracket crosses the gap: centre the words there
        mark[-1].set_y((top + bottom) / 2)
    return mark


def arrow(staff: ChordStaff, i: int, j: int, voice, color=HIGHLIGHT, end_buff: float = 0.25) -> Arrow:
    """ChordStaff.arrow with its own end clearance — `end_buff` ≈ 0.7 stops
    the tip before an accidental of the arrival chord."""
    a, b = staff.head(i, voice), staff.head(j, voice)
    unit = (b - a) / np.linalg.norm(b - a)
    return Arrow(a + unit * 0.25, b - unit * end_buff, buff=0, fill_color=color, thickness=4)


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


class TheDiminishedTriads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; vii° in C major
        self.title(tag=True)
        staff = ChordStaff([VII], width=7.0)
        show(self, staff, ["vii°"])
        staff.voice(0, "bass").set_color(BLUE)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("major")

        # {[2]} Checkpoint: B up to F, a diminished fifth
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        bracket = interval(staff, 0, "bass", "alto", self.t("dim5"), color=HIGHLIGHT)
        self.play(FadeIn(bracket), run_time=0.4)
        add_events_sound(self, [(0.0, (VII[0],), 1.0), (1.0, (VII[2],), 1.0), (2.0, (VII[0], VII[2]), 1.6)])
        self.caption("discord", extra=1.0)
        self.clear_stage()

        # {[3]} Checkpoint: in A minor, ii° and vii°
        staff = ChordStaff([II_DIM, VII_MINOR], key="a", width=PAIR_WIDTH)
        show(self, staff, ["ii°", "vii°"])
        for i in (0, 1):
            staff.voice(i, "bass").set_color(BLUE)
        self.say("minor")
        play(self, staff, seconds=1.8, last=2.0)
        self.settle()

        # {[4]} Checkpoint: each with a diminished fifth over its bass
        brackets = VGroup(
            interval(staff, 0, "bass", "alto", self.t("dim5"), color=HIGHLIGHT, side=-1),
            interval(staff, 1, "bass", "alto", self.t("dim5"), color=HIGHLIGHT),
        )
        for i in (0, 1):
            staff.voice(i, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(brackets), run_time=0.4)
        self.say("both")
        play(self, staff, seconds=1.8, last=2.0)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class PreparingTheDiscord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — F arrives unprepared
        self.title(tag=True)
        staff = ChordStaff([I_BEFORE_VII, VII], width=PAIR_WIDTH)
        show(self, staff, ["I", "vii°"])
        staff.voice(1, "alto").set_color(RED)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=RED)), run_time=0.3)
        self.say("wrong", color=RED)
        play(self, staff, last=2.2)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: right — F held over in the alto
        staff = ChordStaff([IV_PREPARES, VII, I_AFTER_VII])
        show(self, staff, ["IV", "vii°", "I"], chords=[0, 1])
        for i in (0, 1):
            staff.voice(i, "alto").set_color(GREEN)
        held = staff.connect(0, 1, "alto", color=GREEN, width=7)
        self.play(FadeIn(held), run_time=0.3)
        self.say("prepared")
        play(self, staff, order=[0, 1], last=2.2)
        self.settle()

        # {[3]} Checkpoint: the discord grows out of the line, then falls
        reveal(self, staff, 2, "I")
        staff.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(1, 2, "alto", color=GREEN)), run_time=0.3)
        self.say("line")
        play(self, staff, last=2.4)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class ResolvingTheDiscord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — the fifth rises
        self.title(tag=True)
        staff = ChordStaff([VII, I_F_RISES], width=PAIR_WIDTH)
        show(self, staff, ["vii°", "I"])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        staff.voice(1, "alto").set_color(RED)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=RED)), run_time=0.3)
        self.say("wrong", color=RED)
        play(self, staff, last=2.2)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: right — it falls one step, vii° to I
        staff = ChordStaff([VII, I_AFTER_VII], width=PAIR_WIDTH)
        show(self, staff, ["vii°", "I"])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        staff.voice(1, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=GREEN)), run_time=0.3)
        self.say("falls")
        play(self, staff, last=2.2)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: in A minor, ii° to V
        staff = ChordStaff([IV_MINOR, II_DIM, V_AFTER_II, I_MINOR], key="a")
        show(self, staff, ["iv", "ii°", "V", "i"])
        for i in (0, 1):
            staff.voice(i, "alto").set_color(HIGHLIGHT)
        staff.voice(2, "alto").set_color(GREEN)
        marks = VGroup(
            staff.connect(0, 1, "alto", color=HIGHLIGHT, width=7),
            arrow(staff, 1, 2, "alto", color=GREEN, end_buff=0.95),  # clear of the G# sharp
        )
        self.play(FadeIn(marks), run_time=0.4)
        self.say("minor")
        play(self, staff, seconds=1.3, last=2.4)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class NeverDoubled(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; F doubled
        self.title(tag=True)
        staff = ChordStaff([VII_DOUBLED, I_OCTAVES], width=PAIR_WIDTH)
        show(self, staff, ["vii°", "I"], chords=[0])
        for voice in ("tenor", "soprano"):
            staff.voice(0, voice).set_color(RED)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("doubled", color=RED)

        # {[2]} Checkpoint: both fall to E — consecutive octaves
        reveal(self, staff, 1, "I")
        for voice in ("tenor", "soprano"):
            staff.voice(1, voice).set_color(RED)
        marks = VGroup(
            staff.arrow(0, 1, "tenor", color=RED),
            staff.arrow(0, 1, "soprano", color=RED),
            interval(staff, 0, "tenor", "soprano", self.t("octave"), color=RED, side=-1),
            interval(staff, 1, "tenor", "soprano", self.t("octave"), color=RED),
        )
        self.play(FadeIn(marks), run_time=0.4)
        self.say("octaves", color=RED)
        play(self, staff, last=2.2)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: right — a single F falls alone
        staff = ChordStaff([VII, I_AFTER_VII], width=PAIR_WIDTH)
        show(self, staff, ["vii°", "I"])
        staff.voice(0, "alto").set_color(GREEN)
        staff.voice(1, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=GREEN)), run_time=0.3)
        self.say("single")
        play(self, staff, last=2.2)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class TheAugmentedTriad(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; III+ and its augmented fifth
        self.title(tag=True)
        staff = ChordStaff([V_BEFORE_AUG, III_AUG, I_AFTER_AUG], key="a")
        numerals = [figured(staff, i, label) for i, label in enumerate(("V", "III+", "i"))]
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(1)), FadeIn(numerals[1]), run_time=0.5)
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        bracket = interval(staff, 1, "bass", "alto", self.t("aug5"), color=HIGHLIGHT)
        self.play(FadeIn(bracket), run_time=0.4)
        add_pitches_sound(self, staff.pitches(1), duration=1.8)
        self.caption("what")

        # {[2]} Checkpoint: G# prepared — held over from V
        self.play(FadeOut(bracket), FadeIn(staff.chord(0)), FadeIn(numerals[0]), run_time=0.4)
        staff.voice(0, "alto").set_color(GREEN)
        staff.voice(1, "alto").set_color(GREEN)
        held = staff.connect(0, 1, "alto", color=GREEN, width=7)
        self.play(FadeIn(held), run_time=0.3)
        self.say("prepared")
        play(self, staff, order=[0, 1], last=2.2)
        self.settle()

        # {[3]} Checkpoint: then it rises one step, to A
        self.play(FadeIn(staff.chord(2)), FadeIn(numerals[2]), run_time=0.4)
        staff.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(1, 2, "alto", color=GREEN)), run_time=0.3)
        self.say("rises")
        play(self, staff, last=2.4)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: or into VI — G# still rises
        staff = ChordStaff([V_BEFORE_AUG, III_AUG, VI_AFTER_AUG], key="a")
        show(self, staff, ["V", "III+", "VI"])
        for i in (0, 1, 2):
            staff.voice(i, "alto").set_color(GREEN)
        marks = VGroup(staff.connect(0, 1, "alto", color=GREEN, width=7), staff.arrow(1, 2, "alto", color=GREEN))
        self.play(FadeIn(marks), run_time=0.3)
        self.say("vi")
        play(self, staff, last=2.4)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class AugmentedDominant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V in A minor, its fifth B marked
        self.title(tag=True)
        staff = ChordStaff([V_COMPARE, III_AUG6], key="a", width=PAIR_WIDTH)
        show(self, staff, ["V", "III+6"], chords=[0])
        staff.voice(0, "tenor").set_color(BLUE)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("v")

        # {[2]} Checkpoint: III+6 — C where B would be
        reveal(self, staff, 1, "III+6")
        staff.voice(1, "tenor").set_color(HIGHLIGHT)
        swap = staff.arrow(0, 1, "tenor", color=HIGHLIGHT)
        self.play(FadeIn(swap), run_time=0.3)
        self.say("displaced")
        play(self, staff, seconds=1.6, last=2.2)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: as a dominant at the cadence — C falls, G# rises
        staff = ChordStaff([IV_CADENCE, III_AUG6, I_CADENCE], key="a")
        show(self, staff, ["iv", "III+6", "i"])
        staff.voice(1, "tenor").set_color(HIGHLIGHT)
        staff.voice(2, "tenor").set_color(GREEN)
        staff.voice(2, "soprano").set_color(BLUE)
        marks = VGroup(staff.arrow(1, 2, "tenor", color=GREEN), staff.arrow(1, 2, "soprano", color=BLUE))
        self.play(FadeIn(marks), run_time=0.3)
        self.say("cadence")
        play(self, staff, seconds=1.4, last=2.6)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()

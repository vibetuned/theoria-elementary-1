"""Module 12 lessons (Kitson ch. XII): the chord of the dominant seventh —
what it is, how its seventh resolves, the omitted fifth, the seventh-to-
octave rule, the ornamental resolution, and the three inversions.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Kitson's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/12-dominant-seventh/scenes.py TheSeventhFalls -w -l
"""

import re

import numpy as np
from manimlib import DOWN, RIGHT, UP, Arrow, FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, bold
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
V_TRIAD = ("G2", "B3", "G4", "D5")  # V, root doubled
V7 = ("G2", "B3", "F4", "D5")  # complete: G B D F
I_NO_FIFTH = ("C3", "C4", "E4", "C5")  # root tripled, fifth omitted
I_SEVENTH_RISES = ("C3", "C4", "G4", "E5")  # F rose to G (wrong)
VI_FALSE = ("A2", "C4", "E4", "C5")  # the false cadence
V7_NO_FIFTH = ("G2", "G3", "B3", "F4")  # fifth omitted, root doubled
I_FULL = ("C3", "G3", "C4", "E4")  # complete tonic: G held over
I_OCTAVE = ("C3", "E3", "C4", "E4")  # tenor G->E beside F->E: 7th to 8ve
V65 = ("B2", "G3", "D4", "F4")  # Ex. 155
V43 = ("D3", "G3", "B3", "F4")  # Ex. 155
I6_RISING = ("E3", "G3", "C4", "G4")  # the 4/3 licence: F rises to G
I_43_WRONG = ("C3", "E3", "C4", "G4")  # F rises while the bass falls
V42 = ("F3", "D4", "G4", "B4")  # Ex. 155
I6_ROOT_DOUBLED = ("E3", "C4", "G4", "C5")  # Ex. 155: C doubled, not E
I_42_WRONG = ("C3", "E4", "G4", "C5")  # the bass leaps away from F

CHORD_EXAMPLES = {
    "v-to-v7": {"key": "C", "connect": False, "chords": [("V", V_TRIAD), ("V7", V7)]},
    "v7-in-minor": {"key": "c", "connect": False, "chords": [("V7", V7)]},
    "seventh-rises": {"key": "C", "chords": [("V7", V7), ("I", I_SEVENTH_RISES)], "expect": {"KIT-7-RESOLVE"}},
    "seventh-falls": {"key": "C", "chords": [("V7", V7), ("I", I_NO_FIFTH)]},
    "false-cadence": {"key": "C", "chords": [("V7", V7), ("vi", VI_FALSE)]},
    "fifth-omitted": {"key": "C", "chords": [("V7", V7_NO_FIFTH), ("I", I_FULL)]},
    "seventh-to-octave": {"key": "C", "chords": [("V7", V7_NO_FIFTH), ("I", I_OCTAVE)], "expect": {"KIT-7-OCT"}},
    "positions": {"key": "C", "connect": False,
                  "chords": [("V7", V7), ("V6/5", V65), ("V4/3", V43), ("V2", V42)]},
    "six-five": {"key": "C", "chords": [("V6/5", V65), ("I", I_FULL)]},
    "four-three": {"key": "C", "chords": [("V4/3", V43), ("I", I_FULL)]},
    "four-three-rising": {"key": "C", "chords": [("V4/3", V43), ("I6", I6_RISING)]},
    "four-three-wrong": {"key": "C", "chords": [("V4/3", V43), ("I", I_43_WRONG)], "expect": {"KIT-7-RESOLVE"}},
    "four-two": {"key": "C", "chords": [("V2", V42), ("I6", I6_ROOT_DOUBLED)]},
    "four-two-wrong": {"key": "C", "chords": [("V2", V42), ("I", I_42_WRONG)], "expect": {"KIT-7-RESOLVE"}},
}

PAIR_WIDTH = 9.5
CHORD_SECONDS = 1.4

_LABEL = re.compile(r"^([ivIV]+[°ø+]?)(.*)$")


# --- local helpers ----------------------------------------------------------


def figured(staff: ChordStaff, i: int, label: str, size: float = 42, color=INK) -> VGroup:
    """A roman numeral under chord i with its figures printed small, stacked
    at its upper right as in the book (V⁶₅, V⁴₂, V⁷, I⁶) — the kit's
    `numeral` writes 'V6/5' on one line. Shares the numeral baseline."""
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
    lesson gave its notes (red, green, blue) come back afterwards (the
    kit's play_chords restores plain ink)."""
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


class TheDominantSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the dominant chord, root doubled
        self.title(tag=True)
        staff = ChordStaff([V_TRIAD, V7], width=PAIR_WIDTH)
        show(self, staff, ["V", "V7"], chords=[0])
        for voice in ("bass", "alto"):
            staff.voice(0, voice).set_color(BLUE)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("v")

        # {[2]} Checkpoint: one voice takes the seventh, F
        reveal(self, staff, 1, "V7")
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        step = staff.connect(0, 1, "alto", color=HIGHLIGHT, width=6)
        self.play(FadeIn(step), run_time=0.3)
        add_pitches_sound(self, staff.pitches(1), duration=1.8)
        self.caption("seventh")

        # {[3]} Checkpoint: four different notes — the bracket root to seventh
        bracket = interval(staff, 1, "bass", "alto", self.t("interval"), color=HIGHLIGHT)
        self.play(FadeIn(bracket), FadeOut(step), run_time=0.4)
        self.say("four")
        play(self, staff, seconds=1.4, last=2.2)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: the same chord in C major and in C minor
        major = ChordStaff([V7], width=5.8, center=(-3.3, 0.5), bounds=(2.95, -2.45))
        minor = ChordStaff([V7], key="c", width=5.8, center=(3.3, 0.5), bounds=(2.95, -2.45))
        names = VGroup(major.above(0, self.t("major")), minor.above(0, self.t("minor")))
        self.play(
            FadeIn(major), FadeIn(minor), FadeIn(names),
            FadeIn(figured(major, 0, "V7")), FadeIn(figured(minor, 0, "V7")),
            run_time=0.5,
        )
        minor.voice(0, "tenor").set_color(HIGHLIGHT)
        self.say("same")
        play(self, major, seconds=1.6, last=1.6)
        play(self, minor, seconds=1.6, last=1.8)
        self.settle(0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class TheSeventhFalls(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the seventh is a discord
        self.title(tag=True)
        staff = ChordStaff([V7, I_SEVENTH_RISES], width=PAIR_WIDTH)
        show(self, staff, ["V7", "I"], chords=[0])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("discord")

        # {[2]} Checkpoint: wrong — the seventh rises
        reveal(self, staff, 1, "I")
        staff.voice(1, "alto").set_color(RED)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=RED)), run_time=0.3)
        self.say("wrong", color=RED)
        play(self, staff)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: right — the seventh falls one step
        staff = ChordStaff([V7, I_NO_FIFTH], width=PAIR_WIDTH)
        show(self, staff, ["V7", "I"])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        staff.voice(1, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=GREEN)), run_time=0.3)
        self.say("falls")
        play(self, staff)
        self.settle()

        # {[4]} Checkpoint: the leading note rises
        staff.voice(0, "tenor").set_color(BLUE)
        staff.voice(1, "tenor").set_color(BLUE)
        self.play(FadeIn(staff.arrow(0, 1, "tenor", color=BLUE)), run_time=0.3)
        self.say("rises")
        play(self, staff)
        self.settle()
        self.clear_stage()

        # {[5]} Checkpoint: or into vi — the false cadence
        staff = ChordStaff([V7, VI_FALSE], width=PAIR_WIDTH)
        show(self, staff, ["V7", "vi"])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        staff.voice(1, "alto").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "alto", color=GREEN)), run_time=0.3)
        self.say("vi")
        play(self, staff, last=2.4)
        self.settle(0.8)

        # {[6]} Checkpoint: remember
        self.remember()


class OmittingTheFifth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a complete V7
        self.title(tag=True)
        staff = ChordStaff([V7, I_NO_FIFTH, V7_NO_FIFTH, I_FULL])
        labels = ["V7", "I", "V7", "I"]
        show(self, staff, labels, chords=[0])
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("complete")

        # {[2]} Checkpoint: its tonic has no fifth
        reveal(self, staff, 1, "I")
        for voice in ("bass", "tenor", "soprano"):
            staff.voice(1, voice).set_color(BLUE)
        self.say("count")
        play(self, staff, order=[0, 1], last=2.4)
        self.settle()

        # {[3]} Checkpoint: leave out D, double G
        reveal(self, staff, 2, "V7")
        for voice in ("bass", "tenor"):
            staff.voice(2, voice).set_color(BLUE)
        add_pitches_sound(self, staff.pitches(2), duration=1.8)
        self.caption("omit")

        # {[4]} Checkpoint: the G holds over — the tonic arrives complete
        reveal(self, staff, 3, "I")
        held = staff.connect(2, 3, "tenor", color=GREEN, width=7)
        staff.voice(3, "tenor").set_color(GREEN)
        self.play(FadeIn(held), run_time=0.3)
        self.say("full")
        play(self, staff, order=[2, 3], last=2.4)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class NoSeventhToOctave(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; tenor and soprano a seventh apart
        self.title(tag=True)
        staff = ChordStaff([V7_NO_FIFTH, I_OCTAVE], width=PAIR_WIDTH)
        show(self, staff, ["V7", "I"], chords=[0])
        seventh = interval(staff, 0, "tenor", "soprano", self.t("interval"), color=BLUE, side=-1)
        self.play(FadeIn(seventh), run_time=0.3)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("seventh")

        # {[2]} Checkpoint: wrong — both fall into an octave
        reveal(self, staff, 1, "I")
        for voice in ("tenor", "soprano"):
            staff.voice(1, voice).set_color(RED)
        marks = VGroup(
            staff.arrow(0, 1, "tenor", color=RED),
            staff.arrow(0, 1, "soprano", color=RED),
            interval(staff, 1, "tenor", "soprano", self.t("octave"), color=RED),
        )
        self.play(FadeIn(marks), run_time=0.4)
        self.say("wrong", color=RED)
        play(self, staff, last=2.2)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: right — the tenor holds G, the seventh falls alone
        staff = ChordStaff([V7_NO_FIFTH, I_FULL], width=PAIR_WIDTH)
        show(self, staff, ["V7", "I"])
        staff.voice(1, "tenor").set_color(GREEN)
        staff.voice(1, "soprano").set_color(GREEN)
        marks = VGroup(staff.connect(0, 1, "tenor", color=GREEN, width=7), staff.arrow(0, 1, "soprano", color=GREEN))
        self.play(FadeIn(marks), run_time=0.4)
        self.say("right")
        play(self, staff, last=2.2)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class OrnamentalResolution(LessonScene):
    def detour(self, staff: ChordStaff, pitch: str, key: str):
        """Show the soprano's visit to `pitch` between V7 and I, and sound
        it over the held lower voices — each part lit as it sounds."""
        extra = staff.note_between(0, "soprano", pitch, color=BLUE)
        self.play(FadeIn(extra, scale=0.8), run_time=0.4)
        self.say(key)
        first, ornament, arrival = 1.2, 0.7, 2.0
        add_events_sound(self, [
            (0.0, tuple(staff.pitches(0)[:3]), (first + ornament) * 0.97),
            (0.0, (staff.chords[0][3],), first * 0.97),
            (first, (pitch,), ornament * 0.97),
            (first + ornament, tuple(staff.pitches(1)), arrival * 0.97),
        ])
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        self.wait(first)
        extra.set_color(HIGHLIGHT)
        self.wait(ornament)
        extra.set_color(BLUE)
        staff.light(1, HIGHLIGHT)
        self.wait(arrival)
        staff.restore(1)
        staff.voice(1, "soprano").set_color(GREEN)
        self.settle()
        return extra

    def construct(self):
        # {[1]} Checkpoint: title; the plain resolution
        self.title(tag=True)
        staff = ChordStaff([V7_NO_FIFTH, I_FULL], width=PAIR_WIDTH)
        show(self, staff, ["V7", "I"])
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        staff.voice(1, "soprano").set_color(GREEN)
        plain = staff.arrow(0, 1, "soprano", color=GREEN)
        self.play(FadeIn(plain), run_time=0.3)
        self.say("plain")
        play(self, staff)
        self.settle()
        self.play(FadeOut(plain), run_time=0.3)

        # {[2]} Checkpoint: a detour up to the root G, then down to E
        extra = self.detour(staff, "G4", "up")
        self.play(FadeOut(extra), run_time=0.3)

        # {[3]} Checkpoint: a detour down to the fifth D, then up to E
        extra = self.detour(staff, "D4", "down")

        # {[4]} Checkpoint: either way the voice lands on E
        self.play(FadeOut(extra), FadeIn(staff.arrow(0, 1, "soprano", color=GREEN)), run_time=0.3)
        add_pitches_sound(self, staff.pitches(1), duration=1.8)
        self.caption("same")

        # {[5]} Checkpoint: remember
        self.remember()


class ThreeInversions(LessonScene):
    LABELS = ("V7", "V6/5", "V4/3", "V4/2")

    def position(self, staff: ChordStaff, i: int, key: str):
        """Reveal position i with its bass note marked, sound it, name it."""
        reveal(self, staff, i, self.LABELS[i])
        staff.voice(i, "bass").set_color(HIGHLIGHT)
        add_pitches_sound(self, staff.pitches(i), duration=1.8)
        self.caption(key)
        staff.voice(i, "bass").set_color(BLUE)

    def construct(self):
        # {[1]} Checkpoint: title; root position — G in the bass
        self.title(tag=True)
        staff = ChordStaff([V7, V65, V43, V42])
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.position(staff, 0, "root")

        # {[2]} Checkpoint: first inversion — B in the bass, 6/5
        self.position(staff, 1, "first")

        # {[3]} Checkpoint: second inversion — D in the bass, 4/3
        self.position(staff, 2, "second")

        # {[4]} Checkpoint: third inversion — F in the bass, 4/2
        self.position(staff, 3, "third")

        # {[5]} Checkpoint: the four positions heard in turn
        play(self, staff, seconds=1.2, last=1.8)
        self.wait(0.5)

        # {[6]} Checkpoint: remember
        self.remember()


class TheSixFive(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the leading note in the bass
        self.title(tag=True)
        staff = ChordStaff([V65, I_FULL], width=PAIR_WIDTH)
        show(self, staff, ["V6/5", "I"], chords=[0])
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("bass")

        # {[2]} Checkpoint: the bass rises to C
        reveal(self, staff, 1, "I")
        staff.voice(1, "bass").set_color(BLUE)
        self.play(FadeIn(staff.arrow(0, 1, "bass", color=BLUE)), run_time=0.3)
        self.say("rises")
        play(self, staff)
        self.settle()

        # {[3]} Checkpoint: the seventh falls to E
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        staff.voice(1, "soprano").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "soprano", color=GREEN)), run_time=0.3)
        self.say("falls")
        play(self, staff)
        self.settle()

        # {[4]} Checkpoint: G holds, D steps down to C
        marks = VGroup(staff.connect(0, 1, "tenor", color=GREEN, width=7), staff.arrow(0, 1, "alto", color=GREEN))
        self.play(FadeIn(marks), run_time=0.3)
        self.say("held")
        play(self, staff, last=2.4)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheFourThree(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the usual resolution to I
        self.title(tag=True)
        staff = ChordStaff([V43, I_FULL], width=PAIR_WIDTH)
        show(self, staff, ["V4/3", "I"])
        staff.voice(0, "bass").set_color(BLUE)
        staff.voice(1, "soprano").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "soprano", color=GREEN)), run_time=0.3)
        self.say("normal")
        play(self, staff)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: the licence — the seventh rises with the bass
        staff = ChordStaff([V43, I6_RISING], width=PAIR_WIDTH)
        show(self, staff, ["V4/3", "I6"])
        staff.voice(1, "bass").set_color(BLUE)
        staff.voice(1, "soprano").set_color(GREEN)
        self.play(
            FadeIn(staff.arrow(0, 1, "bass", color=BLUE)),
            FadeIn(staff.arrow(0, 1, "soprano", color=GREEN)),
            run_time=0.3,
        )
        self.say("licence")
        play(self, staff)
        self.settle()

        # {[3]} Checkpoint: side by side, a tenth apart
        tenths = VGroup(
            interval(staff, 0, "bass", "soprano", self.t("tenth"), color=GREEN, side=-1),
            interval(staff, 1, "bass", "soprano", self.t("tenth"), color=GREEN),
        )
        self.play(FadeIn(tenths), run_time=0.4)
        self.say("tenths")
        play(self, staff)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: wrong — rising against a falling bass
        staff = ChordStaff([V43, I_43_WRONG], width=PAIR_WIDTH)
        show(self, staff, ["V4/3", "I"])
        staff.voice(1, "soprano").set_color(RED)
        self.play(
            FadeIn(staff.arrow(0, 1, "bass", color=BLUE)),
            FadeIn(staff.arrow(0, 1, "soprano", color=RED)),
            run_time=0.3,
        )
        self.say("wrong", color=RED)
        play(self, staff)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheFourTwo(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the seventh in the bass
        self.title(tag=True)
        staff = ChordStaff([V42, I_42_WRONG], width=PAIR_WIDTH)
        show(self, staff, ["V4/2", "I"], chords=[0])
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        add_pitches_sound(self, staff.pitches(0), duration=1.8)
        self.caption("bass")

        # {[2]} Checkpoint: wrong — the bass leaps away
        reveal(self, staff, 1, "I")
        staff.voice(1, "bass").set_color(RED)
        self.play(FadeIn(staff.arrow(0, 1, "bass", color=RED)), run_time=0.3)
        self.say("wrong", color=RED)
        play(self, staff)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: right — the bass falls to E, onto I6
        staff = ChordStaff([V42, I6_ROOT_DOUBLED], width=PAIR_WIDTH)
        show(self, staff, ["V4/2", "I6"])
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        staff.voice(1, "bass").set_color(GREEN)
        self.play(FadeIn(staff.arrow(0, 1, "bass", color=GREEN)), run_time=0.3)
        self.say("right")
        play(self, staff, last=2.2)
        self.settle()

        # {[4]} Checkpoint: in I6 the root is doubled, not the bass
        for voice in ("tenor", "soprano"):
            staff.voice(1, voice).set_color(BLUE)
        self.say("double")
        play(self, staff, order=[1], last=2.2)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()

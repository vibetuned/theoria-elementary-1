"""Module 09 lessons (Kitson ch. IX): unaccented passing notes in minor —
G natural between F and A, F sharp between E and G sharp (no augmented
second, ever), and two passing notes in a row along the melodic minor.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules by tests/test_scene_examples.py; every passing note shown is listed in
PASSING_EXAMPLES and checked by tests/test_kitson09.py.

Passing notes sit between the chords (`ChordStaff.note_between`), on the
weak beat — the video says which beat is strong and which weak — and sound
while the other voices hold (`perform_steps`).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/09-passing-notes-minor/scenes.py MinorSeventhPasses -w -l
"""

import numpy as np
from manimlib import FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, bold, bracket, words
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, RED

KEY = "a"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
IV_UNDER_F = ("D3", "A3", "D4", "F4")  # F (G) A, iv to VI, and back
VI_UNDER_A = ("F2", "F3", "C4", "A4")
I_UNDER_E = ("A2", "A3", "C4", "E4")  # E (F#) G#, i to V
V_UNDER_GS = ("E3", "B3", "E4", "G#4")  # G# (F#) E, two positions of V
V_UNDER_E = ("E3", "G#3", "B3", "E4")
I_UNDER_A = ("A2", "E3", "C4", "A4")  # A (G F) E and back, over i
I_FIFTH_TOP = ("A2", "E3", "C4", "E4")

CHORD_EXAMPLES = {
    "iv-vi": {"key": KEY, "chords": [("iv", IV_UNDER_F), ("VI", VI_UNDER_A)]},
    "vi-iv": {"key": KEY, "chords": [("VI", VI_UNDER_A), ("iv", IV_UNDER_F)]},
    "i-v": {"key": KEY, "chords": [("i", I_UNDER_E), ("V", V_UNDER_GS)]},
    "v-v": {"key": KEY, "chords": [("V", V_UNDER_GS), ("V", V_UNDER_E)]},
    "i-i-down": {"key": KEY, "chords": [("i", I_UNDER_A), ("i", I_FIFTH_TOP)]},
    "i-i-up": {"key": KEY, "chords": [("i", I_FIFTH_TOP), ("i", I_UNDER_A)]},
}

# every passing note shown — `expect` lists the passing-note rules it
# exists to break
PASSING_EXAMPLES = {
    "g-sharp-gapes": {"chords": "iv-vi", "voice": "soprano", "notes": ("G#4",), "expect": {"KIT-AUG2"}},
    "g-natural-up": {"chords": "iv-vi", "voice": "soprano", "notes": ("G4",)},
    "g-natural-down": {"chords": "vi-iv", "voice": "soprano", "notes": ("G4",)},
    "f-natural-gapes": {"chords": "i-v", "voice": "soprano", "notes": ("F4",), "expect": {"KIT-AUG2"}},
    "f-sharp-up": {"chords": "i-v", "voice": "soprano", "notes": ("F#4",)},
    "f-sharp-down": {"chords": "v-v", "voice": "soprano", "notes": ("F#4",)},
    "two-down": {"chords": "i-i-down", "voice": "soprano", "notes": ("G4", "F4")},
    "two-up": {"chords": "i-i-up", "voice": "soprano", "notes": ("F#4", "G#4")},
}

VOICES = ("bass", "tenor", "alto", "soprano")
BEAT = 0.8  # seconds per beat
PAIR = {"width": 10.5, "spacing_ss": 14.0, "bounds": (2.6, -2.45)}  # two chords, a passing note between, beat words above


# --- sound and light for notes moving inside a voice ------------------------


def _snapshot(mob):
    return [(m, m.get_fill_color(), m.get_stroke_color()) for m in mob.family_members_with_points()]


def _put_back(saved):
    for m, fill, stroke in saved:
        m.set_fill(fill, recurse=False)
        m.set_stroke(stroke, recurse=False)


def perform_steps(scene, staff, steps, beat=BEAT, last=1.8, color=HIGHLIGHT):
    """Sound chords with notes moving inside a voice, each lit as it sounds.

    `steps` = [(i, {voice: [(pitch, mob), ...]}), ...]: chord i of the staff;
    each listed voice sings its notes one beat each (mob None = the chord's
    own head), the last one held to the end of the step; the other voices
    hold through the step. A step without moving voices lasts one beat
    (the final step `last` seconds)."""
    events, cues, t = [], [], 0.0
    for k, (i, lines) in enumerate(steps):
        final = k == len(steps) - 1
        n = max((len(notes) for notes in lines.values()), default=1)
        length = (n - 1) * beat + (last if final else beat)
        held = [v for v in VOICES if v not in lines and staff.chords[i][VOICES.index(v)] is not None]
        if held:
            events.append((t, tuple(staff.chords[i][VOICES.index(v)] for v in held), length * 0.97))
        for notes in lines.values():
            for b, (pitch, _) in enumerate(notes):
                end = t + (b + 1) * beat if b < len(notes) - 1 else t + length
                events.append((t + b * beat, (pitch,), (end - t - b * beat) * 0.97))
        for b in range(n):
            mobs = [staff.voice(i, v) for v in held]
            for v, notes in lines.items():
                _, mob = notes[min(b, len(notes) - 1)]
                mobs.append(mob if mob is not None else staff.voice(i, v))
            cues.append((t + b * beat, mobs))
        t += length
    add_events_sound(scene, events)
    clock, lit = 0.0, []
    for start, mobs in cues:
        if start > clock + 1e-3:
            scene.wait(start - clock)
            clock = start
        for saved in lit:
            _put_back(saved)
        lit = [_snapshot(m) for m in mobs]
        for m in mobs:
            m.set_color(color)
    scene.wait(max(t - clock, 0.0))
    for saved in lit:
        _put_back(saved)


def play_passing(scene, staff, voice, notes, mobs, i=0, **kwargs):
    """Chord i — the voice's own note on the strong beat, the passing
    note(s) on the weak beat(s) while the others hold — then chord i+1."""
    own = staff.chords[i][VOICES.index(voice)]
    line = [(own, None)] + list(zip(notes, mobs))
    perform_steps(scene, staff, [(i, {voice: line}), (i + 1, {})], **kwargs)


def head_x(mob) -> float:
    return mob[0].get_center()[0]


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






def figured(staff: ChordStaff, i: int, roman: str, color=INK) -> VGroup:
    """A roman numeral under chord i; a trailing inversion figure ('I6/4')
    is stacked small to its right, as printed (ChordStaff.numeral figures)."""
    base = roman.rstrip("0123456789/")
    figure = roman[len(base):].replace("/", " ")
    return staff.numeral(i, base, color=color, figures=figure or None)


def numerals(staff, labels) -> VGroup:
    return VGroup(*(figured(staff, i, label) for i, label in enumerate(labels)))


# ---------------------------------------------------------------------------


class _FillTheThird(LessonScene):
    """The beats of both ch. IX §1 lessons: a third to fill, the wrong
    filler (an augmented second) in red, the right one on the weak beat,
    then the passing note the other way."""

    UP: tuple = ()  # (chords, labels)
    DOWN: tuple = ()
    WRONG = WRONG_KEY = RIGHT_NOTE = RIGHT_KEY = ""
    WRONG_SIDE = 0  # the augmented second lies before (0) or after (1) the filler

    def marks(self, staff, passing):
        return beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")],
                          extra=[passing])

    def gap(self):
        chords, labels = self.UP
        staff = ChordStaff(chords, key=KEY, **PAIR)
        self.play(FadeIn(staff), FadeIn(numerals(staff, labels)), run_time=0.5)
        leap = staff.arrow(0, 1, "soprano", color=BLUE)
        self.say("gap")
        self.play(FadeIn(leap), run_time=0.3)
        perform_steps(self, staff, [(0, {}), (1, {})], beat=1.3, last=1.6)
        self.settle(0.4)
        self.play(FadeOut(leap), run_time=0.3)
        return staff

    def wrong(self, staff):
        wrong = staff.note_between(0, "soprano", self.WRONG, color=RED)
        if self.WRONG_SIDE == 0:
            ends = (staff.head(0, "soprano")[0], head_x(wrong))
        else:
            ends = (head_x(wrong), staff.head(1, "soprano")[0])
        top = max(staff.notes_top(), wrong.get_top()[1]) + 0.3
        gap = bracket(ends[0] - 0.1, ends[1] + 0.1, top, self.t("aug2"), color=RED, below=False)
        self.play(FadeIn(wrong, scale=0.8), run_time=0.4)
        self.say(self.WRONG_KEY)
        self.play(FadeIn(gap), run_time=0.3)
        play_passing(self, staff, "soprano", [self.WRONG], [wrong])
        self.settle(0.6)
        return VGroup(wrong, gap)

    def right(self, staff, wrong):
        right = staff.note_between(0, "soprano", self.RIGHT_NOTE)
        self.play(FadeOut(wrong), FadeIn(right, scale=0.8), FadeIn(self.marks(staff, right)), run_time=0.4)
        self.say(self.RIGHT_KEY)
        play_passing(self, staff, "soprano", [self.RIGHT_NOTE], [right])
        self.settle(0.6)

    def other_way(self):
        chords, labels = self.DOWN
        staff = ChordStaff(chords, key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", self.RIGHT_NOTE)
        self.play(FadeIn(staff), FadeIn(numerals(staff, labels)), FadeIn(self.marks(staff, passing)),
                  FadeIn(passing), run_time=0.5)
        self.say("down")
        play_passing(self, staff, "soprano", [self.RIGHT_NOTE], [passing])
        self.settle(0.6)
        return staff, passing


class MinorSeventhPasses(_FillTheThird):
    UP = ([IV_UNDER_F, VI_UNDER_A], ["iv", "VI"])
    DOWN = ([VI_UNDER_A, IV_UNDER_F], ["VI", "iv"])
    WRONG, WRONG_KEY, WRONG_SIDE = "G#4", "sharp", 0
    RIGHT_NOTE, RIGHT_KEY = "G4", "natural"

    def construct(self):
        # {[1]} Checkpoint: title; F to A, a third to fill
        self.title(tag=True)
        staff = self.gap()

        # {[2]} Checkpoint: G sharp — an augmented second from F
        wrong = self.wrong(staff)

        # {[3]} Checkpoint: G natural passes, on the weak beat
        self.right(staff, wrong)
        self.clear_stage()

        # {[4]} Checkpoint: and falling from A to F
        self.other_way()

        # {[5]} Checkpoint: remember
        self.remember()


class MajorSixthPasses(_FillTheThird):
    UP = ([I_UNDER_E, V_UNDER_GS], ["i", "V"])
    DOWN = ([V_UNDER_GS, V_UNDER_E], ["V", "V"])
    WRONG, WRONG_KEY, WRONG_SIDE = "F4", "natural", 1
    RIGHT_NOTE, RIGHT_KEY = "F#4", "sharp"

    def construct(self):
        # {[1]} Checkpoint: title; E to G sharp, a third to fill
        self.title(tag=True)
        staff = self.gap()

        # {[2]} Checkpoint: F natural — an augmented second to G sharp
        wrong = self.wrong(staff)

        # {[3]} Checkpoint: F sharp passes, on the weak beat
        self.right(staff, wrong)
        self.clear_stage()

        # {[4]} Checkpoint: falling between two positions of V
        staff, passing = self.other_way()

        # {[5]} Checkpoint: one rule behind both
        self.say("rule")
        play_passing(self, staff, "soprano", [self.RIGHT_NOTE], [passing])
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TwoInARowMinor(LessonScene):
    def walk(self, chords, notes, color=HIGHLIGHT):
        staff = ChordStaff(chords, key=KEY, **PAIR)
        mobs = [staff.note_between(0, "soprano", p, frac=f, color=color) for p, f in zip(notes, (1 / 3, 2 / 3))]
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(mobs[0]), "weak"),
                                         (head_x(mobs[1]), "weak"), (staff.x(1), "strong")], extra=mobs)
        self.play(FadeIn(staff), FadeIn(numerals(staff, ["i", "i"])), FadeIn(marks), run_time=0.5)
        self.play(*(FadeIn(m, scale=0.8) for m in mobs), run_time=0.3)
        return staff, mobs

    def construct(self):
        # {[1]} Checkpoint: title; A (G F) E over i
        self.title(tag=True)
        staff, mobs = self.walk([I_UNDER_A, I_FIFTH_TOP], ["G4", "F4"], color=BLUE)
        self.say("down")
        play_passing(self, staff, "soprano", ["G4", "F4"], mobs)
        self.settle(0.4)

        # {[2]} Checkpoint: the melodic minor's falling notes
        self.say("melodic")
        play_passing(self, staff, "soprano", ["G4", "F4"], mobs)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: E (F# G#) A — raised going up
        staff, mobs = self.walk([I_FIFTH_TOP, I_UNDER_A], ["F#4", "G#4"])
        self.say("up")
        play_passing(self, staff, "soprano", ["F#4", "G#4"], mobs)
        self.settle(0.6)

        # {[4]} Checkpoint: the same narrow licence as in major
        self.say("only")
        play_passing(self, staff, "soprano", ["F#4", "G#4"], mobs)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()

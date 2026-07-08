"""Module 08 lessons (Kitson ch. VIII): unaccented passing notes in major.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/08-passing-notes/scenes.py ThePassingNote -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.staff import STAFF_REFERENCE, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, RED

# I -> V with the soprano walking G-(A)-B: the sixth of the scale passing,
# which the book blesses exactly in Ia-Va. Validated in tests.
DEMO = (
    ("I", ("C3", "G3", "E4", "G4")),
    ("V", ("G2", "G3", "D4", "B4")),
)
DEMO_PASSING = "A4"

# legal as block chords, illegal with the passing note (D5 makes fifths
# with the alto's G4-then-F4) — and the respaced fix. Validated in tests.
TRAP = (
    ("I", ("C3", "C4", "G4", "E5")),
    ("IV", ("F3", "A3", "F4", "C5")),
)
FIX = (
    ("I", ("C3", "G3", "E4", "E5")),
    ("IV", ("F3", "A3", "F4", "C5")),
)
TRAP_PASSING = "D5"


def _passing_head(staves, pitch, x, color):
    """A quarter notehead for the passing tone, drawn between two slots."""
    step = diatonic_steps_from(pitch, STAFF_REFERENCE["treble"])
    head = Notehead("quarter", staff_space=staves["treble"].staff_space, color=color)
    staves["treble"].place(head, x, step)
    return VGroup(staves["treble"].ledger_lines(x, step), head)


def _events(first, passing, second):
    """(start, pitches, duration) playback: chord, passing tone, chord."""
    return [
        (0.0, tuple(first), 1.0),
        (1.0, (passing,), 1.0),
        (2.0, tuple(second), 2.0),
    ]


class ThePassingNote(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The passing note: melody between the chords", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the two chords — the soprano a third apart
        for j, (label_text, chord) in enumerate(DEMO):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        gap = Text("the soprano must travel a third: G up to B", font_size=27)
        gap.to_edge(DOWN, buff=0.8)
        caption = gap
        self.play(FadeIn(caption))
        self.wait(1.2)

        # {[3]} Checkpoint: fill the step — the passing note appears
        mid_x = (xs[0] + xs[1]) / 2
        passing = _passing_head(staves, DEMO_PASSING, mid_x, HIGHLIGHT)
        filled = Text(
            "fill the step: A — foreign to both chords, passing between them",
            font_size=27,
            color=HIGHLIGHT,
        )
        filled.to_edge(DOWN, buff=0.8)
        add_events_sound(
            self, _events(DEMO[0][1], DEMO_PASSING, DEMO[1][1])
        )
        self.play(FadeIn(passing, scale=0.8), Transform(caption, filled))
        self.wait(2.2)

        # {[4]} Checkpoint: the grammar
        grammar = Text(
            "by step, one direction, on the weak beat — and it cannot stay",
            font_size=27,
            color=BLUE,
        )
        grammar.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, grammar))
        self.wait(2.2)


class ThePassingTrap(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The trap: fifths made by the ornament", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: a legal passage — then the passing note ruins it
        trap_heads = {}
        for j, (label_text, chord) in enumerate(TRAP):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            trap_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        passing = _passing_head(staves, TRAP_PASSING, (xs[0] + xs[1]) / 2, RED)
        trap_heads[0]["G4"].set_color(RED)
        trap_heads[1]["F4"].set_color(RED)
        add_events_sound(self, _events(TRAP[0][1], TRAP_PASSING, TRAP[1][1]))
        fifths = Text(
            "D over G — a fifth; C over F — a fifth again: consecutive fifths",
            font_size=26,
            color=RED,
        )
        fifths.to_edge(DOWN, buff=0.8)
        caption = fifths
        self.play(FadeIn(passing, scale=0.8), FadeIn(caption))
        self.wait(2.2)

        # {[3]} Checkpoint: the fix — respace the inner voices
        for j, (label_text, chord) in enumerate(FIX):
            x = xs[2 + j]
            heads, extras = place_satb(staves, chord, x, duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(x + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        fixed = _passing_head(staves, TRAP_PASSING, (xs[2] + xs[3]) / 2, HIGHLIGHT)
        add_events_sound(self, _events(FIX[0][1], TRAP_PASSING, FIX[1][1]))
        repaired = Text(
            "re-arranged, the same passing note is innocent",
            font_size=27,
            color=BLUE,
        )
        repaired.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(fixed, scale=0.8), Transform(caption, repaired))
        self.wait(1.8)

        # {[4]} Checkpoint: the two verdicts
        verdicts = Text(
            "eliminate it or re-arrange — and what was wrong stays wrong",
            font_size=27,
        )
        verdicts.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, verdicts))
        self.wait(2.2)

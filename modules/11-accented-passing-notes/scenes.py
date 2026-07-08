"""Module 11 lessons (Kitson ch. XI + appendix): accented passing notes.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/11-accented-passing-notes/scenes.py TheAccentedPassing -w -l
"""

from pathlib import Path

from manimlib import DOWN, UP, Arrow, FadeIn, FadeOut, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.examples import example_events, load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.score import EngravedScore
from theoria.notation.staff import STAFF_REFERENCE, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK

EXAMPLES = Path(__file__).parent / "examples"

# I -> IV with D5 now struck WITH the arrival chord (the same tone that was
# an unaccented filler in module 08). Validated in tests.
DEMO = (
    ("I", ("C3", "C4", "G4", "E5")),
    ("IV", ("F3", "A3", "F4", "C5")),
)
ACCENTED = "D5"


class TheAccentedPassing(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The accented passing note", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the two chords, soprano a third apart
        all_heads = {}
        for j, (label_text, chord) in enumerate(DEMO):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)

        # {[3]} Checkpoint: the discord strikes WITH the chord
        step = diatonic_steps_from(ACCENTED, STAFF_REFERENCE["treble"])
        accented_head = Notehead(
            "quarter", staff_space=staves["treble"].staff_space, color=HIGHLIGHT
        )
        staves["treble"].place(accented_head, xs[1] - 2.2, step)
        strike = Text(
            "the D is struck WITH the chord — a discord on the beat",
            font_size=27,
            color=HIGHLIGHT,
        )
        strike.to_edge(DOWN, buff=0.8)
        caption = strike
        add_events_sound(
            self,
            [
                (0.0, DEMO[0][1], 1.5),
                (1.5, (ACCENTED, "F3", "A3", "F4"), 1.0),
                (2.5, DEMO[1][1], 1.5),
            ],
        )
        self.play(FadeIn(accented_head, scale=0.8), FadeIn(caption))
        self.wait(2.0)

        # {[4]} Checkpoint: and melts one step down
        arrow = Arrow(
            accented_head.get_center(),
            all_heads[1]["C5"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        melt = Text(
            "then melts one step down into the note it displaced",
            font_size=27,
            color=BLUE,
        )
        melt.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(arrow), Transform(caption, melt))
        self.wait(1.6)

        # {[5]} Checkpoint: the strike rules
        rules = Text(
            "never against its resolution (bass excepted) · never 4 against 3",
            font_size=26,
        )
        rules.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, rules))
        self.wait(2.2)


class TheAppendixCase(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The appendix case: G# without modulation", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: the melody fragment that poses the problem
        melody_xml = load_example(EXAMPLES / "appendix-melody.musicxml")
        melody = EngravedScore(melody_xml)
        melody.set_width(5.0)
        melody.center()
        melody.shift(DOWN * 0.2)
        problem = Text(
            "a minor-key melody walks down through the raised seventh",
            font_size=27,
        )
        problem.to_edge(DOWN, buff=0.8)
        caption = problem
        events = example_events(melody_xml)
        if events:
            add_events_sound(self, events)
        self.play(FadeIn(melody), FadeIn(caption))
        self.wait(2.5)

        # {[3]} Checkpoint: the book's own answer, restored from the scan
        self.play(FadeOut(melody))
        answer_xml = load_example(EXAMPLES / "appendix-gsharp.musicxml")
        answer = EngravedScore(answer_xml)
        answer.set_width(7.5)
        answer.center()
        answer.shift(DOWN * 0.2)
        solution = Text(
            "the G# is an accented passing note — struck, then resolving down",
            font_size=27,
            color=HIGHLIGHT,
        )
        solution.to_edge(DOWN, buff=0.8)
        events = example_events(answer_xml)
        if events:
            add_events_sound(self, events)
        self.play(FadeIn(answer), Transform(caption, solution))
        self.wait(2.5)

        # {[4]} Checkpoint: the reasoning
        reasoning = Text(
            "short notes are decoration, not harmony — no modulation needed",
            font_size=27,
            color=BLUE,
        )
        reasoning.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, reasoning))
        self.wait(2.4)

"""Module 04 lessons (Kitson ch. IV): the secondary triads and the false
cadence.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/04-supertonic-submediant/scenes.py TheSecondaryTriads -w -l
"""

from pathlib import Path

from manimlib import DOWN, UP, FadeIn, FadeOut, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.examples import example_events, load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.score import EngravedScore
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, RED

EXAMPLES = Path(__file__).parent / "examples"

# the newcomers, close position in C major
SECONDARY_TRIADS = (
    ("ii", ("D4", "F4", "A4")),
    ("vi", ("A3", "C4", "E4")),
)

# false cadences with the doubled third of the submediant chord — validated
# in tests against theoria.rules.kitson
FALSE_MAJOR = (
    ("V", ("G2", "D4", "G4", "B4")),
    ("vi", ("A2", "C4", "E4", "C5")),
)
FALSE_MINOR = (
    ("V", ("E3", "B3", "E4", "G#4")),
    ("VI", ("F3", "A3", "C4", "A4")),
)
DOUBLED_THIRDS = {"vi": ("C4", "C5"), "VI": ("A3", "A4")}


class TheSecondaryTriads(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Two new chords: ii and vi", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: the minor triads inside the major key
        staff = Staff(width_ss=30, staff_space=0.32)
        staff.center()
        staff.shift(DOWN * 0.4)
        board = VGroup(staff, staff.clef("gClef"))
        self.play(Write(staff.lines), Write(board[1]))

        for i, (label_text, pitches) in enumerate(SECONDARY_TRIADS):
            x = 9.0 + i * 10.0
            group = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                group.add(staff.ledger_lines(x, step))
                head = Notehead("whole", staff_space=staff.staff_space)
                staff.place(head, x, step)
                group.add(head)
            label = Text(label_text, font_size=30)
            label.move_to(staff.point_for(x + 0.6, -6))
            quality = Text("minor", font_size=22, color=BLUE)
            quality.move_to(staff.point_for(x + 0.6, -8.6))
            group.add(label, quality)
            board.add(group)
            add_pitches_sound(self, list(pitches), duration=1.1)
            self.play(FadeIn(group, lag_ratio=0.15, scale=0.9), run_time=0.7)
            self.wait(0.8)

        waiting = Text(
            "iii is an edged tool, vii° a discord — both wait",
            font_size=26,
            color=MUTED,
        )
        waiting.to_edge(DOWN, buff=0.8)
        caption = waiting
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[3]} Checkpoint: the closed road — ii straight to I is bad
        closed = Text(
            "one closed road: ii to I — simply bad, avoid it",
            font_size=28,
            color=RED,
        )
        closed.to_edge(DOWN, buff=0.8)
        add_pitches_sound(self, ["D4", "F4", "A4"], duration=0.9)
        add_pitches_sound(self, ["C4", "E4", "G4"], duration=1.2)
        self.play(Transform(caption, closed))
        self.wait(1.6)

        # {[4]} Checkpoint: the one allowed exposure — the fifth from ii to V
        # (the book's own example, fixed OMR)
        self.play(FadeOut(board))
        xml = load_example(EXAMPLES / "ex-iia-va-fifth.musicxml")
        score = EngravedScore(xml)
        score.set_width(6.5)
        score.center()
        score.shift(DOWN * 0.4)
        licence = Text(
            "the allowed exposure: outer voices reach a fifth from ii to V",
            font_size=26,
            color=BLUE,
        )
        licence.to_edge(DOWN, buff=0.8)
        events = example_events(xml)
        if events:
            add_events_sound(self, events)
        self.play(FadeIn(score), Transform(caption, licence))
        self.wait(2.5)


class TheFalseCadence(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The false cadence: V to vi", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: major key — the interrupted close, third doubled
        caption = None
        for pair_index, pair in enumerate((FALSE_MAJOR, FALSE_MINOR)):
            for j, (label_text, chord) in enumerate(pair):
                x = xs[2 * pair_index + j]
                heads, extras = place_satb(staves, chord, x, duration="whole")
                label = Text(label_text, font_size=26, color=INK)
                label.move_to(staves["bass"].point_for(x + 0.6, -6))
                for doubled in DOUBLED_THIRDS.get(label_text, ()):
                    heads[doubled].set_color(HIGHLIGHT)
                add_pitches_sound(self, list(chord), duration=1.2)
                self.play(
                    FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6
                )
                self.wait(0.8)
            # {[3]} Checkpoint: the seam glossed after each pair
            text = Text(
                (
                    "major key: the bass steps up — the third of vi is doubled"
                    if pair_index == 0
                    else "minor key: V and VI both major — the doubling is the law"
                ),
                font_size=26,
                color=BLUE,
            )
            text.to_edge(DOWN, buff=0.8)
            if caption is None:
                caption = text
                self.play(FadeIn(caption))
            else:
                self.play(Transform(caption, text))
            self.wait(1.4)

        # {[4]} Checkpoint: the three habits of the seam
        habits = Text(
            "leading note rises · third of VI doubled · contrary to the bass",
            font_size=26,
        )
        habits.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, habits))
        self.wait(2.0)

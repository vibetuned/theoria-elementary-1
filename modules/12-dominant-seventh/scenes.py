"""Module 12 lessons (Kitson ch. XII): the chord of the dominant seventh.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/12-dominant-seventh/scenes.py TheDominantSeventh -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED

# V7 (fifth omitted, root doubled) resolving home — the falling seventh and
# the rising leading note. Validated in tests.
ROOT_RESOLUTION = (
    ("V7", ("G2", "B3", "F4", "G4")),
    ("I", ("C3", "C4", "E4", "G4")),
)

# the three inversions, each with its own way home. Validated in tests.
FIRST_INV = (
    ("V6/5", ("B2", "D4", "F4", "G4")),
    ("I", ("C3", "C4", "E4", "G4")),
)
SECOND_INV = (
    ("V4/3", ("D3", "B3", "F4", "G4")),
    ("I6", ("E3", "C4", "G4", "C5")),
)
THIRD_INV = (
    ("V2", ("F3", "B3", "D4", "G4")),
    ("I6", ("E3", "C4", "E4", "G4")),
)


class TheDominantSeventh(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The dominant seventh: the discord that falls", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the chord, its seventh marked
        all_heads = {}
        for j, (label_text, chord) in enumerate(ROOT_RESOLUTION):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.2)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        all_heads[0]["F4"].set_color(HIGHLIGHT)
        seventh = Text(
            "the minor seventh above the root: a discord",
            font_size=27,
            color=HIGHLIGHT,
        )
        seventh.to_edge(DOWN, buff=0.8)
        caption = seventh
        add_pitches_sound(self, ["G2", "F4"], duration=1.2)
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[3]} Checkpoint: the two duties — seventh falls, leading note rises
        arrows = VGroup(
            Arrow(
                all_heads[0]["F4"].get_center(),
                all_heads[1]["E4"].get_center(),
                buff=0.2,
                fill_color=HIGHLIGHT,
            ),
            Arrow(
                all_heads[0]["B3"].get_center(),
                all_heads[1]["C4"].get_center(),
                buff=0.2,
                fill_color=BLUE,
            ),
        )
        duties = Text(
            "the seventh falls by step — the leading note rises",
            font_size=27,
            color=BLUE,
        )
        duties.to_edge(DOWN, buff=0.8)
        add_pitches_sound(self, list(ROOT_RESOLUTION[1][1]), duration=1.4)
        self.play(FadeIn(arrows), Transform(caption, duties))
        self.wait(1.6)

        # {[4]} Checkpoint: the working licences
        licences = Text(
            "fifth omitted, root doubled — and never 7th to 8ve in similar motion",
            font_size=25,
            color=MUTED,
        )
        licences.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, licences))
        self.wait(2.2)


class TheThreeInversions(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Three inversions: 6/5, 4/3, 2", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(6)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: each inversion resolved in turn
        captions = (
            "6/5: the leading note in the bass rises home",
            "4/3: the one licence — the seventh RISES in parallels with the bass",
            "2: the discord itself in the bass — so the bass falls, onto I6",
        )
        caption = None
        for pair_index, pair in enumerate((FIRST_INV, SECOND_INV, THIRD_INV)):
            highlight = {}
            for j, (label_text, chord) in enumerate(pair):
                x = xs[2 * pair_index + j]
                heads, extras = place_satb(staves, chord, x, duration="whole")
                highlight[j] = heads
                label = Text(label_text, font_size=24, color=INK)
                label.move_to(staves["bass"].point_for(x + 0.6, -6))
                add_pitches_sound(self, list(chord), duration=1.0)
                self.play(
                    FadeIn(VGroup(extras, label, *heads.values())), run_time=0.55
                )
                self.wait(0.5)
            if pair_index == 1:  # the rising seventh of the 4/3
                highlight[0]["F4"].set_color(HIGHLIGHT)
                highlight[1]["G4"].set_color(HIGHLIGHT)
            if pair_index == 2:  # the falling bass of the 2
                highlight[0]["F3"].set_color(BLUE)
                highlight[1]["E3"].set_color(BLUE)
            text = Text(captions[pair_index], font_size=25, color=BLUE)
            text.to_edge(DOWN, buff=0.8)
            if caption is None:
                caption = text
                self.play(FadeIn(caption))
            else:
                self.play(Transform(caption, text))
            self.wait(1.5)

        # {[3]} Checkpoint: the family summary
        summary = Text(
            "every position resolves to the tonic chord — the seventh decides how",
            font_size=25,
        )
        summary.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, summary))
        self.wait(2.2)

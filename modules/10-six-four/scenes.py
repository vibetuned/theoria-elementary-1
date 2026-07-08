"""Module 10 lessons (Kitson ch. X): the chord of the six-four.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/10-six-four/scenes.py TheCadentialSixFour -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED

# the decorated perfect close: IV — I6/4 — V — I, the sixth falling to the
# fifth and the fourth to the third over the doubled dominant bass.
# Validated in tests against theoria.rules.kitson (incl. check_six_four).
CADENTIAL = (
    ("IV", ("F3", "C4", "F4", "A4")),
    ("I6/4", ("G3", "C4", "E4", "G4")),
    ("V", ("G3", "B3", "D4", "G4")),
    ("I", ("C3", "C4", "E4", "G4")),
)
APPOGGIATURAS = ("C4", "E4")  # the fourth and the sixth over G

# the passing six-four with its voice exchange (bass C-D-E, soprano E-D-C)
PASSING = (
    ("I", ("C3", "C4", "G4", "E5")),
    ("V6/4", ("D3", "B3", "G4", "D5")),
    ("I6", ("E3", "C4", "G4", "C5")),
)
# the auxiliary six-four over a motionless tonic bass
AUXILIARY = (
    ("I", ("C3", "C4", "E4", "G4")),
    ("IV6/4", ("C3", "C4", "F4", "A4")),
    ("I", ("C3", "C4", "E4", "G4")),
)


class TheCadentialSixFour(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The cadential six-four", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the decorated close, chord by chord
        all_heads = {}
        for j, (label_text, chord) in enumerate(CADENTIAL):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=25, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)

        # {[3]} Checkpoint: the sixth and fourth lean on the chord below
        for pitch in APPOGGIATURAS:
            all_heads[1][pitch].set_color(HIGHLIGHT)
        lean = Text(
            "over the dominant bass: the sixth and fourth, leaning",
            font_size=27,
            color=HIGHLIGHT,
        )
        lean.to_edge(DOWN, buff=0.8)
        caption = lean
        add_pitches_sound(self, list(CADENTIAL[1][1]), duration=1.2)
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[4]} Checkpoint: and they fall — 6 to 5, 4 to 3
        arrows = VGroup(
            Arrow(
                all_heads[1]["E4"].get_center(),
                all_heads[2]["D4"].get_center(),
                buff=0.2,
                fill_color=HIGHLIGHT,
            ),
            Arrow(
                all_heads[1]["C4"].get_center(),
                all_heads[2]["B3"].get_center(),
                buff=0.2,
                fill_color=HIGHLIGHT,
            ),
        )
        falls = Text(
            "the sixth falls to the fifth, the fourth to the third",
            font_size=27,
            color=BLUE,
        )
        falls.to_edge(DOWN, buff=0.8)
        add_pitches_sound(self, list(CADENTIAL[2][1]), duration=1.2)
        self.play(FadeIn(arrows), Transform(caption, falls))
        self.wait(1.6)

        # {[5]} Checkpoint: the fence around it
        fence = Text(
            "tonic or dominant bass only · stronger accent · bass doubled",
            font_size=26,
            color=MUTED,
        )
        fence.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, fence))
        self.wait(2.2)


class TheOtherSixFours(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Passing, auxiliary — the bass decides", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(6)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the passing six-four — watch bass and soprano trade
        passing_heads = {}
        for j, (label_text, chord) in enumerate(PASSING):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            passing_heads[j] = heads
            label = Text(label_text, font_size=24, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        for j, (bass_pitch, soprano_pitch) in enumerate(
            (("C3", "E5"), ("D3", "D5"), ("E3", "C5"))
        ):
            passing_heads[j][bass_pitch].set_color(BLUE)
            passing_heads[j][soprano_pitch].set_color(HIGHLIGHT)
        exchange = Text(
            "the bass walks C-D-E; the soprano answers E-D-C — an exchange",
            font_size=26,
            color=BLUE,
        )
        exchange.to_edge(DOWN, buff=0.8)
        caption = exchange
        self.play(FadeIn(caption))
        self.wait(1.6)

        # {[3]} Checkpoint: the auxiliary six-four — the bass stands still
        for j, (label_text, chord) in enumerate(AUXILIARY):
            x = xs[3 + j]
            heads, extras = place_satb(staves, chord, x, duration="whole")
            if label_text == "IV6/4":
                heads["F4"].set_color(HIGHLIGHT)
                heads["A4"].set_color(HIGHLIGHT)
            label = Text(label_text, font_size=24, color=INK)
            label.move_to(staves["bass"].point_for(x + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        waving = Text(
            "auxiliary: the bass holds while the sixth and fourth wave above",
            font_size=26,
            color=HIGHLIGHT,
        )
        waving.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, waving))
        self.wait(1.6)

        # {[4]} Checkpoint: the four kinds, and the summary rule
        kinds = Text(
            "cadential · passing · auxiliary · arpeggio — and be sparing",
            font_size=26,
        )
        kinds.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, kinds))
        self.wait(2.2)

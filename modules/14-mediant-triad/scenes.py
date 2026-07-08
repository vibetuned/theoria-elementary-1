"""Module 14 lessons (Kitson ch. XIV): the mediant triad of the major key.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/14-mediant-triad/scenes.py TheMediant -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED

# the descending scale harmonized: soprano C-B-A-G over I-iii-IV-V.
# Validated in tests against theoria.rules.kitson.
DESCENDING = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("iii", ("E3", "E4", "G4", "B4")),
    ("IV", ("F3", "C4", "F4", "A4")),
    ("V", ("G3", "B3", "D4", "G4")),
)

# iii6 as the veiled dominant: the sixth falls a third onto the
# fifth-omitted tonic. Validated in tests.
VEILED = (
    ("IV", ("F2", "C4", "A4", "C5")),
    ("iii6", ("G2", "B3", "G4", "E5")),
    ("I", ("C3", "C4", "E4", "C5")),
)


class TheMediant(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The mediant: the edged tool, handled", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the descending scale, chord by chord
        all_heads = {}
        for j, (label_text, chord) in enumerate(DESCENDING):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=25, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)

        # {[3]} Checkpoint: the soprano walks down the scale
        for j, pitch in enumerate(("C5", "B4", "A4", "G4")):
            all_heads[j][pitch].set_color(HIGHLIGHT)
        walking = Text(
            "the soprano falls 8-7-6-5 — and iii carries the seventh step",
            font_size=26,
            color=HIGHLIGHT,
        )
        walking.to_edge(DOWN, buff=0.8)
        caption = walking
        self.play(FadeIn(caption))
        self.wait(1.5)

        # {[4]} Checkpoint: the fences
        fences = Text(
            "root position: a common tone each side — except this fall to IV",
            font_size=26,
            color=MUTED,
        )
        fences.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, fences))
        self.wait(2.2)


class TheVeiledDominant(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("iii6, the veiled dominant", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(3)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the cadence with iii6 where V would stand
        all_heads = {}
        for j, (label_text, chord) in enumerate(VEILED):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)

        # {[3]} Checkpoint: the sixth stands where the fifth should be — and falls
        all_heads[1]["E5"].set_color(HIGHLIGHT)
        arrow = Arrow(
            all_heads[1]["E5"].get_center(),
            all_heads[2]["C5"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        displaced = Text(
            "G in the bass, B above — a dominant whose sixth falls a third",
            font_size=26,
            color=HIGHLIGHT,
        )
        displaced.to_edge(DOWN, buff=0.8)
        caption = displaced
        self.play(FadeIn(arrow), FadeIn(caption))
        self.wait(1.6)

        # {[4]} Checkpoint: the arrival has no fifth — and that is correct
        counted = Text(
            "count the arrival: root tripled, fifth omitted — no voice was left",
            font_size=26,
            color=BLUE,
        )
        counted.to_edge(DOWN, buff=0.8)
        add_pitches_sound(self, list(VEILED[2][1]), duration=1.6)
        self.play(Transform(caption, counted))
        self.wait(2.2)

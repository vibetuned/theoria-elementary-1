"""Module 01 lessons (Kitson ch. I): the scale degrees and interval qualities.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/01-ear-training-intervals/scenes.py TheScaleDegrees -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import NamedNotehead
from theoria.notation.staff import Staff
from theoria.theme import BLUE, HIGHLIGHT, INK, ORANGE

SCALE = ("C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5")
DEGREE_ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "I′")
DEGREE_NAME = (
    "Tonic",
    "Supertonic",
    "Mediant",
    "Subdominant",
    "Dominant",
    "Submediant",
    "Leading Note",
    "Tonic",
)

_X0, _DX = 5.0, 3.3


class TheScaleDegrees(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The major scale: eight steps, seven names", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: the C major scale heard once, named noteheads
        staff = Staff(width_ss=32, staff_space=0.3)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines))
        self.play(Write(staff.clef("gClef")))

        heads, drawn = [], []
        for i, pitch in enumerate(SCALE):
            step = diatonic_steps_from(pitch)
            drawn.append(staff.ledger_lines(_X0 + i * _DX, step))
            head = NamedNotehead(pitch[0], staff_space=staff.staff_space)
            staff.place(head, _X0 + i * _DX, step)
            heads.append(head)
            drawn.append(head)
        add_sequence_sound(self, list(SCALE), note_duration=0.5, qpm=60)
        self.play(FadeIn(VGroup(*drawn), lag_ratio=0.15, scale=0.8), run_time=4.0)
        self.wait(0.5)

        # {[3]} Checkpoint: the degree numerals I .. VII, I'
        romans = VGroup()
        for i, numeral in enumerate(DEGREE_ROMAN):
            label = Text(numeral, font_size=26)
            label.move_to(staff.point_for(_X0 + i * _DX + 0.6, -6))
            romans.add(label)
        self.play(FadeIn(romans, lag_ratio=0.1))
        self.wait(0.5)

        # {[4]} Checkpoint: each degree named and sounded in turn
        caption = None
        for i, name in enumerate(DEGREE_NAME):
            heads[i].set_color(HIGHLIGHT)
            romans[i].set_color(HIGHLIGHT)
            text = Text(name, font_size=32, color=HIGHLIGHT)
            text.to_edge(DOWN, buff=0.9)
            add_pitches_sound(self, [SCALE[i]], duration=0.8)
            if caption is None:
                caption = text
                self.play(FadeIn(caption), run_time=0.5)
            else:
                self.play(Transform(caption, text), run_time=0.5)
            self.wait(0.45)
            heads[i].set_color(INK)
            romans[i].set_color(INK)

        # {[5]} Checkpoint: tonic and dominant are the anchors of the key
        anchors = Text(
            "know I and V by ear before everything else",
            font_size=28,
            color=BLUE,
        )
        anchors.to_edge(DOWN, buff=0.9)
        for i in (0, 4, 7):
            heads[i].set_color(BLUE)
            romans[i].set_color(BLUE)
        add_pitches_sound(self, ["C4", "G4", "C5"], duration=1.6)
        self.play(Transform(caption, anchors))
        self.wait(2.0)


# (upper note, printed name, consonant?) — Kitson counts the fourth dissonant
INTERVALS = (
    ("D4", "major\n2nd", False),
    ("E4", "major\n3rd", True),
    ("F4", "perfect\n4th", False),
    ("G4", "perfect\n5th", True),
    ("A4", "major\n6th", True),
    ("B4", "major\n7th", False),
    ("C5", "perfect\n8ve", True),
)


class IntervalQualities(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Intervals from the tonic: number and quality", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staff = Staff(width_ss=32, staff_space=0.3)
        staff.center()
        staff.shift(DOWN * 0.2)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        # {[2]} Checkpoint: each interval from I, sounded harmonically —
        # consonant intervals in blue, dissonant in orange
        x0, dx = 6.0, 3.6
        for i, (upper, name, consonant) in enumerate(INTERVALS):
            x = x0 + i * dx
            color = BLUE if consonant else ORANGE
            group = VGroup(staff.ledger_lines(x, diatonic_steps_from("C4")))
            lower = NamedNotehead("C", staff_space=staff.staff_space)
            staff.place(lower, x, diatonic_steps_from("C4"))
            top = NamedNotehead(upper[0], staff_space=staff.staff_space, color=color)
            # a second collides head-on-head: shift its upper note right,
            # as engraving practice does
            top_x = x + (1.3 if diatonic_steps_from(upper) - diatonic_steps_from("C4") == 1 else 0.0)
            staff.place(top, top_x, diatonic_steps_from(upper))
            label = Text(name, font_size=20, color=color)
            label.move_to(staff.point_for(x + 0.6, -7))
            group.add(lower, top, label)
            add_pitches_sound(self, ["C4", upper], duration=0.9)
            self.play(FadeIn(group, lag_ratio=0.2, scale=0.9), run_time=0.55)
            self.wait(0.4)

        # {[3]} Checkpoint: the classification to memorize
        legend = Text(
            "consonant: 3rds, 5ths, 6ths, octaves — "
            "dissonant: 2nds, 4ths, 7ths",
            font_size=26,
        )
        legend.to_edge(DOWN, buff=1.3)
        self.play(FadeIn(legend))
        self.wait(1.0)

        # {[4]} Checkpoint: the fourth is the surprise — and a rule of the book
        fourth_note = Text(
            "yes: the fourth counts as a dissonance here",
            font_size=24,
            color=ORANGE,
        )
        fourth_note.to_edge(DOWN, buff=0.7)
        add_pitches_sound(self, ["C4", "F4"], duration=1.4)
        self.play(FadeIn(fourth_note))
        self.wait(2.0)

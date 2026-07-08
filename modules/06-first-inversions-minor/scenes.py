"""Module 06 lessons (Kitson ch. VI): the minor key's first inversions.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/06-first-inversions-minor/scenes.py TheMinorSixths -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, ORANGE

# the six available first inversions in A minor, close position, with the
# quality Kitson's comparison table gives each
MINOR_SIXTHS = (
    ("i6", ("C4", "E4", "A4"), "minor"),
    ("ii°6", ("D4", "F4", "B4"), "dim."),
    ("iv6", ("F4", "A4", "D5"), "minor"),
    ("V6", ("G#3", "B3", "E4"), "major"),
    ("VI6", ("A3", "C4", "F4"), "major"),
    ("vii°6", ("B3", "D4", "G#4"), "dim."),
)

# ii°6 into the minor full close — validated in tests
MINOR_APPROACH = (
    ("ii°6", ("D3", "D4", "F4", "B4")),
    ("V", ("E3", "B3", "E4", "G#4")),
    ("i", ("A2", "C4", "E4", "A4")),
)


class TheMinorSixths(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The first inversions of the minor key", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: all six, each with its quality
        staff = Staff(width_ss=32, staff_space=0.3)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        for i, (label_text, pitches, quality) in enumerate(MINOR_SIXTHS):
            x = 5.0 + i * 4.6
            group = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                group.add(staff.ledger_lines(x, step))
                head = Notehead("whole", staff_space=staff.staff_space)
                staff.place(head, x, step)
                if "#" in pitch:
                    head.set_color(HIGHLIGHT)
                    sharp = SmuflGlyph(
                        "accidentalSharp", staff_space=staff.staff_space
                    )
                    staff.place(sharp, x - 1.4, step)
                    sharp.set_color(HIGHLIGHT)
                    group.add(sharp)
                group.add(head)
            label = Text(label_text, font_size=26)
            label.move_to(staff.point_for(x + 0.6, -7))
            quality_label = Text(quality, font_size=20, color=BLUE)
            quality_label.move_to(staff.point_for(x + 0.6, -9.4))
            group.add(label, quality_label)
            add_pitches_sound(self, list(pitches), duration=1.0)
            self.play(FadeIn(group, lag_ratio=0.15, scale=0.9), run_time=0.6)
            self.wait(0.6)

        # {[3]} Checkpoint: two diminished triads serve in first inversion
        served = Text(
            "two diminished triads serve here: ii°6 and vii°6",
            font_size=28,
            color=BLUE,
        )
        served.to_edge(DOWN, buff=0.9)
        caption = served
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[4]} Checkpoint: V6 puts the leading note itself in the bass
        v6_note = Text(
            "V6: the raised leading note in the bass — never doubled, still rises",
            font_size=26,
            color=HIGHLIGHT,
        )
        v6_note.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, ["G#3", "B3", "E4"], duration=1.2)
        self.play(Transform(caption, v6_note))
        self.wait(1.4)

        # {[5]} Checkpoint: the two melodic fences
        fences = Text(
            "two fences everywhere: no augmented 2nd, no augmented 4th",
            font_size=26,
            color=ORANGE,
        )
        fences.to_edge(DOWN, buff=0.9)
        self.play(Transform(caption, fences))
        self.wait(2.0)


class MinorSixthCadences(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The minor close through ii°6", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(3)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: ii°6 — V — i, the bass stepping IV-V-I
        for j, (label_text, chord) in enumerate(MINOR_APPROACH):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.2)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.8)

        # {[3]} Checkpoint: why it works
        why = Text(
            "the diminished supertonic, useless alone, carries the close",
            font_size=27,
            color=BLUE,
        )
        why.to_edge(DOWN, buff=0.8)
        caption = why
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[4]} Checkpoint: hear it whole
        add_pitches_sound(self, list(MINOR_APPROACH[0][1]), duration=0.9)
        add_pitches_sound(self, list(MINOR_APPROACH[1][1]), duration=0.9)
        add_pitches_sound(self, list(MINOR_APPROACH[2][1]), duration=1.4)
        habit = Text(
            "bass by step, leading note rising — hear it, then write it",
            font_size=27,
        )
        habit.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, habit))
        self.wait(2.2)

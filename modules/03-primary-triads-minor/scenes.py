"""Module 03 lessons (Kitson ch. III): the minor primaries and the Picardy
third.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/03-primary-triads-minor/scenes.py TheMinorPrimaries -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import grand_staff_for, place_satb, Staff
from theoria.theme import BLUE, HIGHLIGHT, INK, RED

# close-position primaries in A minor; V needs the sharpened leading note
MINOR_TRIADS = (
    ("i", ("A3", "C4", "E4"), "minor"),
    ("iv", ("D4", "F4", "A4"), "minor"),
    ("V", ("E4", "G#4", "B4"), "major"),
)

# the Picardy pair — V is shared, the close differs by one accidental.
# Validated in tests against theoria.rules.kitson.
DOMINANT = ("V", ("E3", "B3", "E4", "G#4"))
MINOR_CLOSE = ("i", ("A2", "C4", "E4", "A4"))
PICARDY_CLOSE = ("I", ("A2", "C#4", "E4", "A4"))


class TheMinorPrimaries(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The primary triads in minor", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: i, iv, V in A minor — V takes the accidental
        staff = Staff(width_ss=30, staff_space=0.32)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        heads = {}
        for i, (label_text, pitches, quality) in enumerate(MINOR_TRIADS):
            x = 7.0 + i * 8.0
            group = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                group.add(staff.ledger_lines(x, step))
                head = Notehead("whole", staff_space=staff.staff_space)
                staff.place(head, x, step)
                heads[pitch, i] = head
                group.add(head)
                if "#" in pitch:
                    sharp = SmuflGlyph("accidentalSharp", staff_space=staff.staff_space)
                    staff.place(sharp, x - 1.4, step)
                    group.add(sharp)
            label = Text(label_text, font_size=30)
            label.move_to(staff.point_for(x + 0.6, -6))
            quality_label = Text(quality, font_size=22, color=BLUE)
            quality_label.move_to(staff.point_for(x + 0.6, -8.6))
            group.add(label, quality_label)
            add_pitches_sound(self, list(pitches), duration=1.1)
            self.play(FadeIn(group, lag_ratio=0.15, scale=0.9), run_time=0.7)
            self.wait(0.8)

        # {[3]} Checkpoint: the raised leading note is the engine of the key
        heads["G#4", 2].set_color(HIGHLIGHT)
        caption = Text(
            "V is major: its third is the raised leading note",
            font_size=28,
            color=HIGHLIGHT,
        )
        caption.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, ["G#4"], duration=0.8)
        self.play(FadeIn(caption))
        add_pitches_sound(self, ["A4"], duration=1.0)
        self.wait(1.2)

        # {[4]} Checkpoint: the forbidden augmented second, and the way around
        f_head = heads["F4", 1]
        gs_head = heads["G#4", 2]
        bad_arrow = Arrow(
            f_head.get_center(), gs_head.get_center(), buff=0.25, fill_color=RED
        )
        forbidden = Text(
            "forbidden: F to G# — the augmented second",
            font_size=28,
            color=RED,
        )
        forbidden.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, ["F4"], duration=0.5)
        add_pitches_sound(self, ["G#4"], duration=0.8)
        self.play(FadeIn(bad_arrow), Transform(caption, forbidden))
        self.wait(1.4)
        detour = Text(
            "a voice from VI goes down; VII is reached from above or from V",
            font_size=26,
            color=BLUE,
        )
        detour.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, ["F4"], duration=0.5)
        add_pitches_sound(self, ["E4"], duration=0.8)
        self.play(Transform(caption, detour))
        self.wait(2.0)


class ThePicardyThird(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The Tierce de Picardie", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the minor close — V to i
        caption = None
        for j, (label_text, chord) in enumerate((DOMINANT, MINOR_CLOSE)):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.2)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.8)
        minor_text = Text("the expected ending: minor", font_size=28)
        minor_text.to_edge(DOWN, buff=0.8)
        caption = minor_text
        self.play(FadeIn(caption))
        self.wait(1.2)

        # {[3]} Checkpoint: the same close with the third raised
        for j, (label_text, chord) in enumerate((DOMINANT, PICARDY_CLOSE)):
            x = xs[2 + j]
            heads, extras = place_satb(staves, chord, x, duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(x + 0.6, -6))
            if label_text == "I":
                heads["C#4"].set_color(HIGHLIGHT)
            add_pitches_sound(self, list(chord), duration=1.2)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.8)

        # {[4]} Checkpoint: one accidental, and the phrase ends major
        picardy_text = Text(
            "raise the third of the final chord — the Tierce de Picardie",
            font_size=28,
            color=HIGHLIGHT,
        )
        picardy_text.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, picardy_text))
        self.wait(2.2)

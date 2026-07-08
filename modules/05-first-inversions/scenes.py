"""Module 05 lessons (Kitson ch. V): first inversions and their idioms.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/05-first-inversions/scenes.py TheFirstInversions -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, RED

# the passing vii°6: bass walks C-D-E while a pair of voices runs in
# parallel tenths with it. Validated in tests against theoria.rules.kitson.
PASSING_WALK = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vii°6", ("D3", "D4", "F4", "B4")),
    ("I6", ("E3", "C4", "G4", "C5")),
)
# ii6 into the full close — the smoothest approach yet. Validated in tests.
SMOOTH_CLOSE = (
    ("ii6", ("F3", "D4", "A4", "D5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
# the banned move — shown, and shown to be flagged (tests assert the
# checker rejects it)
KILL_PAIR = (
    ("vii°6", ("D3", "D4", "F4", "B4")),
    ("V", ("G2", "D4", "G4", "B4")),
)


class TheFirstInversions(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The first inversion: the third in the bass", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: I in root position, then the root lifted
        staff = Staff(width_ss=30, staff_space=0.32)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        root_position = ("C4", "E4", "G4")
        inversion = ("E4", "G4", "C5")
        for i, (pitches, label_text, figure) in enumerate(
            ((root_position, "I", "5/3"), (inversion, "I6", "6"))
        ):
            x = 8.0 + i * 9.0
            group = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                group.add(staff.ledger_lines(x, step))
                head = Notehead("whole", staff_space=staff.staff_space)
                staff.place(head, x, step)
                if (i == 0 and pitch == "C4") or (i == 1 and pitch == "C5"):
                    head.set_color(HIGHLIGHT)  # the travelling root
                group.add(head)
            label = Text(label_text, font_size=30)
            label.move_to(staff.point_for(x + 0.6, -6))
            figure_label = Text(figure, font_size=22, color=MUTED)
            figure_label.move_to(staff.point_for(x + 0.6, -8.6))
            group.add(label, figure_label)
            add_pitches_sound(self, list(pitches), duration=1.1)
            self.play(FadeIn(group, lag_ratio=0.15, scale=0.9), run_time=0.7)
            self.wait(0.8)

        lift = Arrow(
            staff.point_for(8.0, diatonic_steps_from("C4")),
            staff.point_for(17.0, diatonic_steps_from("C5")),
            buff=0.35,
            fill_color=HIGHLIGHT,
        )
        moved = Text(
            "the root moves up — the third stays as the bass",
            font_size=28,
            color=HIGHLIGHT,
        )
        moved.to_edge(DOWN, buff=0.9)
        caption = moved
        self.play(FadeIn(lift), FadeIn(caption))
        self.wait(1.4)

        # {[3]} Checkpoint: the figuring — 6 under the bass
        figures = Text(
            "6 under a bass note = first inversion (6/3) · root position = 5/3",
            font_size=26,
            color=BLUE,
        )
        figures.to_edge(DOWN, buff=0.9)
        self.play(Transform(caption, figures))
        self.wait(1.6)

        # {[4]} Checkpoint: what is available — and the ear test
        available = Text(
            "available: I6 ii6 IV6 V6 vi6 vii°6 — hear 3+5 or 3+6 from the bass",
            font_size=26,
        )
        available.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, list(root_position), duration=1.0)
        add_pitches_sound(self, list(inversion), duration=1.2)
        self.play(Transform(caption, available))
        self.wait(2.0)


class TheSixthChordMoves(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("What the sixth chord is for", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(6)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the passing vii°6 — a bass that walks by step
        caption = None
        for j, (label_text, chord) in enumerate(PASSING_WALK):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=24, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        walk = Text(
            "the bass walks C–D–E: vii°6 passes between I and I6",
            font_size=26,
            color=BLUE,
        )
        walk.to_edge(DOWN, buff=0.8)
        caption = walk
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[3]} Checkpoint: ii6 into the full close
        for j, (label_text, chord) in enumerate(SMOOTH_CLOSE):
            x = xs[3 + j]
            heads, extras = place_satb(staves, chord, x, duration="whole")
            label = Text(label_text, font_size=24, color=INK)
            label.move_to(staves["bass"].point_for(x + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        smooth = Text(
            "the smoothest approach yet: ii6 — V — I, the bass by step",
            font_size=26,
            color=BLUE,
        )
        smooth.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, smooth))
        self.wait(1.4)

        # {[4]} Checkpoint: the banned move
        banned = Text(
            "never vii°6 to V — the one kills the other",
            font_size=28,
            color=RED,
        )
        banned.to_edge(DOWN, buff=0.8)
        add_pitches_sound(self, list(KILL_PAIR[0][1]), duration=0.9)
        add_pitches_sound(self, list(KILL_PAIR[1][1]), duration=1.2)
        self.play(Transform(caption, banned))
        self.wait(2.0)

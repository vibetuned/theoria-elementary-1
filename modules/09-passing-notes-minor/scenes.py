"""Module 09 lessons (Kitson ch. IX): passing notes in the minor key.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/09-passing-notes-minor/scenes.py TheCuriousPassing -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import STAFF_REFERENCE, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK

# the ch. IX curiosities, validated in tests:
# (a) iv -> VI with G natural filling F-A (the minor seventh passes)
NATURAL_SEVEN = (
    ("iv", ("D3", "A3", "D4", "F4")),
    ("VI", ("F3", "A3", "C4", "A4")),
)
NATURAL_SEVEN_PASSING = "G4"
# (b) two positions of V with F sharp filling G#-E (the major sixth passes)
RAISED_SIX = (
    ("V", ("E3", "B3", "E4", "G#4")),
    ("V", ("E3", "G#3", "B3", "E4")),
)
RAISED_SIX_PASSING = "F#4"

# two passing notes in a row over the held tonic: A-(G)-(F)-E
DOUBLE = (
    ("i", ("A2", "C4", "E4", "A4")),
    ("i", ("A2", "E3", "C4", "E4")),
)
DOUBLE_PASSING = ("G4", "F4")


def _passing_head(staves, pitch, x, color):
    step = diatonic_steps_from(pitch, STAFF_REFERENCE["treble"])
    head = Notehead("quarter", staff_space=staves["treble"].staff_space, color=color)
    staves["treble"].place(head, x, step)
    group = VGroup(staves["treble"].ledger_lines(x, step), head)
    if "#" in pitch:
        sharp = SmuflGlyph(
            "accidentalSharp", staff_space=staves["treble"].staff_space
        )
        staves["treble"].place(sharp, x - 1.2, step)
        sharp.set_color(color)
        group.add(sharp)
    return group


class TheCuriousPassing(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Curious passing notes of the minor key", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(4)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: F up to A over iv-VI — G natural passes
        for j, (label_text, chord) in enumerate(NATURAL_SEVEN):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        natural = _passing_head(
            staves, NATURAL_SEVEN_PASSING, (xs[0] + xs[1]) / 2, BLUE
        )
        add_events_sound(
            self,
            [
                (0.0, NATURAL_SEVEN[0][1], 1.0),
                (1.0, (NATURAL_SEVEN_PASSING,), 1.0),
                (2.0, NATURAL_SEVEN[1][1], 2.0),
            ],
        )
        seven_caption = Text(
            "F up to A: G natural passes — the sharp would gape an augmented 2nd",
            font_size=25,
            color=BLUE,
        )
        seven_caption.to_edge(DOWN, buff=0.8)
        caption = seven_caption
        self.play(FadeIn(natural, scale=0.8), FadeIn(caption))
        self.wait(2.0)

        # {[3]} Checkpoint: G# down to E between positions of V — F# passes
        for j, (label_text, chord) in enumerate(RAISED_SIX):
            x = xs[2 + j]
            heads, extras = place_satb(staves, chord, x, duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(x + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)
        raised = _passing_head(
            staves, RAISED_SIX_PASSING, (xs[2] + xs[3]) / 2, HIGHLIGHT
        )
        add_events_sound(
            self,
            [
                (0.0, RAISED_SIX[0][1], 1.0),
                (1.0, (RAISED_SIX_PASSING,), 1.0),
                (2.0, RAISED_SIX[1][1], 2.0),
            ],
        )
        six_caption = Text(
            "G# down to E, V to V: F# passes — the major sixth, even descending",
            font_size=25,
            color=HIGHLIGHT,
        )
        six_caption.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(raised, scale=0.8), Transform(caption, six_caption))
        self.wait(2.0)

        # {[4]} Checkpoint: one principle underneath
        principle = Text(
            "one principle: neither step of the filled third may be augmented",
            font_size=26,
        )
        principle.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, principle))
        self.wait(2.2)


class TheDoubleStep(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Two passing notes in a row", font_size=40).to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the tonic held, the soprano a fourth apart
        for j, (label_text, chord) in enumerate(DOUBLE):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.0)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.6)

        # {[3]} Checkpoint: the double step walks the gap
        third_x = xs[0] + (xs[1] - xs[0]) / 3
        two_thirds_x = xs[0] + 2 * (xs[1] - xs[0]) / 3
        first = _passing_head(staves, DOUBLE_PASSING[0], third_x, BLUE)
        second = _passing_head(staves, DOUBLE_PASSING[1], two_thirds_x, BLUE)
        add_events_sound(
            self,
            [
                (0.0, DOUBLE[0][1], 1.0),
                (1.0, (DOUBLE_PASSING[0],), 0.5),
                (1.5, (DOUBLE_PASSING[1],), 0.5),
                (2.0, DOUBLE[1][1], 2.0),
            ],
        )
        walk = Text(
            "A – G – F – E over the held tonic: root down to fifth by step",
            font_size=26,
            color=BLUE,
        )
        walk.to_edge(DOWN, buff=0.8)
        caption = walk
        self.play(
            FadeIn(first, scale=0.8), FadeIn(second, scale=0.8), FadeIn(caption)
        )
        self.wait(2.0)

        # {[4]} Checkpoint: the narrow licence
        licence = Text(
            "over I or VI only — and nothing struck against either passing tone",
            font_size=26,
        )
        licence.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, licence))
        self.wait(2.2)

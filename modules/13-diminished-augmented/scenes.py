"""Module 13 lessons (Kitson ch. XIII): the discord triads.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/13-diminished-augmented/scenes.py ThePreparedDiscord -w -l
"""

from manimlib import DOWN, UP, Arrow, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED

# vii° prepared and resolved (C major) — the diminished fifth F held from
# ii, then falling to E. Validated in tests.
DIMINISHED = (
    ("ii", ("D4", "A4", "D5", "F5")),
    ("vii°", ("B3", "D4", "D5", "F5")),
    ("I", ("C4", "G4", "C5", "E5")),
)
# III+ prepared and rising (A minor) — the augmented fifth G# held from V,
# then rising to A. Validated in tests.
AUGMENTED = (
    ("V", ("E3", "G#3", "B3", "B4")),
    ("III+", ("C3", "G#3", "E4", "C5")),
    ("VI", ("F3", "A3", "F4", "C5")),
)


class ThePreparedDiscord(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The diminished triad: a discord in training", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(3)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the cell, the discord tone marked throughout
        all_heads = {}
        for j, (label_text, chord) in enumerate(DIMINISHED):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        all_heads[0]["F5"].set_color(BLUE)
        all_heads[1]["F5"].set_color(HIGHLIGHT)
        prepared = Text(
            "the diminished fifth F arrives early — held from ii: preparation",
            font_size=26,
            color=BLUE,
        )
        prepared.to_edge(DOWN, buff=0.8)
        caption = prepared
        self.play(FadeIn(caption))
        self.wait(1.5)

        # {[3]} Checkpoint: and falls one step into the concord
        arrow = Arrow(
            all_heads[1]["F5"].get_center(),
            all_heads[2]["E5"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        falls = Text(
            "struck, it falls one step: vii° resolves into I",
            font_size=27,
            color=HIGHLIGHT,
        )
        falls.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(arrow), Transform(caption, falls))
        self.wait(1.6)

        # {[4]} Checkpoint: the discord's three duties
        duties = Text(
            "prepared · resolved by step · never doubled",
            font_size=27,
            color=MUTED,
        )
        duties.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, duties))
        self.wait(2.2)


class TheAugmentedMediant(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The augmented triad: the discord that rises", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(3)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: V — III+ — VI, the G# tracked
        all_heads = {}
        for j, (label_text, chord) in enumerate(AUGMENTED):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            all_heads[j] = heads
            label = Text(label_text, font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)
        all_heads[0]["G#3"].set_color(BLUE)
        all_heads[1]["G#3"].set_color(HIGHLIGHT)
        held = Text(
            "the augmented fifth is the leading note — held over from V",
            font_size=26,
            color=BLUE,
        )
        held.to_edge(DOWN, buff=0.8)
        caption = held
        self.play(FadeIn(caption))
        self.wait(1.5)

        # {[3]} Checkpoint: a leading note resolves upward
        arrow = Arrow(
            all_heads[1]["G#3"].get_center(),
            all_heads[2]["A3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        rises = Text(
            "so it rises: one step up, into VI (or I)",
            font_size=27,
            color=HIGHLIGHT,
        )
        rises.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(arrow), Transform(caption, rises))
        self.wait(1.6)

        # {[4]} Checkpoint: the book's closing advice
        advice = Text(
            "use these very sparingly — understanding them is the point",
            font_size=27,
            color=MUTED,
        )
        advice.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, advice))
        self.wait(2.2)

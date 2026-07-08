"""Module 15 lessons (Kitson ch. XV): auxiliary notes.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/15-auxiliary-notes/scenes.py TheAuxiliaryNote -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import STAFF_REFERENCE, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED

# one chord, two waves: the upper auxiliary (diatonic A) and the lower
# (chromatic F#, a semitone under the fifth). Validated in tests.
CHORD = ("I", ("C3", "C4", "E4", "G4"))
UPPER_AUX = "A4"
LOWER_AUX = "F#4"

# the minor curiosity: over iv, the soprano F waves up to G natural — the
# minor seventh as upper auxiliary. Validated in tests.
MINOR_CHORD = ("iv", ("D3", "A3", "D4", "F4"))
MINOR_AUX = "G4"


def _aux_head(staves, pitch, x, color):
    step = diatonic_steps_from(pitch, STAFF_REFERENCE["treble"])
    head = Notehead("quarter", staff_space=staves["treble"].staff_space, color=color)
    staves["treble"].place(head, x, step)
    group = VGroup(staves["treble"].ledger_lines(x, step), head)
    if "#" in pitch:
        sharp = SmuflGlyph("accidentalSharp", staff_space=staves["treble"].staff_space)
        staves["treble"].place(sharp, x - 1.2, step)
        sharp.set_color(color)
        group.add(sharp)
    return group


def _wave_events(chord, auxiliary):
    tone = chord[3]
    held = tuple(chord[:3])
    return [
        (0.0, (tone, *held), 1.5),
        (1.5, (auxiliary, *held), 1.0),
        (2.5, (tone, *held), 1.5),
    ]


class TheAuxiliaryNote(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The auxiliary note: leave and return", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the chord, stated twice
        for j in range(2):
            heads, extras = place_satb(staves, CHORD[1], xs[j], duration="whole")
            label = Text(CHORD[0], font_size=26, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.5)
        add_pitches_sound(self, list(CHORD[1]), duration=1.2)
        self.wait(0.8)

        # {[3]} Checkpoint: the upper wave — diatonic
        upper = _aux_head(staves, UPPER_AUX, (xs[0] + xs[1]) / 2 - 1.4, BLUE)
        add_events_sound(self, _wave_events(CHORD[1], UPPER_AUX))
        waving_up = Text(
            "up a step and back: the upper auxiliary — diatonic",
            font_size=27,
            color=BLUE,
        )
        waving_up.to_edge(DOWN, buff=0.8)
        caption = waving_up
        self.play(FadeIn(upper, scale=0.8), FadeIn(caption))
        self.wait(2.2)

        # {[4]} Checkpoint: the lower wave — a semitone, chromatic if need be
        lower = _aux_head(staves, LOWER_AUX, (xs[0] + xs[1]) / 2 + 1.4, HIGHLIGHT)
        add_events_sound(self, _wave_events(CHORD[1], LOWER_AUX))
        waving_down = Text(
            "down and back: the lower auxiliary — F#, a semitone under the fifth",
            font_size=26,
            color=HIGHLIGHT,
        )
        waving_down.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(lower, scale=0.8), Transform(caption, waving_down))
        self.wait(2.2)

        # {[5]} Checkpoint: the grammar in one line
        grammar = Text(
            "by step, back to the same tone — the harmony never moves",
            font_size=27,
            color=MUTED,
        )
        grammar.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, grammar))
        self.wait(2.0)


class TheLowerNeighbour(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Distances — and the minor's last curiosity", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(2)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the distance table, spoken over the major chord
        heads, extras = place_satb(staves, CHORD[1], xs[0], duration="whole")
        label = Text("I", font_size=26, color=INK)
        label.move_to(staves["bass"].point_for(xs[0] + 0.6, -6))
        self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
        add_pitches_sound(self, list(CHORD[1]), duration=1.2)
        table = Text(
            "below a root: semitone · below a third: tone or semitone",
            font_size=26,
            color=BLUE,
        )
        table.to_edge(DOWN, buff=0.8)
        caption = table
        self.play(FadeIn(caption))
        self.wait(1.8)

        # {[3]} Checkpoint: the minor's curiosity — G natural over iv
        heads2, extras2 = place_satb(staves, MINOR_CHORD[1], xs[1], duration="whole")
        label2 = Text(MINOR_CHORD[0] + "  (A minor)", font_size=24, color=INK)
        label2.move_to(staves["bass"].point_for(xs[1] + 0.6, -6))
        self.play(FadeIn(VGroup(extras2, label2, *heads2.values())), run_time=0.6)
        aux = _aux_head(staves, MINOR_AUX, xs[1] + 2.4, HIGHLIGHT)
        add_events_sound(self, _wave_events(MINOR_CHORD[1], MINOR_AUX))
        curiosity = Text(
            "above F in minor: G natural — the minor seventh waves, not the sharp",
            font_size=25,
            color=HIGHLIGHT,
        )
        curiosity.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(aux, scale=0.8), Transform(caption, curiosity))
        self.wait(2.2)

        # {[4]} Checkpoint: the closing principle of the whole course
        principle = Text(
            "the sharper the tone's profile, the closer its neighbour must stay",
            font_size=26,
            color=MUTED,
        )
        principle.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, principle))
        self.wait(2.2)

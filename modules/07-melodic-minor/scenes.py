"""Module 07 lessons (Kitson ch. VII): the melodic minor scale.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/07-melodic-minor/scenes.py TheMelodicMinor -w -l
"""

from manimlib import DOWN, UP, FadeIn, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, ORANGE

ASCENDING = ("A3", "B3", "C4", "D4", "E4", "F#4", "G#4", "A4")
DESCENDING = ("A4", "G4", "F4", "E4", "D4", "C4", "B3", "A3")
NATURALS_DOWN = ("G4", "F4")  # the two-face degrees on the way down

# the descending figure harmonized (8-b7-6-5 in the soprano) — validated
# in tests against theoria.rules.kitson
DESCENT = (
    ("i", ("A2", "E3", "C4", "A4")),
    ("v", ("E3", "G3", "B3", "G4")),
    ("iv", ("D3", "A3", "D4", "F4")),
    ("V", ("E3", "G#3", "B3", "E4")),
    ("i", ("A2", "A3", "C4", "E4")),
)


class TheMelodicMinor(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The melodic minor: two faces of one scale", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staff = Staff(width_ss=32, staff_space=0.3)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        # {[2]} Checkpoint: ascending — the sixth and seventh raised
        x0, dx = 3.0, 1.85
        for i, pitch in enumerate(ASCENDING):
            step = diatonic_steps_from(pitch)
            group = VGroup(staff.ledger_lines(x0 + i * dx, step))
            head = Notehead("whole", staff_space=staff.staff_space)
            staff.place(head, x0 + i * dx, step)
            if "#" in pitch:
                head.set_color(HIGHLIGHT)
                sharp = SmuflGlyph("accidentalSharp", staff_space=staff.staff_space)
                staff.place(sharp, x0 + i * dx - 1.3, step)
                sharp.set_color(HIGHLIGHT)
                group.add(sharp)
            group.add(head)
            self.add(group)
        add_sequence_sound(self, list(ASCENDING), note_duration=0.45, qpm=60)
        up_caption = Text(
            "going up: raise the sixth and the seventh — no augmented second",
            font_size=26,
            color=HIGHLIGHT,
        )
        up_caption.to_edge(DOWN, buff=0.9)
        caption = up_caption
        self.play(FadeIn(caption), run_time=3.6)
        self.wait(0.6)

        # {[3]} Checkpoint: descending — the naturals return
        x1 = x0 + 8 * dx + 1.2
        for i, pitch in enumerate(DESCENDING):
            step = diatonic_steps_from(pitch)
            group = VGroup(staff.ledger_lines(x1 + i * dx, step))
            head = Notehead("whole", staff_space=staff.staff_space)
            staff.place(head, x1 + i * dx, step)
            if pitch in NATURALS_DOWN:
                head.set_color(BLUE)
            group.add(head)
            self.add(group)
        add_sequence_sound(self, list(DESCENDING), note_duration=0.45, qpm=60)
        down_caption = Text(
            "coming down: the seventh flattens back — eight, flat seven, six, five",
            font_size=26,
            color=BLUE,
        )
        down_caption.to_edge(DOWN, buff=0.9)
        self.play(Transform(caption, down_caption), run_time=3.6)
        self.wait(0.6)

        # {[4]} Checkpoint: the etiquette
        etiquette = Text(
            "every alteration takes an accidental — and the two forms never meet",
            font_size=26,
            color=ORANGE,
        )
        etiquette.to_edge(DOWN, buff=0.9)
        self.play(Transform(caption, etiquette))
        self.wait(2.0)


class HarmonizingTheDescent(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Harmonizing the descent: 8 – ♭7 – 6 – 5", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))

        staves, xs = grand_staff_for(5)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the phrase, chord by chord — b7 blue, the true
        # leading note amber
        for j, (label_text, chord) in enumerate(DESCENT):
            heads, extras = place_satb(staves, chord, xs[j], duration="whole")
            label = Text(label_text, font_size=24, color=INK)
            label.move_to(staves["bass"].point_for(xs[j] + 0.6, -6))
            if label_text == "v":
                heads["G4"].set_color(BLUE)
            if label_text == "V":
                heads["G#3"].set_color(HIGHLIGHT)
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
            self.wait(0.7)

        # {[3]} Checkpoint: the flattened seventh serves v
        serves = Text(
            "the flattened seventh rides the minor dominant, v",
            font_size=27,
            color=BLUE,
        )
        serves.to_edge(DOWN, buff=0.8)
        caption = serves
        self.play(FadeIn(caption))
        self.wait(1.4)

        # {[4]} Checkpoint: the true leading note returns a chord later
        returns = Text(
            "G natural in v — G sharp two chords later: never side by side",
            font_size=27,
            color=HIGHLIGHT,
        )
        returns.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, returns))
        self.wait(1.6)

        # {[5]} Checkpoint: hear the whole line fall home
        for _, chord in DESCENT:
            add_pitches_sound(self, list(chord), duration=0.8)
        closing = Text(
            "the line falls, the harmony follows, the close arrives",
            font_size=27,
        )
        closing.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, closing))
        self.wait(2.4)

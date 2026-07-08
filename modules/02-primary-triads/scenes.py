"""Module 02 lessons (Kitson ch. II): primary triads, SATB arrangement,
and the three cadences.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/02-primary-triads/scenes.py ThePrimaryTriads -w -l
"""

from pathlib import Path

from manimlib import DOWN, UP, FadeIn, FadeOut, Scene, Text, Transform, VGroup, Write

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.examples import example_events, load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.score import EngravedScore
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, RED

EXAMPLES = Path(__file__).parent / "examples"

# close-position primary triads in C (reconstruction of the book's Ex. 10)
PRIMARY_TRIADS = (
    ("I", ("C4", "E4", "G4")),
    ("IV", ("F4", "A4", "C5")),
    ("V", ("G4", "B4", "D5")),
)

# good SATB arrangements of I in C — root or fifth doubled, legal spacing —
# and one bad one (major third doubled). Validated in tests against
# theoria.rules.kitson.
GOOD_ARRANGEMENTS = (
    ("C3", "G3", "E4", "C5"),
    ("C3", "C4", "G4", "E5"),
    ("C3", "C4", "E4", "G4"),
)
BAD_DOUBLED_THIRD = ("C3", "E4", "G4", "E5")

# (name, caption, V/IV chord, I/V chord) — validated in tests
CADENCES = (
    (
        "perfect (V → I)",
        "the leading note rises — the sentence ends",
        ("V", ("G2", "D4", "G4", "B4")),
        ("I", ("C3", "E4", "G4", "C5")),
    ),
    (
        "plagal (IV → I)",
        "the Amen of the hymn books",
        ("IV", ("F2", "C4", "F4", "A4")),
        ("I", ("C3", "C4", "E4", "G4")),
    ),
    (
        "imperfect (I → V)",
        "a comma, not a full stop",
        ("I", ("C3", "C4", "E4", "G4")),
        ("V", ("G2", "B3", "D4", "G4")),
    ),
)


class ThePrimaryTriads(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The primary triads: I, IV, V", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: staff, then each triad built root -> third -> fifth
        staff = Staff(width_ss=30, staff_space=0.32)
        staff.center()
        staff.shift(DOWN * 0.4)
        self.play(Write(staff.lines), Write(staff.clef("gClef")))

        heads = {}
        for i, (label_text, pitches) in enumerate(PRIMARY_TRIADS):
            x = 7.0 + i * 8.0
            label = Text(label_text, font_size=30)
            label.move_to(staff.point_for(x + 0.6, -6))
            for j, pitch in enumerate(pitches):
                step = diatonic_steps_from(pitch)
                head = Notehead("whole", staff_space=staff.staff_space)
                staff.place(head, x, step)
                heads[pitch, i] = head
                group = VGroup(staff.ledger_lines(x, step), head)
                if j == 0:
                    group.add(label)
                add_pitches_sound(self, list(pitches[: j + 1]), duration=0.7)
                self.play(FadeIn(group, scale=0.9), run_time=0.45)
                self.wait(0.35)
            add_pitches_sound(self, list(pitches), duration=1.2)
            self.wait(1.0)

        # {[3]} Checkpoint: three chords hold the whole scale
        caption = Text(
            "three chords — every note of the scale", font_size=28
        )
        caption.to_edge(DOWN, buff=0.9)
        self.play(FadeIn(caption))
        self.wait(1.2)

        # {[4]} Checkpoint: V carries the leading note — the ear's landmark
        heads["B4", 2].set_color(HIGHLIGHT)
        landmark = Text(
            "V carries the leading note — IV does not",
            font_size=28,
            color=HIGHLIGHT,
        )
        landmark.to_edge(DOWN, buff=0.9)
        add_pitches_sound(self, ["G4", "B4", "D5"], duration=1.0)
        self.play(Transform(caption, landmark))
        add_pitches_sound(self, ["B4"], duration=0.8)
        self.wait(0.8)
        add_pitches_sound(self, ["C5"], duration=1.0)
        self.wait(1.5)


class FourVoicesSATB(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Four voices, three notes", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: three good arrangements of I on the grand staff
        staves, xs = grand_staff_for(4)
        board = VGroup(staves["treble"], staves["bass"])
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        clefs = VGroup(staves["treble"].clef("gClef"), staves["bass"].clef("fClef"))
        board.add(clefs)
        self.play(Write(clefs))
        for i, chord in enumerate(GOOD_ARRANGEMENTS):
            heads, extras = place_satb(staves, chord, xs[i], duration="whole")
            label = Text(f"({i + 1})", font_size=26, color=MUTED)
            label.move_to(staves["bass"].point_for(xs[i] + 0.6, -6))
            board.add(extras, label, *heads.values())
            add_pitches_sound(self, list(chord), duration=1.1)
            self.play(
                FadeIn(VGroup(extras, label, *heads.values()), lag_ratio=0.1),
                run_time=0.7,
            )
            self.wait(0.8)
        rule = Text(
            "double the root or the fifth — never the leading note",
            font_size=26,
            color=BLUE,
        )
        rule.to_edge(DOWN, buff=0.8)
        self.play(FadeIn(rule))
        self.wait(1.2)

        # {[3]} Checkpoint: the bad arrangement — major third doubled
        bad_heads, bad_extras = place_satb(
            staves, BAD_DOUBLED_THIRD, xs[3], duration="whole"
        )
        for pitch in ("E4", "E5"):
            bad_heads[pitch].set_color(RED)
        bad_label = Text("✗", font_size=30, color=RED)
        bad_label.move_to(staves["bass"].point_for(xs[3] + 0.6, -6))
        warning = Text(
            "the major third doubled — thick and grumpy",
            font_size=26,
            color=RED,
        )
        warning.to_edge(DOWN, buff=0.8)
        board.add(bad_extras, bad_label, *bad_heads.values())
        add_pitches_sound(self, list(BAD_DOUBLED_THIRD), duration=1.2)
        self.play(
            FadeIn(VGroup(bad_extras, bad_label, *bad_heads.values())),
            Transform(rule, warning),
        )
        self.wait(1.6)

        # {[4]} Checkpoint: one soprano, two chords (the book's Ex. 19, fixed OMR)
        self.play(FadeOut(board), FadeOut(rule))
        xml = load_example(EXAMPLES / "ex19-soprano-c.musicxml")
        score = EngravedScore(xml)
        score.set_width(7.0)
        score.center()
        score.shift(DOWN * 0.4)
        choice = Text(
            "the same soprano C: root of I — or fifth of IV",
            font_size=28,
            color=BLUE,
        )
        choice.to_edge(DOWN, buff=0.8)
        events = example_events(xml)
        if events:
            add_events_sound(self, events)
        self.play(FadeIn(score), FadeIn(choice))
        self.wait(2.5)


class TheThreeCadences(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The cadences: how phrases end", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: grand staff with three cadence pairs
        staves, xs = grand_staff_for(6)
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        caption = None
        for i, (name, comment, first, second) in enumerate(CADENCES):
            # {[3]} Checkpoint: one cadence at a time, named, played, glossed
            drawn = VGroup()
            for j, (label_text, chord) in enumerate((first, second)):
                x = xs[2 * i + j]
                heads, extras = place_satb(staves, chord, x, duration="whole")
                label = Text(label_text, font_size=24, color=INK)
                label.move_to(staves["bass"].point_for(x + 0.6, -6))
                drawn.add(extras, label, *heads.values())
                add_pitches_sound(self, list(chord), duration=1.1)
                self.play(FadeIn(VGroup(extras, label, *heads.values())), run_time=0.6)
                self.wait(0.7)
            text = Text(f"{name} — {comment}", font_size=26, color=BLUE)
            text.to_edge(DOWN, buff=0.8)
            if caption is None:
                caption = text
                self.play(FadeIn(caption))
            else:
                self.play(Transform(caption, text))
            self.wait(1.4)

        # {[4]} Checkpoint: the habits that connect chords well
        habits = Text(
            "common tone held · nearest note · no consecutive 5ths or 8ves",
            font_size=26,
        )
        habits.to_edge(DOWN, buff=0.8)
        self.play(Transform(caption, habits))
        self.wait(2.0)

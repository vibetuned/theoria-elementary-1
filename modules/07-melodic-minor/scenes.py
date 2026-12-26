"""Module 07 lessons (Kitson ch. VII): the melodic minor scale — its two
shapes, the four figures that admit it, the chords for the raised sixth
and the flattened seventh, and the false relation.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/07-melodic-minor/scenes.py TheRaisedSixth -w -l
"""

from manimlib import LEFT, FadeIn, FadeOut, Transform, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.chords import play_chords, play_voice
from theoria.notation.lesson import LessonScene, NoteRow, bold, bracket, play_row, step_marks
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

KEY = "a"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
# rising 5-#6-#7-8 in the soprano, the raised sixth on ii6 or on IV
I_UNDER_E = ("A2", "E3", "C4", "E4")
II6_RAISED = ("D3", "B3", "B3", "F#4")  # one F sharp, never two
V_UNDER_GS = ("E3", "B3", "E4", "G#4")
I_ARRIVAL = ("A2", "C4", "E4", "A4")
I_UNDER_E_LOW = ("A2", "A3", "C4", "E4")
IV_RAISED = ("D3", "A3", "D4", "F#4")  # D, F sharp, A: a major IV
V_UNDER_GS_LOW = ("E3", "E3", "B3", "G#4")
I_ARRIVAL_LOW = ("A2", "E3", "C4", "A4")
# falling 8-b7-6-5: the flattened seventh on v (doubled: the soprano walks
# the figure) or on III; the leading note returns two chords later
I_FROM_A = ("A2", "E3", "C4", "A4")
V_MINOR = ("E3", "G3", "B3", "G4")
III_FLAT = ("C3", "C4", "E4", "G4")
IV_UNDER_F = ("D3", "A3", "D4", "F4")
V_UNDER_E = ("E3", "G#3", "B3", "E4")
I_CLOSE = ("A2", "A3", "C4", "E4")
# false relations: the two forms of a degree in neighbouring chords
II_RAISED = ("B2", "B3", "D4", "F#4")

ASCENT_II = [("i", I_UNDER_E), ("ii6", II6_RAISED), ("V", V_UNDER_GS), ("i", I_ARRIVAL)]
ASCENT_IV = [("i", I_UNDER_E_LOW), ("IV", IV_RAISED), ("V", V_UNDER_GS_LOW), ("i", I_ARRIVAL_LOW)]
DESCENT_V = [("i", I_FROM_A), ("v", V_MINOR), ("iv", IV_UNDER_F), ("V", V_UNDER_E), ("i", I_CLOSE)]
DESCENT_III = [("i", I_FROM_A), ("III", III_FLAT), ("iv", IV_UNDER_F), ("V", V_UNDER_E), ("i", I_CLOSE)]

CHORD_EXAMPLES = {
    "ascent-ii6": {"key": KEY, "chords": ASCENT_II},
    "ascent-iv": {"key": KEY, "chords": ASCENT_IV},
    "descent-v": {"key": KEY, "chords": DESCENT_V},
    "descent-iii": {"key": KEY, "chords": DESCENT_III},
    "sevenths-clash": {"key": KEY, "chords": [("v", V_MINOR), ("V", V_UNDER_E)], "expect": {"KIT-CROSS-REL"}},
    "sixths-clash": {"key": KEY, "chords": [("iv", IV_UNDER_F), ("ii", II_RAISED)], "expect": {"KIT-CROSS-REL"}},
}

CHORD_SECONDS = 1.3
ROW_SS = 0.38
UP_Y, DOWN_Y = 2.0, -0.95  # two rows: rising above, falling below


def figured(staff: ChordStaff, i: int, roman: str, color=INK) -> VGroup:
    """A roman numeral under chord i; a trailing inversion figure ('I6/4')
    is stacked small to its right, as printed (ChordStaff.numeral figures)."""
    base = roman.rstrip("0123456789/")
    figure = roman[len(base):].replace("/", " ")
    return staff.numeral(i, base, color=color, figures=figure or None)


def numerals(staff: ChordStaff, labels) -> VGroup:
    return VGroup(*(figured(staff, i, label) for i, label in enumerate(labels)))


def satb(entries):
    return [chord for _, chord in entries]


def labels(entries):
    return [label for label, _ in entries]


def letter_for(row: NoteRow, text: str, color=INK):
    """A figure letter (a, b, c, d) left of a row's clef."""
    mob = bold(text, 40, color)
    mob.next_to(row.staff, LEFT, buff=0.35)
    return mob


# ---------------------------------------------------------------------------


class TheMelodicMinor(LessonScene):
    def marks(self, row, pitches):
        """W / H marks above a row, rising or falling alike."""
        half, whole = self.t("half"), self.t("whole")
        labels = {1: half, -1: half, 2: whole, -2: whole}
        return step_marks(row, pitches, labels=labels, size=34,
                          color_for=lambda i, text: HIGHLIGHT if text == half else BLUE)

    def construct(self):
        # {[1]} Checkpoint: title; the harmonic minor's gap
        self.title(tag=True)
        harmonic = ["E4", "F4", "G#4", "A4"]
        row = NoteRow(harmonic, duration="whole", staff_space=ROW_SS, spacing_ss=5.0).place(0.0, UP_Y)
        degrees = row.labels_under(["5", "6", "7", "8"], size=34, color=MUTED)
        self.play(FadeIn(row), FadeIn(degrees), run_time=0.5)
        top = row.staff.get_top()[1] + 0.35
        gap = bracket(row.note_x(1), row.note_x(2), top, self.t("aug2"), color=RED, below=False)
        row.notes[1].set_color(RED)
        row.notes[2].set_color(RED)
        self.say("gap")
        self.play(FadeIn(gap), run_time=0.3)
        play_row(self, row, harmonic, seconds=0.75, keep=True)
        self.settle(0.6)

        # {[2]} Checkpoint: going up, raise the sixth too
        rising = ["E4", "F#4", "G#4", "A4"]
        up = NoteRow(rising, duration="whole", staff_space=ROW_SS, spacing_ss=5.0).place(0.0, UP_Y)
        up.notes[1].set_color(HIGHLIGHT)
        up.notes[2].set_color(HIGHLIGHT)
        marks = self.marks(up, rising)
        self.play(FadeOut(gap), Transform(row, up), run_time=0.6)
        self.remove(row)
        self.add(up)
        self.say("up")
        self.play(FadeIn(marks), run_time=0.3)
        play_row(self, up, rising, seconds=0.75, keep=True)
        self.settle(0.6)

        # {[3]} Checkpoint: coming down, the naturals return
        falling = ["A4", "G4", "F4", "E4"]
        down = NoteRow(falling, duration="whole", staff_space=ROW_SS, spacing_ss=5.0).place(0.0, DOWN_Y)
        down.notes[1].set_color(BLUE)
        down.notes[2].set_color(BLUE)
        down_marks = self.marks(down, falling)
        self.play(FadeOut(degrees), FadeIn(down), run_time=0.5)
        self.say("down")
        self.play(FadeIn(down_marks), run_time=0.3)
        play_row(self, down, falling, seconds=0.75, keep=True)
        self.settle(0.6)

        # {[4]} Checkpoint: one scale, two shapes
        self.say("two")
        play_row(self, up, rising, seconds=0.55, keep=True)
        play_row(self, down, falling, seconds=0.55, keep=True)
        self.settle(0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class TheFourFigures(LessonScene):
    FIGURES = {
        "a": (["E4", "F#4", "G#4", "A4"], ["5", "6", "7", "8"], HIGHLIGHT),
        "b": (["A4", "F#4", "G#4", "A4"], ["8", "6", "7", "8"], HIGHLIGHT),
        "c": (["A4", "G4", "F4", "E4"], ["8", "7", "6", "5"], BLUE),
        "d": (["E4", "G4", "F4", "E4"], ["5", "7", "6", "5"], BLUE),
    }

    def figure_row(self, name, staff_space, spacing_ss, x, y, **kwargs):
        pitches, _, color = self.FIGURES[name]
        row = NoteRow(pitches, duration="whole", staff_space=staff_space, spacing_ss=spacing_ss, **kwargs).place(x, y)
        for k, pitch in enumerate(pitches):
            if pitch[0] in "FG":  # the altered (or restored) sixth and seventh
                row.notes[k].set_color(color)
        return row

    def show(self, name, previous=None):
        """One figure, big, with its degree numbers; played."""
        pitches, degree_names, color = self.FIGURES[name]
        row = self.figure_row(name, ROW_SS, 5.0, 0.4, 0.75)
        degrees = row.labels_under(degree_names, size=32, color=MUTED)
        for k, pitch in enumerate(pitches):
            if pitch[0] in "FG":
                degrees[k].set_color(color)
        group = VGroup(row, letter_for(row, name), degrees)
        if previous is not None:
            self.play(FadeOut(previous), run_time=0.3)
        self.play(FadeIn(group), run_time=0.4)
        play_row(self, row, pitches, seconds=0.6, keep=True)
        self.wait(0.4)
        return group

    def construct(self):
        # {[1]} Checkpoint: title; the rising figures a and b
        self.title(tag=True)
        self.say("rising")
        shown = self.show("a")
        shown = self.show("b", shown)
        self.settle(0.4)

        # {[2]} Checkpoint: the falling figures c and d
        self.say("falling")
        shown = self.show("c", shown)
        shown = self.show("d", shown)
        self.settle(0.4)

        # {[3]} Checkpoint: only these four
        self.play(FadeOut(shown), run_time=0.3)
        grid = VGroup()
        for name, x, y in (("a", -3.2, 1.55), ("b", 3.8, 1.55), ("c", -3.2, -0.95), ("d", 3.8, -0.95)):
            row = self.figure_row(name, 0.34, 3.4, x, y, left_margin_ss=4.8, right_margin_ss=1.2)
            grid.add(VGroup(row, letter_for(row, name)))
        self.play(FadeIn(grid), run_time=0.5)
        self.caption("only", extra=0.8)

        # {[4]} Checkpoint: remember
        self.remember()


class TheRaisedSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the rising line in the soprano
        self.title(tag=True)
        staff = ChordStaff(satb(ASCENT_II), key=KEY)
        marks = numerals(staff, labels(ASCENT_II))
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        self.say("line")
        play_voice(self, staff, "soprano", seconds=0.8)
        self.settle(0.4)

        # {[2]} Checkpoint: F sharp on ii6 — the fifth made perfect
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        marks[1].set_color(HIGHLIGHT)
        fifth = staff.interval(1, "tenor", "soprano", self.t("fifth"), color=BLUE)
        self.say("ii")
        self.play(FadeIn(fifth), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: or F sharp on IV, now major
        staff = ChordStaff(satb(ASCENT_IV), key=KEY)
        marks = numerals(staff, labels(ASCENT_IV))
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        marks[1].set_color(HIGHLIGHT)
        self.say("iv")
        play_chords(self, staff, seconds=CHORD_SECONDS)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        self.settle(0.6)

        # {[4]} Checkpoint: never doubled — one voice carries it
        rise = staff.arrow(1, 2, "soprano", color=HIGHLIGHT)
        self.say("once")
        self.play(FadeIn(rise), run_time=0.3)
        add_pitches_sound(self, staff.pitches(1), duration=1.4)
        self.wait(1.4)
        play_voice(self, staff, "soprano", order=[1, 2, 3], seconds=0.8)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheFlatSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three chords hold G natural
        self.title(tag=True)
        triads = (["C4", "E4", "G4"], ["E4", "G4", "B4"], ["G4", "B4", "D5"])
        row = NoteRow(list(triads), duration="whole", staff_space=ROW_SS, spacing_ss=8.0).place(0.0, 1.0)
        names = row.labels_under(["III", "v", "VII"], size=44)
        for k, g_index in enumerate((2, 1, 0)):  # where G sits in each triad
            row.tones(k)[g_index].set_color(BLUE)
        self.play(FadeIn(row), FadeIn(names), run_time=0.5)
        self.say("three")
        for chord in triads:
            add_pitches_sound(self, chord, duration=1.0)
            self.wait(1.1)
        self.settle(0.5)
        self.clear_stage()

        # {[2]} Checkpoint: the falling line in four parts
        staff = ChordStaff(satb(DESCENT_V), key=KEY)
        marks = numerals(staff, labels(DESCENT_V))
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        self.say("line")
        play_voice(self, staff, "soprano", seconds=0.8)
        self.settle(0.3)

        # {[3]} Checkpoint: G natural rides v
        staff.voice(1, "soprano").set_color(BLUE)
        marks[1].set_color(BLUE)
        self.say("v")
        play_chords(self, staff, seconds=CHORD_SECONDS)
        staff.voice(1, "soprano").set_color(BLUE)
        self.settle(0.5)

        # {[4]} Checkpoint: doubled, because the soprano walks the figure
        staff.voice(1, "tenor").set_color(BLUE)
        walk = VGroup(*(staff.connect(i, i + 1, "soprano", color=BLUE, width=6) for i in range(3)))
        self.say("double")
        self.play(FadeIn(walk), run_time=0.4)
        add_pitches_sound(self, staff.pitches(1), duration=1.6)
        self.settle(0.6)

        # {[5]} Checkpoint: III serves as well
        other = ChordStaff(satb(DESCENT_III), key=KEY)
        other.chord(1).set_color(BLUE)
        new_mark = figured(other, 1, "III", color=BLUE)
        self.play(FadeOut(walk), Transform(staff.chord(1), other.chord(1)), Transform(marks[1], new_mark), run_time=0.6)
        swapped = ChordStaff(satb(DESCENT_III), key=KEY)
        self.remove(staff)
        self.add(swapped)
        swapped.voice(1, "soprano").set_color(BLUE)
        self.say("iii")
        play_chords(self, swapped, seconds=CHORD_SECONDS)
        swapped.voice(1, "soprano").set_color(BLUE)
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class NeverSideBySide(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; G natural then G sharp — the clash
        self.title(tag=True)
        staff = ChordStaff([V_MINOR, V_UNDER_E], key=KEY, width=9.5)
        marks = numerals(staff, ["v", "V"])
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        for i, voice in ((0, "tenor"), (0, "soprano"), (1, "tenor")):
            staff.voice(i, voice).set_color(RED)
        clash = staff.connect(0, 1, "tenor", color=RED, width=6)
        verdict = staff.above(1, self.t("false"), color=RED, size=30)
        self.say("clash")
        self.play(FadeIn(clash), FadeIn(verdict), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        for i, voice in ((0, "tenor"), (0, "soprano"), (1, "tenor")):
            staff.voice(i, voice).set_color(RED)
        self.settle(0.6)
        self.clear_stage()

        # {[2]} Checkpoint: F natural then F sharp — the same clash
        staff = ChordStaff([IV_UNDER_F, II_RAISED], key=KEY, width=9.5)
        marks = numerals(staff, ["iv", "ii"])
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        staff.voice(0, "soprano").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        clash = staff.connect(0, 1, "soprano", color=RED, width=6)
        verdict = staff.above(1, self.t("false"), color=RED, size=30)
        self.say("sixths")
        self.play(FadeIn(clash), FadeIn(verdict), run_time=0.3)
        play_chords(self, staff, seconds=CHORD_SECONDS)
        staff.voice(0, "soprano").set_color(RED)
        staff.voice(1, "soprano").set_color(RED)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: one chord between them
        staff = ChordStaff(satb(DESCENT_V), key=KEY)
        marks = numerals(staff, labels(DESCENT_V))
        self.play(FadeIn(staff), FadeIn(marks), run_time=0.5)
        for voice in ("tenor", "soprano"):
            staff.voice(1, voice).set_color(BLUE)
        staff.voice(3, "tenor").set_color(GREEN)
        gap = staff.connect(1, 3, "tenor", color=GREEN, width=6)
        self.say("later")
        self.play(FadeIn(gap), run_time=0.3)
        play_chords(self, staff, order=[1, 2, 3], seconds=CHORD_SECONDS, last=1.6)
        for voice in ("tenor", "soprano"):
            staff.voice(1, voice).set_color(BLUE)
        staff.voice(3, "tenor").set_color(GREEN)
        self.settle(0.5)

        # {[4]} Checkpoint: the leading note rises home
        rise = staff.arrow(3, 4, "tenor", color=GREEN)
        self.say("close")
        self.play(FadeIn(rise), run_time=0.3)
        play_chords(self, staff, seconds=1.1, last=2.0)
        staff.voice(3, "tenor").set_color(GREEN)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()

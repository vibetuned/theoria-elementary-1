"""Module 15 lessons (Kitson ch. XV): auxiliary notes — the step away and
back over a held chord, upper auxiliaries (diatonic; the harmonic minor and
its minor seventh), the distances of lower auxiliaries below root, third
and fifth, and the accented auxiliary and appoggiatura.

Rhythm in a voice: the chord is written twice with its lower voices TIED
(the harmony holds), and the auxiliary sits between the two statements of
the soprano's note (ChordStaff.note_between) — tone, neighbour, the same
tone again, exactly as the sound plays it. An accented auxiliary takes a
beat of its own (a whole note with an accent mark), struck with the chord.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES (checked by
tests/test_scene_examples.py) and every auxiliary in AUX_EXAMPLES (checked
by tests/test_kitson15.py against Kitson's ch. XV rules).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/15-auxiliary-notes/scenes.py TheAuxiliaryNote -w -l
"""

import numpy as np
from manimlib import UP, Arrow, FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.lesson import LABEL_SIZE, STAGE_BOTTOM, STAGE_TOP_TAGGED, LessonScene, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, RED

VOICES = ("bass", "tenor", "alto", "soprano")

# --- every four-part chord the videos show (bass, tenor, alto, soprano) ---
I_ON_C = ("C3", "G3", "E4", "C5")  # soprano on the root
I_ON_E = ("C3", "C4", "G4", "E5")  # soprano on the third
I_ON_G = ("C3", "C4", "E4", "G4")  # soprano on the fifth
V_ON_G = ("G2", "B3", "D4", "G4")  # soprano on the root of V
V_MINOR = ("E3", "B3", "G#4", "E5")  # A minor
IV_MINOR = ("D3", "A3", "D4", "F4")  # A minor, soprano on F
VI_ON_E = ("A2", "C4", "A4", "E5")  # minor third: soprano on the fifth
V_BEFORE = ("G2", "G3", "D4", "B4")  # B leaps to the appoggiatura D
I_STRUCK = ("C3", "G3", "E4", None)  # the beat where the soprano sounds the auxiliary

CHORD_EXAMPLES = {
    "tonics": {"key": "C", "connect": False, "chords": [("I", I_ON_C), ("I", I_ON_E), ("I", I_ON_G)]},
    "dominant": {"key": "C", "connect": False, "chords": [("V", V_ON_G)]},
    "submediant": {"key": "C", "connect": False, "chords": [("vi", VI_ON_E)]},
    "minor": {"key": "a", "connect": False, "chords": [("V", V_MINOR), ("iv", IV_MINOR)]},
    "accented": {"key": "C", "chords": [("I", I_ON_C), ("I", I_ON_C)]},
    "appoggiatura": {"key": "C", "chords": [("V", V_BEFORE), ("I", I_ON_C)]},
}

# every auxiliary shown: the chord, the decorated voice, the neighbour, and
# the ch. XV rule a deliberately wrong one exists to show
AUX_EXAMPLES = {
    "upper": {"key": "C", "chord": ("I", I_ON_C), "voice": "soprano", "aux": "D5"},
    "lower": {"key": "C", "chord": ("I", I_ON_C), "voice": "soprano", "aux": "B4"},
    "upper-chromatic": {"key": "C", "chord": ("I", I_ON_E), "voice": "soprano", "aux": "F#5", "expect": {"KIT-AUX-UP"}},
    "upper-diatonic": {"key": "C", "chord": ("I", I_ON_E), "voice": "soprano", "aux": "F5"},
    "minor-v-melodic": {"key": "a", "chord": ("V", V_MINOR), "voice": "soprano", "aux": "F#5", "expect": {"KIT-AUX-UP"}},
    "minor-v-harmonic": {"key": "a", "chord": ("V", V_MINOR), "voice": "soprano", "aux": "F5"},
    "minor-iv-gaping": {"key": "a", "chord": ("iv", IV_MINOR), "voice": "soprano", "aux": "G#4", "expect": {"KIT-AUG2"}},
    "minor-iv-seventh": {"key": "a", "chord": ("iv", IV_MINOR), "voice": "soprano", "aux": "G4"},
    "root-tone": {"key": "C", "chord": ("V", V_ON_G), "voice": "soprano", "aux": "F4", "expect": {"KIT-AUX-LOW"}},
    "root-semitone": {"key": "C", "chord": ("V", V_ON_G), "voice": "soprano", "aux": "F#4"},
    "third-tone": {"key": "C", "chord": ("I", I_ON_E), "voice": "soprano", "aux": "D5"},
    "third-semitone": {"key": "C", "chord": ("I", I_ON_E), "voice": "soprano", "aux": "D#5"},
    "fifth-tone": {"key": "C", "chord": ("I", I_ON_G), "voice": "soprano", "aux": "F4", "expect": {"KIT-AUX-LOW"}},
    "fifth-semitone": {"key": "C", "chord": ("I", I_ON_G), "voice": "soprano", "aux": "F#4"},
    "fifth-minor-third": {"key": "C", "chord": ("vi", VI_ON_E), "voice": "soprano", "aux": "D5"},
    "accented": {"key": "C", "chord": ("I", I_ON_C), "voice": "soprano", "aux": "D5"},
    "appoggiatura": {"key": "C", "chord": ("I", I_ON_C), "voice": "soprano", "aux": "D5"},
}

PAIR_WIDTH = 9.5
LABELLED = 2.8  # stage top leaving room for a label above the system


# --- local helpers ----------------------------------------------------------


def system(chords, key: str = "C", width: float = 12.6, top: float = STAGE_TOP_TAGGED) -> ChordStaff:
    """A ChordStaff with extra room under its notes: the ties of the held
    voices hang below the bass, and the numerals go under the ties."""
    staff = ChordStaff(chords, key=key, width=width, bounds=None)
    return staff.fit(top, STAGE_BOTTOM + 0.2, numeral_room=1.05)


def numerals(staff: ChordStaff, labels, size: float = 42) -> VGroup:
    """Numerals under the system, clear of the bass ties."""
    return VGroup(*(staff.numeral(i, label, size=size, buff=0.55) for i, label in enumerate(labels) if label))


def aux_note(staff: ChordStaff, i: int, pitch: str, color, voice: str = "soprano") -> VGroup:
    """The auxiliary between chord i and i+1 — nudged right when it carries
    an accidental, so the sign keeps clear of chord i."""
    frac = 0.58 if ("#" in pitch[1:] or "-" in pitch[1:]) else 0.5
    return staff.note_between(i, voice, pitch, frac=frac, color=color)


def held(staff: ChordStaff, i: int, j: int, voices=("bass", "tenor", "alto"), color=INK) -> VGroup:
    """Ties from chord i to chord j in the voices that hold."""
    return VGroup(*(staff.tie(i, voice, color=color, j=j) for voice in voices))


def tag_above(staff: ChordStaff, mob, text: str, color=INK) -> VGroup:
    """A small label above the system, over `mob` (an auxiliary note)."""
    label = words(text, LABEL_SIZE, color)
    top = max(staff.notes_top(), mob.get_top()[1])
    label.move_to(np.array([mob.get_center()[0], top + 0.4, 0.0]))
    return label


def accent(staff: ChordStaff, mob, color) -> SmuflGlyph:
    """An accent mark (>) over a note, clear of the staff lines."""
    mark = SmuflGlyph("articAccentAbove", staff_space=staff.staff_space, color=color)
    mark.next_to(mob, UP, buff=0.18)
    floor = staff.staves["treble"].get_top()[1] + 0.15
    if mark.get_bottom()[1] < floor:
        mark.shift(UP * (floor - mark.get_bottom()[1]))
    return mark


def _colours(mobs):
    return [(m, m.get_color()) for mob in mobs for m in mob.family_members_with_points()]


def _put_back(saved):
    for m, c in saved:
        m.set_color(c)


def wave(scene, staff: ChordStaff, i: int, pitch: str, extra, voice: str = "soprano",
         first: float = 1.3, step: float = 0.7, back: float = 1.8, color=HIGHLIGHT):
    """Play chord i, the auxiliary `pitch` in `voice`, and that voice's
    return (chord i+1), the other voices held throughout — each part lit
    while it sounds, its colours restored afterwards."""
    v = VOICES.index(voice)
    tone, again = staff.chords[i][v], staff.chords[i + 1][v]
    others = tuple(p for k, p in enumerate(staff.chords[i]) if k != v)
    add_events_sound(scene, [
        (0.0, others, (first + step + back) * 0.98),
        (0.0, (tone,), first * 0.95),
        (first, (pitch,), step * 0.95),
        (first + step, (again,), back * 0.95),
    ])
    saved = _colours([staff.chord(i), staff.chord(i + 1), extra])
    staff.light(i, color)
    scene.wait(first)
    _put_back([(m, c) for m, c in saved if m in staff.voice(i, v).family_members_with_points()])
    extra.set_color(color)
    scene.wait(step)
    _put_back([(m, c) for m, c in saved if m in extra.family_members_with_points()])
    staff.light(i + 1, color)
    scene.wait(back)
    _put_back(saved)


# ---------------------------------------------------------------------------


class TheAuxiliaryNote(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; one chord, held — the soprano on C
        self.title(tag=True)
        staff = system([I_ON_C, I_ON_C, I_ON_C])
        ties = VGroup(held(staff, 0, 1), held(staff, 1, 2))
        self.play(FadeIn(staff), FadeIn(ties), FadeIn(numerals(staff, ["I", "I", "I"])), run_time=0.5)
        for i in range(3):
            staff.voice(i, "soprano").set_color(BLUE)
        add_pitches_sound(self, list(I_ON_C), duration=2.4)
        self.caption("held")

        # {[2]} Checkpoint: up a step to D and back — the upper auxiliary
        upper = aux_note(staff, 0, "D5", GREEN)
        self.play(FadeIn(upper, scale=0.8), run_time=0.4)
        self.say("upper")
        wave(self, staff, 0, "D5", upper)
        self.settle()

        # {[3]} Checkpoint: down a step to B and back — the lower auxiliary
        lower = aux_note(staff, 1, "B4", GREEN)
        self.play(FadeIn(lower, scale=0.8), run_time=0.4)
        self.say("lower")
        wave(self, staff, 1, "B4", lower)
        self.settle()

        # {[4]} Checkpoint: the whole soprano line over the held chord
        self.say("line")
        beats = [(0.0, 1.0), (1.0, 0.6), (1.6, 1.0), (2.6, 0.6), (3.2, 1.6)]
        line = ["C5", "D5", "C5", "B4", "C5"]
        add_events_sound(self, [(0.0, tuple(I_ON_C[:3]), 4.7)] + [(t, (p,), d * 0.95) for (t, d), p in zip(beats, line)])
        notes = [staff.voice(0, "soprano"), upper, staff.voice(1, "soprano"), lower, staff.voice(2, "soprano")]
        for mob, (_, d) in zip(notes, beats):
            saved = _colours([mob])
            mob.set_color(HIGHLIGHT)
            self.wait(d)
            _put_back(saved)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class UpperAuxiliaries(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — a chromatic step above
        self.title(tag=True)
        staff = system([I_ON_E, I_ON_E], width=PAIR_WIDTH)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, ["I", "I"])), run_time=0.5)
        wrong = aux_note(staff, 0, "F#5", RED)
        self.play(FadeIn(wrong, scale=0.8), run_time=0.4)
        self.say("wrong", color=RED)
        wave(self, staff, 0, "F#5", wrong)
        self.settle()

        # {[2]} Checkpoint: right — the next note of the scale, F
        right = aux_note(staff, 0, "F5", GREEN)
        self.play(FadeOut(wrong), FadeIn(right, scale=0.8), run_time=0.4)
        self.say("right")
        wave(self, staff, 0, "F5", right)
        self.settle(0.6)

        # {[3]} Checkpoint: remember
        self.remember()


class UpperAuxiliariesInMinor(LessonScene):
    def pair(self, chord, label, wrong_pitch, right_pitch, wrong_key, right_key):
        """One chord twice (A minor), its soprano decorated wrongly, then rightly."""
        staff = system([chord, chord], key="a", width=PAIR_WIDTH)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, [label, label])), run_time=0.5)
        wrong = aux_note(staff, 0, wrong_pitch, RED)
        self.play(FadeIn(wrong, scale=0.8), run_time=0.4)
        self.say(wrong_key, color=RED)
        wave(self, staff, 0, wrong_pitch, wrong)
        self.settle()
        right = aux_note(staff, 0, right_pitch, GREEN)
        self.play(FadeOut(wrong), FadeIn(right, scale=0.8), run_time=0.4)
        self.say(right_key)
        wave(self, staff, 0, right_pitch, right)
        self.settle()

    def construct(self):
        # {[1]} Checkpoint: title; over V — the harmonic minor's F, not F#
        self.title(tag=True)
        self.pair(V_MINOR, "V", "F#5", "F5", "wrong-v", "right-v")
        self.clear_stage()

        # {[2]} Checkpoint: above F — G natural, not the gaping G#
        self.pair(IV_MINOR, "iv", "G#4", "G4", "wrong-iv", "right-iv")

        # {[3]} Checkpoint: remember
        self.remember()


def distance_beat(scene, staff: ChordStaff, pitch: str, color, distance_key: str, caption_key: str, previous=None):
    """The lower-auxiliary lessons' beat: decorate chord 0's soprano with
    `pitch`, label its distance above the system, play it."""
    extra = aux_note(staff, 0, pitch, color)
    label = tag_above(staff, extra, scene.t(distance_key), color=color)
    fades = [FadeIn(extra, scale=0.8), FadeIn(label)]
    if previous is not None:
        fades.append(FadeOut(previous))
    scene.play(*fades, run_time=0.4)
    scene.say(caption_key, color=RED if color == RED else INK)
    wave(scene, staff, 0, pitch, extra)
    scene.settle()
    return VGroup(extra, label)


class BelowTheRoot(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — a whole tone below G
        self.title(tag=True)
        staff = system([V_ON_G, V_ON_G], width=PAIR_WIDTH, top=LABELLED)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, ["V", "V"])), run_time=0.5)
        shown = distance_beat(self, staff, "F4", RED, "tone", "wrong")

        # {[2]} Checkpoint: right — the semitone, F#
        distance_beat(self, staff, "F#4", GREEN, "semitone", "right", previous=shown)
        self.wait(0.4)

        # {[3]} Checkpoint: remember
        self.remember()


class BelowTheThird(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a whole tone below E — fine
        self.title(tag=True)
        staff = system([I_ON_E, I_ON_E], width=PAIR_WIDTH, top=LABELLED)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, ["I", "I"])), run_time=0.5)
        shown = distance_beat(self, staff, "D5", GREEN, "tone", "tone-ok")

        # {[2]} Checkpoint: a semitone below E — fine too
        distance_beat(self, staff, "D#5", GREEN, "semitone", "semitone-ok", previous=shown)
        self.wait(0.4)

        # {[3]} Checkpoint: remember
        self.remember()


class BelowTheFifth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — a whole tone below G in C major
        self.title(tag=True)
        staff = system([I_ON_G, I_ON_G], width=PAIR_WIDTH, top=LABELLED)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, ["I", "I"])), run_time=0.5)
        shown = distance_beat(self, staff, "F4", RED, "tone", "wrong")

        # {[2]} Checkpoint: right — the semitone, F#
        distance_beat(self, staff, "F#4", GREEN, "semitone", "right", previous=shown)
        self.clear_stage()

        # {[3]} Checkpoint: in vi the third is minor — a tone below the fifth is fine
        staff = system([VI_ON_E, VI_ON_E], width=PAIR_WIDTH, top=LABELLED)
        self.play(FadeIn(staff), FadeIn(held(staff, 0, 1)), FadeIn(numerals(staff, ["vi", "vi"])), run_time=0.5)
        distance_beat(self, staff, "D5", GREEN, "tone", "minor")
        self.wait(0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheAppoggiatura(LessonScene):
    def strike(self, staff: ChordStaff, pitch: str, color=HIGHLIGHT, first: float = 1.3,
               beat: float = 1.1, back: float = 1.8):
        """Draw the accented auxiliary on beat 2 (chord 1, struck with the
        lower voices), tie the lower voices into beat 3, and play: chord 0,
        then chord 1 with the accented note, then its return."""
        extra = staff.note_between(1, "soprano", pitch, frac=0.0, duration="whole", color=color)
        mark = accent(staff, extra, color)
        ties = held(staff, 1, 2)
        self.play(FadeIn(staff.chord(1)), FadeIn(extra), FadeIn(mark), FadeIn(ties), run_time=0.4)
        lower = tuple(p for p in staff.chords[1] if p is not None)
        events = [
            (0.0, tuple(staff.pitches(0)), first * 0.95, 80),
            (first, lower, (beat + back) * 0.98, 80),
            (first, (pitch,), beat * 0.95, 112),
            (first + beat, (staff.chords[2][3],), back * 0.95, 80),
        ]
        return extra, mark, events

    def perform(self, staff, extra, events, first: float = 1.3, beat: float = 1.1, back: float = 1.8):
        add_events_sound(self, events)
        saved = _colours([staff.chord(0), staff.chord(1), staff.chord(2), extra])
        staff.light(0, HIGHLIGHT)
        self.wait(first)
        _put_back(saved)
        staff.light(1, HIGHLIGHT)
        extra.set_color(HIGHLIGHT)
        self.wait(beat)
        _put_back([(m, c) for m, c in saved if m in extra.family_members_with_points()])
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        self.wait(back)
        _put_back(saved)

    def construct(self):
        # {[1]} Checkpoint: title; the accented auxiliary — struck on the beat
        self.title(tag=True)
        staff = system([I_ON_C, I_STRUCK, I_ON_C], top=LABELLED)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(2)),
                  FadeIn(numerals(staff, ["I", "I", "I"])), run_time=0.5)
        extra, mark, events = self.strike(staff, "D5", color=BLUE)
        self.say("accented")
        self.perform(staff, extra, events)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: approached by leap — B up to D, on the beat
        staff = system([V_BEFORE, I_STRUCK, I_ON_C], top=LABELLED)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(2)),
                  FadeIn(numerals(staff, ["V", "I", "I"])), run_time=0.5)
        extra, mark, events = self.strike(staff, "D5", color=GREEN)
        leap = VGroup(
            _arrow(staff.head(0, "soprano"), extra.get_center(), BLUE),
            _arrow(extra.get_center(), staff.head(2, "soprano"), GREEN),
        )
        self.play(FadeIn(leap), run_time=0.3)
        self.say("leap")
        self.perform(staff, extra, events)
        self.settle()

        # {[3]} Checkpoint: its name — the appoggiatura leans onto C
        self.say("name")
        self.perform(staff, extra, events)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


def _arrow(a, b, color) -> Arrow:
    """A motion arrow between two scene points (fill-coloured)."""
    unit = (b - a) / np.linalg.norm(b - a)
    return Arrow(a + unit * 0.3, b - unit * 0.3, buff=0, fill_color=color, thickness=4)

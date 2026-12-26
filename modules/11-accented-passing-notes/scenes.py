"""Module 11 lessons (Kitson ch. XI + appendix): accented passing notes —
struck with the chord, the strike rules, and Kitson's appendix case of the
natural G in A minor (no modulation, or a modulation to C major).

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against Kitson's
rules by tests/test_scene_examples.py; every accented passing note shown is
listed in ACCENTED_EXAMPLES and checked by tests/test_kitson11.py. The
appendix figures are the book's own (examples/, restored from the scan).

An accented passing note is drawn AT the chord it is struck with, its
resolution half a beat later (`ChordStaff.note_between`); the video says
which beat is strong and which weak; the other voices hold while the
soprano moves (`perform_steps`).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/elementary-1/modules/11-accented-passing-notes/scenes.py TheAccentedPassing -w -l
"""

from pathlib import Path

import numpy as np
from manimlib import Arrow, FadeIn, FadeOut, Transform, VGroup

from theoria.audio import add_events_sound
from theoria.core.examples import load_example
from theoria.notation.chords import ChordStaff
from theoria.notation.lesson import LessonScene, bold, lit_play, visible_parts, words
from theoria.notation.score import EngravedScore
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

EXAMPLES = Path(__file__).parent / "examples"
KEY = "C"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_UNDER_C = ("C3", "G3", "E4", "C5")  # C (B) A, I to IV: unaccented, then accented
IV_UNDER_A = ("F2", "F3", "C4", "A4")
I_UNDER_E = ("C3", "C4", "G4", "E5")  # E (D) C, I to IV
IV_C_IN_TENOR = ("F3", "C4", "A4", "C5")  # C already sounds in the tenor
IV_C_ALONE = ("F3", "A3", "F4", "C5")
II_UNDER_A = ("D3", "A3", "F4", "A4")  # A (G) F, ii to IV: F in the bass
IV_F_IN_BASS = ("F3", "A3", "C4", "F4")
I_UNDER_G = ("C3", "G3", "E4", "G4")  # G (F) E, I to I6: E in the bass
I6_E_IN_BASS = ("E3", "G3", "C4", "E4")

CHORD_EXAMPLES = {
    "i-iv": {"key": KEY, "chords": [("I", I_UNDER_C), ("IV", IV_UNDER_A)]},
    "against": {"key": KEY, "chords": [("I", I_UNDER_E), ("IV", IV_C_IN_TENOR)]},
    "clear": {"key": KEY, "chords": [("I", I_UNDER_E), ("IV", IV_C_ALONE)]},
    "bass": {"key": KEY, "chords": [("ii", II_UNDER_A), ("IV", IV_F_IN_BASS)]},
    "fourth": {"key": KEY, "chords": [("I", I_UNDER_G), ("I6", I6_E_IN_BASS)]},
}

# every accented passing note shown: struck in the soprano WITH the second
# chord of a CHORD_EXAMPLES pair, resolving onto its written soprano;
# `expect` lists the ch. XI rules it exists to break
ACCENTED_EXAMPLES = {
    "b-over-iv": {"chords": "i-iv", "note": "B4"},
    "d-against-c": {"chords": "against", "note": "D5", "expect": {"KIT-APN-STRIKE"}},
    "d-clear": {"chords": "clear", "note": "D5"},
    "g-over-bass-f": {"chords": "bass", "note": "G4"},
    "f-against-e": {"chords": "fourth", "note": "F4", "expect": {"KIT-APN-43"}},
}
UNACCENTED = ("i-iv", "B4")  # the same B first as an ordinary passing note

# the appendix figures, sounding as written (held notes are not re-struck):
# (start, pitches, length) in quarters
MELODY_EVENTS = [(0, ("A4",), 1), (1, ("G4",), 0.5), (1.5, ("F4",), 0.5), (2, ("E4",), 1)]
ANSWER_EVENTS = [(0, ("C3", "A3", "E4", "A4"), 1), (1, ("D3", "A3", "D4"), 1), (1, ("G4",), 0.5),
                 (1.5, ("F4",), 0.5), (2, ("E3", "G#3", "B3", "E4"), 1)]
IF_HARMONY_EVENTS = [(0, ("C3", "A3", "E4", "A4"), 1), (1, ("E3", "B3"), 2), (1, ("B3",), 0.5),
                     (1.5, ("A3",), 0.5), (2, ("G#3",), 1), (1, ("G#4",), 0.5), (1.5, ("F#4",), 0.5),
                     (2, ("E4",), 1)]
MODULATING_EVENTS = [(0, ("A2", "E3", "C4", "A4"), 1), (1, ("B2", "B3"), 1), (1, ("G3",), 2), (1, ("G4",), 0.5),
                     (1.5, ("F4",), 0.5), (2, ("C3", "C4", "E4"), 1)]
FIGURES = {  # file, its events
    "melody": ("appendix-melody.musicxml", MELODY_EVENTS),
    "answer": ("appendix-gsharp.musicxml", ANSWER_EVENTS),
    "if-harmony": ("appendix-if-harmony.musicxml", IF_HARMONY_EVENTS),
    "modulating": ("appendix-modulating.musicxml", MODULATING_EVENTS),
}
SOPRANO_G, SOPRANO_F = 4, 5  # note indices of the quick G and F in the grand-staff figures
SPQ = 0.9  # seconds per quarter for the appendix figures

VOICES = ("bass", "tenor", "alto", "soprano")
BEAT = 0.8  # seconds per beat
PAIR = {"width": 10.5, "spacing_ss": 14.0, "right_margin_ss": 5.5, "bounds": (2.6, -2.45)}  # beat words above


# --- sound and light for notes moving inside a voice ------------------------


def _snapshot(mob):
    return [(m, m.get_fill_color(), m.get_stroke_color()) for m in mob.family_members_with_points()]


def _put_back(saved):
    for m, fill, stroke in saved:
        m.set_fill(fill, recurse=False)
        m.set_stroke(stroke, recurse=False)


def perform_steps(scene, staff, steps, beat=BEAT, last=1.8, color=HIGHLIGHT):
    """Sound chords with notes moving inside a voice, each lit as it sounds.

    `steps` = [(i, {voice: [(pitch, mob), ...]}[, beats]), ...]: chord i of
    the staff; each listed voice sings its notes one beat each (mob None =
    the chord's own head), the last one held to the end of the step; the
    other voices hold through the step, which lasts `beats` beats (default:
    one per note of the busiest voice; the final step ends after `last`
    seconds on its last beat)."""
    events, cues, t = [], [], 0.0
    for k, (i, lines, *beats) in enumerate(steps):
        final = k == len(steps) - 1
        n = beats[0] if beats else max((len(notes) for notes in lines.values()), default=1)
        length = (n - 1) * beat + (last if final else beat)
        held = [v for v in VOICES if v not in lines and staff.chords[i][VOICES.index(v)] is not None]
        if held:
            events.append((t, tuple(staff.chords[i][VOICES.index(v)] for v in held), length * 0.97))
        for notes in lines.values():
            for b, (pitch, _) in enumerate(notes):
                end = t + (b + 1) * beat if b < len(notes) - 1 else t + length
                events.append((t + b * beat, (pitch,), (end - t - b * beat) * 0.97))
        for b in range(max((len(notes) for notes in lines.values()), default=1)):
            mobs = [staff.voice(i, v) for v in held]
            for v, notes in lines.items():
                _, mob = notes[min(b, len(notes) - 1)]
                mobs.append(mob if mob is not None else staff.voice(i, v))
            cues.append((t + b * beat, mobs))
        t += length
    add_events_sound(scene, events)
    clock, lit = 0.0, []
    for start, mobs in cues:
        if start > clock + 1e-3:
            scene.wait(start - clock)
            clock = start
        for saved in lit:
            _put_back(saved)
        lit = [_snapshot(m) for m in mobs]
        for m in mobs:
            m.set_color(color)
    scene.wait(max(t - clock, 0.0))
    for saved in lit:
        _put_back(saved)


def play_passing(scene, staff, voice, notes, mobs, i=0, **kwargs):
    """Chord i — the voice's own note on the strong beat, the passing
    note(s) on the weak beat(s) while the others hold — then chord i+1."""
    own = staff.chords[i][VOICES.index(voice)]
    line = [(own, None)] + list(zip(notes, mobs))
    perform_steps(scene, staff, [(i, {voice: line}), (i + 1, {})], **kwargs)


def head_x(mob) -> float:
    return mob[0].get_center()[0]


def beat_marks(scene, staff, xs_kinds, extra=()) -> VGroup:
    """'strong' / 'weak' over the beats, on one line above the music:
    xs_kinds = [(x, 'strong' | 'weak')]."""
    top = max([staff.notes_top()] + [m.get_top()[1] for m in extra])
    group = VGroup()
    for x, kind in xs_kinds:
        text = scene.t(f"{kind}-beat")
        mob = bold(text, 34, INK) if kind == "strong" else words(text, 34, MUTED)
        group.add(mob.move_to(np.array([x, top + 0.45, 0.0])))
    return group


def figured(staff: ChordStaff, i: int, roman: str, color=INK) -> VGroup:
    """A roman numeral under chord i; a trailing inversion figure ('I6/4')
    is stacked small to its right, as printed (ChordStaff.numeral figures)."""
    base = roman.rstrip("0123456789/")
    figure = roman[len(base):].replace("/", " ")
    return staff.numeral(i, base, color=color, figures=figure or None)


def numerals(staff, labels) -> VGroup:
    return VGroup(*(figured(staff, i, label) for i, label in enumerate(labels)))




def accented_heads(staff, accented, resolution, color=HIGHLIGHT):
    """The struck discord at chord 1's own x, its resolution a beat later
    (black heads: two short notes over the held chord)."""
    struck = staff.note_between(1, "soprano", accented, frac=0.0, color=color)
    lands = staff.note_between(1, "soprano", resolution, frac=0.75, color=INK)
    return struck, lands


def play_accented(scene, staff, accented, resolution, struck, lands, **kwargs):
    """Chord 0 for two beats, then chord 1 struck with the discord in the
    soprano (strong beat), which steps into its note (weak beat)."""
    perform_steps(scene, staff, [(0, {}, 2), (1, {"soprano": [(accented, struck), (resolution, lands)]})], **kwargs)


def accented_staff(scene, name, accented, color=HIGHLIGHT):
    """A pair from CHORD_EXAMPLES, its second chord's soprano split into the
    struck discord and its resolution; strong / weak marked."""
    first, second = (chord for _, chord in CHORD_EXAMPLES[name]["chords"])
    staff = ChordStaff([first, second[:3] + (None,)], key=KEY, **PAIR)
    struck, lands = accented_heads(staff, accented, second[3], color=color)
    marks = beat_marks(scene, staff, [(staff.x(0), "strong"), (head_x(struck), "strong"), (head_x(lands), "weak")],
                       extra=[struck, lands])
    labels = numerals(staff, [label for label, _ in CHORD_EXAMPLES[name]["chords"]])
    return staff, struck, lands, marks, labels, second[3]


def drawn_box(score) -> tuple[float, float, float, float]:
    """(left, right, bottom, top) of what an engraved score actually draws
    (not Verovio's page and its margins)."""
    parts = [m for m in visible_parts(score) if m.get_height() < score.get_height() * 0.9]
    return (min(m.get_left()[0] for m in parts), max(m.get_right()[0] for m in parts),
            min(m.get_bottom()[1] for m in parts), max(m.get_top()[1] for m in parts))


def figure(name, width, x=0.0, y=0.4, max_height=4.6):
    """A book figure engraved by Verovio, sized so the MUSIC (not the page
    with its margins) is `width` wide — at most `max_height` tall — and
    centred at (x, y)."""
    file, events = FIGURES[name]
    score = EngravedScore(load_example(EXAMPLES / file), options={"adjustPageWidth": True})
    left, right, bottom, top = drawn_box(score)
    score.scale(min(width / (right - left), max_height / (top - bottom)))
    left, right, bottom, top = drawn_box(score)
    score.shift(np.array([x - (left + right) / 2, y - (bottom + top) / 2, 0.0]))
    return score, events


def sound_figure(scene, score, events, keep=()):
    """Play an engraved figure, lit from its own timemap; `keep` = (index,
    colour) pairs re-coloured afterwards."""
    lit_play(scene, score, [(t * SPQ, p, d * SPQ) for t, p, d in events], seconds_per_quarter=SPQ)
    for index, color in keep:
        score.note(index).set_color(color)


def over(score, text, color=INK) -> VGroup:
    """A label above what an engraved figure actually draws."""
    left, right, _, top = drawn_box(score)
    return words(text, 34, color, weight="BOLD").move_to(np.array([(left + right) / 2, top + 0.4, 0.0]))


# ---------------------------------------------------------------------------


class TheAccentedPassing(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the passing note between the chords
        self.title(tag=True)
        name, note = UNACCENTED
        chords = [chord for _, chord in CHORD_EXAMPLES[name]["chords"]]
        staff = ChordStaff(chords, key=KEY, **PAIR)
        passing = staff.note_between(0, "soprano", note)
        marks = beat_marks(self, staff, [(staff.x(0), "strong"), (head_x(passing), "weak"), (staff.x(1), "strong")],
                           extra=[passing])
        labels = numerals(staff, ["I", "IV"])
        self.play(FadeIn(staff), FadeIn(labels), FadeIn(marks), FadeIn(passing), run_time=0.5)
        self.say("before")
        perform_steps(self, staff, [(0, {"soprano": [(chords[0][3], None), (note, passing)]}), (1, {})])
        self.settle(0.4)

        # {[2]} Checkpoint: the same B struck WITH the IV chord
        target, struck, lands, new_marks, new_labels, resolution = accented_staff(self, name, note)
        self.play(Transform(passing, struck), Transform(staff.voice(1, "soprano"), lands),
                  Transform(marks, new_marks), run_time=0.8)
        self.remove(staff, passing, marks, labels)
        self.add(target, struck, lands, new_marks, new_labels)
        self.say("strike")
        play_accented(self, target, note, resolution, struck, lands)
        self.settle(0.5)

        # {[3]} Checkpoint: it steps down into the chord note
        melt = Arrow(struck[0].get_center(), lands[0].get_center(), buff=0.18, fill_color=HIGHLIGHT, thickness=4)
        self.say("melt")
        self.play(FadeIn(melt), run_time=0.3)
        play_accented(self, target, note, resolution, struck, lands)
        self.settle(0.5)

        # {[4]} Checkpoint: best falling
        self.say("best")
        play_accented(self, target, note, resolution, struck, lands)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class StrikeRules(LessonScene):
    def pair(self, name, verdict_key, color, caption_key, mark_voice=None, mark_color=None):
        example = next(e for e in ACCENTED_EXAMPLES.values() if e["chords"] == name)
        note = example["note"]
        staff, struck, lands, marks, labels, resolution = accented_staff(self, name, note, color=color)
        self.play(FadeIn(staff), FadeIn(labels), FadeIn(marks), FadeIn(struck), FadeIn(lands), run_time=0.5)
        verdict = words(self.t(verdict_key), 30, color, weight="BOLD")
        verdict.next_to(struck, np.array([-1.0, 0.0, 0.0]), buff=0.5)
        verdict.set_y(staff.staves["treble"].get_bottom()[1] - 0.45)
        if mark_voice:
            staff.voice(1, mark_voice).set_color(mark_color)
        self.say(caption_key)
        self.play(FadeIn(verdict), run_time=0.3)
        play_accented(self, staff, note, resolution, struck, lands)
        if mark_voice:
            staff.voice(1, mark_voice).set_color(mark_color)
        self.settle(0.6)

    def construct(self):
        # {[1]} Checkpoint: title; struck against its own resolution
        self.title(tag=True)
        self.pair("against", "avoid", RED, "against", "tenor", RED)
        self.clear_stage()

        # {[2]} Checkpoint: no other voice holds the resolution
        self.pair("clear", "allowed", GREEN, "clear")
        self.clear_stage()

        # {[3]} Checkpoint: the exception — the resolution in the bass
        self.pair("bass", "allowed", GREEN, "bass", "bass", GREEN)
        self.clear_stage()

        # {[4]} Checkpoint: never the fourth against the third
        self.pair("fourth", "harsh", RED, "fourth", "bass", RED)

        # {[5]} Checkpoint: remember
        self.remember()


class TheAppendixCase(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the tune — A, quick G and F, E
        self.title(tag=True)
        melody, events = figure("melody", 7.0, max_height=2.6)
        self.play(FadeIn(melody), run_time=0.5)
        self.say("melody")
        sound_figure(self, melody, events)
        self.settle(0.3)
        self.caption("question")

        # {[2]} Checkpoint: Kitson's answer — G is an accented passing note
        answer, events = figure("answer", 6.0)
        answer.note(SOPRANO_G).set_color(HIGHLIGHT)
        self.play(FadeOut(melody), FadeIn(answer), run_time=0.5)
        self.say("answer")
        sound_figure(self, answer, events, keep=[(SOPRANO_G, HIGHLIGHT)])
        self.settle(0.5)

        # {[3]} Checkpoint: two quick notes are decoration
        self.say("quick")
        sound_figure(self, answer, events, keep=[(SOPRANO_G, HIGHLIGHT)])
        self.settle(0.5)

        # {[4]} Checkpoint: as harmony, G would be G sharp
        left, _ = figure("answer", 5.4, x=-3.4, y=0.2, max_height=4.4)
        left.note(SOPRANO_G).set_color(HIGHLIGHT)
        right, right_events = figure("if-harmony", 5.4, x=3.4, y=0.2, max_height=4.4)
        right.note(SOPRANO_G).set_color(BLUE)
        right.note(SOPRANO_F).set_color(BLUE)
        tags = VGroup(over(left, self.t("passing"), HIGHLIGHT), over(right, self.t("harmony"), BLUE))
        self.play(Transform(answer, left), FadeIn(right), FadeIn(tags), run_time=0.6)
        self.remove(answer)
        self.add(left)
        self.say("natural")
        sound_figure(self, right, right_events, keep=[(SOPRANO_G, BLUE), (SOPRANO_F, BLUE)])
        self.settle(0.5)

        # {[5]} Checkpoint: the natural G only leads down to F
        self.say("reason")
        sound_figure(self, left, events, keep=[(SOPRANO_G, HIGHLIGHT)])
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class OrModulate(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the same tune, later in a piece
        self.title(tag=True)
        melody, events = figure("melody", 7.0, max_height=2.6)
        self.play(FadeIn(melody), run_time=0.5)
        self.say("later")
        sound_figure(self, melody, events)
        self.settle(0.4)

        # {[2]} Checkpoint: G as a harmony note — V of C major
        score, events = figure("modulating", 6.0)
        score.note(SOPRANO_G).set_color(GREEN)
        self.play(FadeOut(melody), FadeIn(score), run_time=0.5)
        self.say("c-major")
        sound_figure(self, score, events, keep=[(SOPRANO_G, GREEN)])
        self.settle(0.5)

        # {[3]} Checkpoint: the phrase closes in C major
        self.say("key")
        sound_figure(self, score, events, keep=[(SOPRANO_G, GREEN)])
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()

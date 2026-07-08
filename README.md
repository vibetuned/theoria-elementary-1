# theoria — Elementary Harmony I (after Kitson)

Course content for **Elementary Harmony I**, a course of the
[theoria](https://github.com/vibetuned/theoria) music-theory learning platform.
This repository is consumed as a git submodule at `courses/elementary-1/` in the
main `theoria` engine repo.

Beginner curriculum after Kitson's *Elementary Harmony*, Part I
(Oxford University Press, 1920; public domain).
Scan: <https://archive.org/details/elementaryharmon01kits>

## Layout

- `course.yaml` — course manifest (module plan, book mapping)
- `omr-notes.md` — notes on reconstructing examples (the scan's OMR is unreliable)
- `modules/NN-slug/` — one directory per module:
  - `module.yaml` — title, book pages, lessons, exercise configs
  - `content/<lang>/` — lesson prose and narration (i18n by directory)
  - `scenes.py` — Manim scenes

The engine, exercise generators, and tests live in the main `theoria` repo; this
repository holds only course sources. Build outputs (`build/`) are produced there
and are never committed here.

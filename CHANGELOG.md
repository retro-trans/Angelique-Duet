# Changelog

## 0.8.0 (2026-12-29)

First public release. The patched disc is byte for byte the tested 0.1.0 build below; only the version number and file names changed.

## 0.1.0 (2026-12-28, local build, not released)

First complete translation. Disc SHA-1 `cb0754b88561b8b84c21b52614d8688aaeada4d5`.

### Text
- Translated all 22,387 script units in 78 banks and 333 program strings, with accuracy, editorial and proofreading passes.
- Glossary of names, titles, places and recurring terms.

### Program
- Proportional 12px English font with letter-pair packing for the two largest script banks.
- Name entry with English letters, a lower-case tab and names of up to 10 letters.
- Banks that no longer fit in place moved to free sectors of ZZZ.BIN. The executable keeps its size.

### Pictures
- Redrew the title, menus, name entry, signs, data cards, map labels, date plate and State of the Continent.
- Redrew the café menu (58 images), the 15 credits and the "Neoromance Game" card, all missed by the first inventory.

### Fixed during the playtest
- B01: the last word of narration lines was cut off.
- B02: the brand card at power-on was still in Japanese.
- B03: the gramophone showed the playing and the selected song as one run-on sentence.

### Tools
- Extraction, build, verification, patch, scene preview, playtest and UI map tools (see `docs/debug_tools.md`).
- The build works from a fresh copy of the repository: the extractor no longer runs out of memory in 32-bit Python, and missing
  work folders are created.

### License
- Tools under PolyForm Noncommercial 1.0.0. English text, docs and patches under CC BY-NC 4.0. See `LICENSE.md`.

### Known limits
- Movie voices have no subtitles. Very wide names can run over a full box. Not tested on real hardware.

# Changelog

## 0.8.2 (2026-12-30)

Fixes garbled text on the map, a wrong pronoun in four lines and one unclear line. Disc SHA-1 `15ca350d44ffc849632ba31dc6c5865527c533e6`.

### Fixed
- Garbled or missing dialogue on the map (0.8.0 and 0.8.1). The map text (files 161 and 187) stays in memory while other scenes load right
  behind it. The English files were about 750 to 830 bytes too long for that space, so after any visit the rival's last lines about where
  to go were overwritten. Both files now use the letter-pair codes and are about 28,000 bytes, below the original Japanese size (limit 34,816).
- At the rival's door, "busy" and "has a visitor" now say "she", for both heroines (4 lines; all said "he").
- Room visit, Angelique to Rosalia: "They're all so wonderful" now says "The Guardians are all so wonderful".

### Tools
- `build.py` and `verify.py` use the real limit for files 161 and 187 and stop if a file is over it. `preview.py` knows the two files are packed.

## 0.8.1 (2026-12-29)

English subtitles for the movies. The game text is the same as in 0.8.0. Disc SHA-1 `452147ef8746a213a72bd32d29dcf539169a19c5`.

### Movies
- 330 subtitles in all 40 movies with speech: the opening, the introduction of the Guardians, 36 confession and love scenes, and both Queen endings.
  Only the KOEI logo has none. White text with a dark outline, no box, in the style of our Angelique Special 2 patch.
- 14,087 frames are re-encoded inside the sectors they already had. The sound, the other 9,032 frames and the player code are unchanged.
- The lines come from speech recognition and have not been checked by a person who can hear them. `docs/review/movies.md` lists the doubtful ones.

### Tools
- `movies.py` (clip table, extraction) and `captions.py` (check, draw, encode, preview). `build.py` puts the movies on the disc, and `verify.py`
  checks that only frames with a subtitle changed. `patch.py` and `verify.py` handle large patches.

### Known limits
- The patch is much larger: about 121 MB when compressed (0.8.0: 1.1 MB).
- Not tested on real hardware.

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

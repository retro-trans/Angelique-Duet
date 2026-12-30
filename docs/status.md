# Project status (working notes, keep current)

## Commands
- `python tools/psxdisc.py "Angelique Duet (Japan).bin" work/source/files` extract disc files (local only)
- `python tools/script.py` round-trip check of all 78 banks; `python tools/units.py` export units
- `python tools/dump.py BANK [START COUNT] [--new]` list units; `python tools/import_tr.py BANK FILE` merge + lint
- `python tools/build.py --version 0.8.2` incremental build to work/output; `python tools/verify.py`, `python tools/patch.py`, `python tools/strip_jp.py` (before a commit); `tools/run.ps1` build + boot in private DuckStation
- `python tools/exescan.py` list EXE strings (work/source/text/exe.working.txt)
- `python tools/mips.py dis|func|xref|words ADDR` disassembly

## State of 0.8.2 (disc 15ca350d)
- 0.8.1 plus the map text fix and five changed lines, see CHANGELOG. `verify.py`: 0 problems. Full patch 121,369,817 bytes, decoded to the same SHA-1.
- Third public version, v0.8.2. Its upgrade patch starts from 0.8.1.

## State of 0.8.1 (disc 452147ef; called 0.9.0 while it was a local test build)
- 0.8.0 plus subtitles in 40 movies (330 cues, 14,087 frames). `verify.py`: 0 problems, 124,533 changed sectors.
- Patches: full and upgrade from 0.8.0, about 121 MB each, made with the Retro Trans release builder. By hand, a small patch can be made and decoded with xdelta3 3.2.0 (`-e -D -A -9 -W 16777216`).
  `tools/patch.py` writes an uncompressed one (293 MB), good for a check only.
- Open: a Japanese speaker should listen to the lines in `docs/review/movies.md`.
- Second public version, v0.8.1.

## State of 0.8.0 (disc cb0754b8, same bytes as the 0.1.0 test build)
- Translation coverage: 22,387 of 22,387 script units, 333 program strings, all image text found. `verify.py` re-extracts the build: 0 problems, 0 Japanese
  text tokens left. Skipped on purpose: the debug menu strings (not reachable). The movie voices had no subtitles in this version.
- Patch: applied to the original disc with xdelta3 3.1.0 and 3.2.0, SHA-1 equal to the build.
- First public version, v0.8.0.

## Playtest coverage (DuckStation, details in the run's report.md)
| Seen in the running game | How |
| --- | --- |
| Boot cards, title, new game for both heroines, save, load, extras | normal play |
| Day 1 to Day 7: room, desk, board, gramophone, cabinet, map, offices, Institute, fortune-telling, Park, Forest Lake, night scenes | normal play |
| Day 28, Sunday date with Julious | day number changed in memory |
| Cafe terrace and its menu | scene table changed in memory |
| Queen ending, ceremony, movie, credits, clear data | progress changed in memory |
| 0.8.1: opening movie from start to end, start of the Queen ending movie | normal play |
| 0.8.1: one or two subtitles of each of the 40 movies | movie position changed in memory |
| 0.8.2: map text after a Park visit, both heroines (memory compared with the disc) | normal play |
| 0.8.2: rival's last map lines, door lines, the "Guardians" line | line number or text changed in memory |

Not seen in the running game, checked with tools only: the 28-day review, other endings (Guardian endings, losing), Rosalia after Day 1, most
Guardian events, cake making, gifts, the second half of the exam in normal play, a real console.

## Translation waves (one agent per line, prompt = docs/translator_guide.md workflow)
| Banks | State |
| --- | --- |
| 156 | done |
| 154,153,155,157,158,160,163,189,169,195 | translated; notes in docs/review/153-163.md |
| 213-218 | translated; notes in docs/review/213-218.md |
| 159,161,187 | translated; item names listed in docs/review/159-187.md; use "Sugar Stars" for konpeito (fix 215, 216) |
| 162 units 0-592 + 188 units 0-606 | translated; docs/review/162a-188a.md |
| 162 rest + 188 rest | translated; docs/review/162b-188b.md |
| 164,190,165,191,170,196 | translated; docs/review/164-196.md |
| 166,192 | translated; docs/review/166-192.md |
| 167 first half + 193 first half (703 / 714 units) | translated; docs/review/167a-193a.md |
| 167 rest + 193 rest | translated; docs/review/167b-193b.md |
| 168 first half + 194 first half (598 / 619 units) | translated; docs/review/168a-194a.md |
| 168 rest + 194 rest | translated; docs/review/168b-194b.md |
| 171,197,172,198,173,199 | translated; docs/review/171-199.md |
| 174-182, 200-208 | translated; docs/review/174-208.md |
| 183,209,184,210,185,211,186,212 | translated; docs/review/183-212.md |
| 219-224 | translated; docs/review/219-224.md |
| 225-230 | translated; docs/review/225-230.md |
Then three passes by different reviewers: accuracy (docs/review/accuracy_*.md), editorial, proofreading (proof_*.md). Every later edit is in edits.tsv.

## Known build facts
- VWF code, widths, glyphs replace the last 190 kanji glyph slots; untranslated text with those kanji shows garbage.
- Choice lines are copied through 64-byte buffers.

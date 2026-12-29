# Debug tools

General method: `debug_tools_guide.md`. This file lists what exists for this game. Emulator: private DuckStation
(`E:\Emu\DuckStationAI\duck.py`, muted, hidden desktop, one instance). Python 3.8 (`python`) runs the build tools, `py -3.11` runs
anything that talks to DuckStation's debugger. The running emulator locks the output .bin: stop it before building.

| Guide step | Tool | Use |
| --- | --- | --- |
| 1 emulator control, debugger link | `duck.py start --debug CUE`, `duck.py debug regs / read / watch / until / dumpram` | see the duckstation-ai skill |
| 2 input, screenshots | `python tools/play.py OUT.png STEP...` | presses and frames on one contact sheet; one step gives a full-size frame |
| 2 boot | `python tools/boot.py [STATE_SLOT] [--menu]` | power-on to the loaded save, or to the main menu |
| 3 video memory | `duck.py vram [SLOT]`, `python tools/vrammap.py DUMP.bin` | which disc file an image in VRAM comes from |
| 4 tracing | `duck.py debug watch ADDR`, `python tools/mips.py dis / func / xref / words ADDR` | find the code behind a value |
| 7 scene preview | `py -3.11 tools/preview.py OUT.png 168:04c33 193:126d9+3` | any script lines in the running game |
| text records | `python tools/review.py dump / grep / fix / stats` | find a displayed line, see its source, correct it |
| EXE text | `python tools/exescan.py`, `python tools/exestr.py` | list strings, dry run with free space |
| images | `python tools/images.py DIR` | new art as PNG without building |
| lettering | `python tools/lettering.py [FONT.ttf]` | smooth lettering of the cafe menu, credits and brand card -> work/ui/lettering-*.png |
| UI map | `python tools/uimap.py work/playtests/RUN` | element coordinates and labelled screenshots in work/ui |
| movies | `python tools/movies.py list / extract` | clip table in work/ui/movies.json; raw clips and sound to work/source/movies |
| movie subtitles | `python tools/captions.py check / render [CLIP...] / sheet CLIP...` | check, draw and encode work/translation/en/movies.en.json; contact sheet of every subtitle |
| playtest archive | `python tools/shots.py STAGE ROUTE N=SCREEN...` | frames of the last play.py run into the gallery |
| build checks | `python tools/build.py --strict`, `python tools/verify.py` | lint, then re-extraction and disc checks |

## Scene preview
Bring up any dialogue box that waits for a button, then run `tools/preview.py`. The script interpreter 0x80073FB4 keeps its read pointer in
its stack frame at sp+0x18; callers' return addresses identify the frame. The tool replaces the script bytes at that pointer and presses
Circle through the pages. It shows the wording, line breaks, tags and letter-pair codes of the current translation files, even
before a build (except for new EXE strings, art and changed pairs). The portrait stays the one on screen. Reload a save state afterwards.

## Addresses
| Address | What |
| --- | --- |
| 0x80073FB4 | script interpreter loop (page) ; gp+0x840 / 0x844 = script start / end |
| 0x80028204 / 0x8002870C | dialogue text / free text |
| 0x800C6B34 | text buffer after printf, 0x152 bytes |
| 0x800FF208 + id*102 | character records: names |
| 0x800FA7E0 area | sprite objects, 0x2C bytes each; x, y centred on (160, 120) |
| 0x800582FC / 0x800583C0 | weekday / day number on the date plate |
| 0x800EBE08 | x of the day digits |
| 0x80066F60 | name box of the reading card |
| 0x800FFA90 | day of the exam (u16) |
| 0x800FFBD6 / 0x800FFBD7 | progress of the player / the rival, 0-71 |
| 0x80011DDC | scheduler table entries for the Park date (states 27, 28) |

## Save states used in testing
DuckStation slots belong to one build: they hold the program code of that build. Use them only for scripts and previews, and test program or
font changes from a fresh boot with `tools/boot.py`.

## Shortcuts (memory edits, for testing only)
- Ending: write 47 to 0x800FFBD6, ask any Guardian who is in for power, go to bed. The check 0x8007BA20 runs on nights when power is sent.
  Then ceremony -> movie -> "Fin" (wait 10 s, Circle) -> credits -> "Will you keep the memories?".
- Cafe terrace: write 906306809063068090630680 to 0x80011DDC, then go to the Park on a date.
- Any movie: open Extras > Opening, put the cursor on "The Guardians" and write to 0x800C5B7C (the length of clip 0 in sectors, 4834) the value
  4834 + start of the wanted clip - start of clip 37 (`work/ui/movies.json`), 32 bits. The game adds up the lengths to find a movie, so that entry
  now plays the wanted clip. A wrong value hangs the game on a black screen.
- Changing the day to 28 does not start the review scene.
- In the room and the Park the character walks: hold a direction (80 ms is about 12 pixels) and bump into furniture or people. Cross opens the menu.
- `!` steps of play.py run many times faster than real time and can skip a whole movie or the credits.

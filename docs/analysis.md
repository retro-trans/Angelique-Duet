# Angelique Duet (SLPS-01337) analysis

Source: `Angelique Duet (Japan).bin`, 677,571,216 bytes, MODE2/2352, one track,
SHA-1 `efbc3822d8f37443e6aca3832ccb68c49bbd99fc`, MD5 `f34b92cefb8d44dcbe7ad64e47d150ae`.

## Disc

| File | LBA | Contents |
| --- | --- | --- |
| SLPS_013.37 | 24 | PS-X EXE, load 0x80010000, size 0xFA800, entry 0x800A9790. File offset = address - 0x8000F800 |
| X0.DAT | 526 | game files 0-297 (Form 1) |
| X1.DAT | 14328 | XA audio, file 298 |
| X2.DAT | 41816 | STR movies, files 299-338 |
| ZZZ.BIN | 274433 | file 339 starts near here; 13,500 dummy zero sectors usable for relocation |

File table: 340 u32 **sector counts** at 0x800C56D0. 0x80017B68(id) sums the counts before `id`
to get the sector relative to X0.DAT; 0x80017BC0 -> CdlLOC. 0x80017EF0(id, dest) starts a read.

## Script banks: files 153-230

Codec `tools/script.py`; all 78 banks round-trip byte-identically (run it to check).
u32 header size H, H/4-1 u32 entry offsets relative to H, then a byte stream:
SJIS text up to NUL, `@R` newline (no NUL), `$` + u16 opcode + operands.
Jump operands are u32 offsets relative to H. Files 161+ come in pairs (one per heroine).

| Opcode | Operands | Meaning |
| --- | --- | --- |
| 3 / 4-7 | - | choice list: next 3 / 4 lines (question + options); each line is a 64-byte buffer |
| 9 | 1 jump | goto |
| 10-14 | 2,3,4,8,12 jumps | branch on result; 16-20 same but call; 15 call; 21 return |
| 22, 23 | - | wait for button, then clear the page |
| 29-54 | string | print name of character op-29 (`_LAND`, `_POW`, `_POP_ROUND`...); 47 (18) and up are resolved at run time |
| 56-92 | string | character op-56 speaks / animates (F0-F6 face, DIR_*, ACT_*) |
| 93-129 | 3 x u32 | move character op-93 (x, y, flag) |
| 143 | u32 ms | delay |
| 145 | - | clear page |
| 155, 156, 157 | u32, u32, - | print run-time string / table string / number |
| 172 | 3 x u32 ; 146: 2 x u32 (set text cursor) ; the rest see `argspec` |

Speakers: 56 player, 57 rival, 58 Julious, 59 Clavis, 60 Randy, 61 Lumiale, 62 Oscar, 63 Marcel,
64 Zephel, 65 Olivie, 66 Luva, 69 Dia, 72 Queen. 67, 68, 70, 71, 74, 80, 81 still to be named.

Interpreter: loop 0x80073FB4, opcode switch 0x80072428 (174 cases, table 0x800123FC).
Script buffers (0x80074470): files 161 and 187 (map and room) load at 0x8016F000, all others at 0x80177800, up to 0x80195800.
161/187 stay in memory while another file loads behind them, so their real limit is 0x8800 = 34,816 bytes, not the 0x26800 that
0x800744C0 returns. The limit for the others is 0x1E000. 0x80195800 and up is used by other code (0x800365B0, 0x8009DBD4).

## Text rendering

- 0x80028204(fmt, ...) dialogue box. Text is expanded by printf into a 0x152-byte buffer at 0x800C6B34.
  Origin (22, 5), 13px cells snapped to the grid, 14px lines, wrap at gp+0xDC (273 px), 4 lines.
- 0x8002870C(x, y, colour, fmt, ...) free text (menus); advance gp+0xE0 (12 or 13), 14px lines.
- Both accept only SJIS pairs, digits, space and 0x0A. Any other single byte aborts the string.
- 0x8001C6F8(x, y, sjis, colour) -> 0x8001C1F0 draws one 12x12 glyph into the 4bpp text page at
  VRAM (320, 0) by read-modify-write, so any x pixel works.
- Glyphs: 1,756 sorted SJIS codes (u16) at 0x800CE800, 18-byte 1bpp 12x12 bitmaps at 0x800C6C88.

## Workload

`tools/units.py` exports text-box units to `work/source/text/` (local only):
22,387 units, 16,723 unique, about 477,000 unique characters. Every text token is covered by a unit.
EXE strings and image text are inventoried separately.

## Name entry (player name and continent name)

- Callers 0x80032298 (name, label 0x800111E4 at x=0x50,y=0x1A) and 0x800323F4 (continent, label 0x800111F0). Text at x=0xA4.
- Editor 0x80031B14(id, buffer, max). Max is `addiu $a2,$zero,7` at 0x8003231C and 0x80032494.
- Grid 15 columns x 6 rows, 2 bytes per key. Tables: katakana 0x8001112C (pointer 0x800EBC40, gp+0x158), hiragana 0x80011074
  (pointer 0x800EBC3C, gp+0x154). Tabs: Kata, Hira, Done, ? (default name).
- One-byte names: change `srl $s4,$v0,1` (0x80031B6C), `sll $t0,$t0,1` (0x80031E9C) and `sll $v0,$v0,1` (0x80031F04) to
  shift 0, store keys as (ASCII, NUL), raise the limit to 10. Default-name slots are 15 bytes (0x800C5C20 ... stride 15).
- Validation 0x8003202C(id, buffer, size) still to be read. Name records in RAM: 0x800FF208 + id*102.
- The key grid and tabs are an image (screen resource 0x13 loaded by 0x8001C880): needs redrawing.
- Save state slot 2 = hall before the audience; the entry screen follows the audience scene.

## Image containers and the image-text inventory

X0 files 42-152 use the container parsed by `tools/gfx.py` (header, CLUTs, image records, pixels; see its docstring).
`tools/vrammap.py DUMP.bin` maps a VRAM dump to disc files. Every image of files 0-152 and 272-297 and the pictures inside the
executable were rendered and looked at, twice: the first pass missed files 74, 280 and 281, which were found while playing.
Coordinates of each redrawn element: `work/ui/elements.json`. Japanese text was only in:

| File | Image | Text |
| --- | --- | --- |
| 0 (4bpp, first 832x256 bytes) | page strip | place names, weekday letters, day label, cake ingredients |
| 62, 63, 64 | 0, 1-16, last sprites of 64 | data cards: intimacy, compatibility, good/bad terms, population, remaining, state, sign badges |
| 65 | 0 | continent status: title, counts, wishes, nine element names |
| 67 | 0-5 | name entry: key grids and tabs |
| 68 | 0, 2-25, 30-33, 38-41 | sign and blood type choice |
| 81, 82 | logo; 82 also the three menu buttons | title |
| 74 | 12-69 | cafe menu: 29 drinks of 144x12, dim and lit copies |
| 83 | 2-4 | extras buttons |
| 280 (raw 8bpp) | first 144x24 | brand card at power-on |
| 281 (raw) | 15 strips of 224x32, 4bpp at 0x21E0 | credits. Before them: 16 picture palettes, then 15 credit palettes at 0x2000. After them: thumbnails |

No text: 1-23 portraits, 24-41 and 276-277 effects (VRAM pages 512, 576, 640 or 768 bytes wide), 272-275 and 278-279 maps and sprites, 282-297 credits
pictures (224x168, 8bpp). 153-230 are scripts, 231-271 sound banks.

## Scenes that are easy to miss

- Day scheduler 0x800664C8 calls 0x8006624C(state), jump table 0x80011D9C for states 11-39. State 27 and 28 = Park, 29 = cafe terrace
  (0x80088BA4, script bank 172 or 198), chosen by the Guardian on a Park date. The cafe menu is file 74.
- Credits 0x800A7ED0, called by 0x80095AA0 after the ending movie. "Fin" ignores buttons for 600 frames, then waits for a button or the end of
  the music (0x800A7808). The credits also play from the opening loop code at 0x8009C748.

## Name-entry demonstration ("?" tab)

0x80030B1C(kind) moves the cursor over the kana grid key by key (0x800309EC(x, y) one step, 0x80030A6C(buf, char, x, y) press) and
types the default name. It is unrolled code up to 0x8003170C, so the patch replaces it with a small table loop; the rest of
that range (about 2.8 KB) is free for strings.

## Movies (X2.DAT)

41 STR streams, 320x240, listed by scanning sector headers. Every frame of all 41 was decoded and looked at: no Japanese writing in any
of them (letters shown on screen are an invented script; the logo movie says "KOEI PRESENTS"). The confession and ending movies carry
spoken dialogue in the XA audio with no subtitle data; so do the opening and the introduction of the Guardians. Only the logo movie has
no speech. The English subtitles are therefore drawn into the picture.

| Clips | What |
| --- | --- |
| 0-8, 18-26 | Angelique with Julious, Clavis, Randy, Lumiale, Oscar, Marcel, Zephel, Olivie, Luva (in this order), one scene each |
| 9-17, 27-35 | the same for Rosalia |
| 36 | opening: the Queen, Rosalia, Angelique with two school friends |
| 37 | the nine Guardians, then the Queen |
| 38 / 39 | ending with Angelique / Rosalia as Queen |
| 40 | KOEI logo |

Format: STR v2, 15 frames per second, 10 sectors per frame, XA stereo 37,800 Hz in between. `tools/captions.py` re-encodes only the frames with a
subtitle, each in the video sectors it already had (jPSXdec `-replaceframes`). Sector count, sector headers, frame numbers, frame rate and all sound
sectors stay the same, so the drive reads the movies at the same speed as before. The code that plays them is not changed.

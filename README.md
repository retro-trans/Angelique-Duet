# Angelique Duet — translation project

An English translation of **Angelique Duet** (PlayStation, Koei, 1998), and the tools it is built with.
It supports the original Japanese release, **SLPS-01337**.

## Contribute

The whole script is translated, but no human has proofread it yet, and only part of the game has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.2](https://github.com/retro-trans/Angelique-Duet/releases/tag/v0.8.2)**, which fixes garbled dialogue on the map. It covers:

- All story, event and system dialogue: 22,387 text boxes, choices and narration pages.
- 333 strings in the program: menus, prompts, memory card titles, songs, items and places.
- Text in pictures: title, menus, name entry, map labels, data cards, café menu and credits.
- English subtitles in all 40 movies with speech, 330 in total. The voices stay in Japanese.
- A proportional English font, and names of up to 10 letters.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese `.bin` or an older English one, choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Original (SLPS-01337) | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Angelique-Duet-English-v0.8.2.xdelta` |
| PlayStation | Upgrade from our v0.8.1 | English v0.8.1 disc as one raw `.bin` | `Angelique-Duet-English-v0.8.1-to-v0.8.2.xdelta` |

The Koei the Best reissue (SLPM-86493) and the Premium Box (SLPS-01336) have not been checked. The patch refuses a disc that does not match.

Your Japanese `.bin` must match these values. For the upgrade, the v0.8.1 `.bin` must have the SHA-1 `452147ef8746a213a72bd32d29dcf539169a19c5`.

| | |
| --- | --- |
| Size | 677,571,216 bytes |
| SHA-1 | `efbc3822d8f37443e6aca3832ccb68c49bbd99fc` |
| MD5 | `f34b92cefb8d44dcbe7ad64e47d150ae` |
| SHA-256 | `8404d8022b7e73f1925a1633ef2ec5a51cca6840ba67e7bb3ffd6a9251a5202b` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Angelique Duet (Japan).bin" Angelique-Duet-English-v0.8.2.xdelta "Angelique Duet (English v0.8.2).bin"

The result must have the SHA-1 `15ca350d44ffc849632ba31dc6c5865527c533e6`. Put the `.cue` from the release next to
it and open the `.cue`.

**Start the patched game from a cold boot.** Emulator save states from the Japanese disc keep the old program in memory. Saves made on a memory
card with the Japanese version have not been tested.

## Check the translation

With your own disc extracted (the first two commands [below](#translate-it)), this prints the Japanese beside our English, with the speaker:

```sh
python tools/review.py dump 156          # one script file, 153 to 230
python tools/review.py grep "Sacrea"     # search the English
```

The English is stored by position on the disc. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translator_guide.md](docs/translator_guide.md)**.

Put `Angelique Duet (Japan).bin` and its `.cue` in this folder, then:

```sh
python tools/psxdisc.py "Angelique Duet (Japan).bin" work/source/files   # extract the disc
python tools/units.py                                                    # export the text
#   write changed lines to fixes.txt, as ID|new English|reason
python tools/review.py fix fixes.txt                                     # check and store them
python tools/captions.py render                                          # draw the movie subtitles (about 15 minutes, once)
python tools/build.py --version 0.8.2 --strict                           # build the disc in work/output
python tools/verify.py                                                   # read the disc back and check it
python tools/patch.py                                                    # make the xdelta patch
```

The movie subtitles are in `work/translation/en/movies.en.json`. `captions.py` needs `ffmpeg`, Java, the Windows font Tahoma Bold and
[jPSXdec 2.1](https://github.com/m35/jpsxdec) unpacked in `work/source/tools/jpsxdec`. To rebuild the exact disc above, check out the tag `v0.8.2`.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translator_guide.md](docs/translator_guide.md) | **start here**: how to edit lines, format rules, character voices |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, and shortcuts for testing scenes |
| [docs/analysis.md](docs/analysis.md) | how the disc, scripts, font and pictures work |
| [docs/status.md](docs/status.md) | what is done and what has been tested |
| [docs/review/](docs/review) | translation notes and a log of every edit |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Python 3.8 or newer:

```sh
pip install numpy pillow capstone keystone-engine
```

The tools read the disc image and never change it. The patched copy goes to `work/output`. The playtest tools (`play.py`, `boot.py`,
`preview.py`, `shots.py`, `run.ps1`) also need a local DuckStation controller, and its path is written at the top of each one.
You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Koei Tecmo. This repository has no disc image and no Japanese script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Fonts, all under the SIL Open Font License 1.1: Fusion Pixel Font by TakWolf ([12px](docs/fusion-pixel-font-license.md),
[8px](docs/fusion-pixel-8px-font-license.md)) and [Noto Sans JP](docs/noto-sans-jp-font-license.md).

The movie subtitles are encoded with [jPSXdec](https://github.com/m35/jpsxdec) by Michael Sabin.

Names and terms follow our [Angelique Special 2](https://github.com/retro-trans/Angelique-Special-2) translation where the two games share them.

## Status

| | |
| --- | --- |
| Translation | 22,387 of 22,387 script entries, 333 program strings, all text found in pictures |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading |
| Playtesting | partial, in DuckStation only |

**Played in English:** the first week as Angelique, saving and loading, the extras, a Sunday date and the café, and the Queen ending with its
credits. The date with the café and the ending were reached by changing game memory.

**Not played yet:** the later weeks, the 28-day review, the Guardian endings, losing to the rival, Rosalia's story after Day 1, gifts and cake
making, and anything on a real console.

**Known problem:** a name made of ten very wide letters (WWWWWWWWWW) can run over the edge of a full text box.

**Movie subtitles:** 330 lines in 40 movies, with one or two lines of each movie seen in DuckStation. The Japanese was
taken down by speech recognition, so we need someone who can hear it: [docs/review/movies.md](docs/review/movies.md) lists the doubtful lines.

[CHANGELOG.md](CHANGELOG.md) lists every version.

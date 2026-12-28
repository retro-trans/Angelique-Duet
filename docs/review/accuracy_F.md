# Accuracy and editorial review, share F: banks 168 and 194

168 = Angelique as player, 194 = Rosalia as player (Forest Lake). Both stages were done by one reviewer in one reading of each
line beside its source, in scene order; there was no separate English-only pass. Nothing was viewed in game.

| Bank | Lines examined / in share | Had no English, now filled | Reworded |
|---|---|---|---|
| 168 | 1056 / 1056 | 26 | 12 |
| 194 | 867 / 867 | 18 | 10 |

194:04c52 is counted in both columns. "Lines" are those `review.py dump` lists for the bank; text first used in an earlier bank belongs
to another share. All changes are in `edits.tsv`; no unit of banks 168 and 194 is empty now.

## Missing lines
44 units had no English at all: `fill_repeats.py` copies only when the speaker matches, and the same text elsewhere has another
speaker or none. They are mainly the Guardians calling off a Sunday date (168:04965 to 050c2, 194:0487d to 04ef2). Filled with
the wording of the matching line after checking it against the source and the speaker's voice.
Five units in other banks were still empty at my last check: two in 209, two in 210, one in 212. Other reviewers were working
at the time, so check again before building.

## Reworded lines
| Kind | IDs |
|---|---|
| Wrong or misleading sense | 168:05993, 12db9, 1307a, 13aca; 194:03028, 189d3 |
| Detail missing | 168:0796f; 194:14bdf |
| Unclear or unidiomatic | 168:0185a, 08d2a, 104a4, 1066c, 14988, 16502, 1667e; 194:04c52, 077fa, 0db69, 13849 |
| Voice or tone | 194:10165, 1564a |
| Punctuation | 194:1204d (and 1564a) |

## Needs a script-wide decision (not changed)
- "go home for today" is stiff English and is used in about 30 lines here and also in 163, 165, 166, 173, 188, 189, 191, 192 and 199;
  bank 167 has "call it a day". One wording should be chosen for all.
- 193:0ec80 still has the old wording of 194:04c52 ("If there's another chance, then."); it has no speaker, so the tool did not
  treat it as a copy.
- Plain "Guardian" is used throughout, as in nearly all banks, although the settled term is "Sacred Guardian".

## Doubts left open
| ID | Doubt |
|---|---|
| 168:0063f to 00b36, 04185 to 04714; 194:005c0 to 00a7f, 0402d to 045bc | the source does not say whether the Guardian leaves alone or with the girl; "I" / "let us" kept as translated |
| 168:027f9 | "this {155:0}" reads wrongly if an item name is plural |
| 168:053de | "a man's prerogative" for the idiom about a man with several women |
| 168:12db9 | the source breaks off after "you"; the English breaks off at "The way I like you is..." |
| 168:1667e | who said it and who was told is not stated; kept open |
| 168:17080 | the source writes the name Angelique out, so a renamed player will still see it |
| 168:17c4b (also in 194) | ending caption with cursor tags and one line break dropped; must be seen in game |
| 168:17be7 (also in 194) | nonsense song line, probably unused |
| 168:0d1f5, 0e01f, 10e93; 194:1177a, 11f70 | {163} and {164} have no known meaning; kept in place |
| 194:06f7a | what seemed like a dream is not stated; kept vague |
| 194:17515 | "no," added between "become Queen..." and "please be happy", following the clearer parallel in 168:1679e |
| 168:122d2, 123d5; 194:12ffe to 13180 | Chupi's gender is unverified; name repeated |

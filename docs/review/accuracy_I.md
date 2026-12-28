# Accuracy and editorial review, share I: banks 213-221

| Bank | Lines examined / in share | Lines changed |
|---|---|---|
| 213 | 245/245 | 3 |
| 214 | 105/105 | 3 |
| 215 | 179/179 | 5 |
| 216 | 80/80 | 3 |
| 217 | 192/192 | 1 |
| 218 | 90/90 | 2 |
| 219 | 201/201 | 6 |
| 220 | 85/85 | 2 |
| 221 | 213/213 | 3 |
| Total | 1390/1390 | 28 |

Every line was compared with the Japanese, then all nine banks were reread in English only. The 19 lines that these banks
repeat from earlier banks were also read in context. Reasons for each change are in `edits.tsv`; fixes are in
`work/build/rev_213_1.txt` to `rev_221_1.txt` and the `_2` files. Fit was checked by the tool only, nothing was viewed in game.

## Errors found
- **No translation**: 219:00a76 (7 copies), 219:023e1, 221:00d0f. 221:0223f and 221:03cf1 were also empty in the first dump; the
  same wording had already been filled in by someone else when the fix ran. No bank has an empty line now.
- **Meaning**: 215:018ba (added "none", pause misplaced), 215:023e5 (contrast lost), 221:030f4 ("too" on the wrong person),
  221:03d0d (dislike softened), 215:0311b (object dropped), 214:01999 (loose phrase), 213:02135 (phrase attached to the wrong
  person), 219:00a09 (resignation read as doubt).
- **Echo of a chosen option**: 219:0496a, 220:04d72 now repeat the option text; 219:014b5 now addresses Lumiale like the other
  Guardians' lists.
- **English**: 213:01a7d, 213:0376b, 214:0395f, 214:03636, 215:00cd8, 215:03621, 216:00df4, 216:0145e, 216:03307, 217:0438c,
  218:018d0, 218:019a1, 219:04f0d, 220:01656.

## Changes that reached banks outside this share
- 219:0496a changed 163:05714 to "Let's go out!", but the options in 163:066cc to 06983 say "Let's go outside!".
- 220:04d72 changed 189:05d2e to "Shall we go to the Park?", but the options in 189:057b9 to 05a7b say "Shall we make it the Park?".
  The tool cannot split identical copies. Changing those option lists would make everything agree.
- 219:00a09 ("I see...") also changed 193:03c23 and 193:0447e; it fits there (the date is ending).
- 219:014b5 also changed 186:01a9f. 212:01cbc still has the old form ("What Lord Randy thinks").

## Open doubts
| ID | Doubt |
|---|---|
| 189 options / 214:0414a and others | "Forest Lake" against "the Forest Lake": needs one decision for all banks |
| 221:00d0f / 222:00d1a | same question by Oscar: "what can I do for you?" here (as Randy), "what do you want with me?" in 222 |
| 186:00f66, 00f9b / 217:00ed9, 00fa2 | same Randy lines, two wordings; both correct |
| 213:00934 / 219:00a09 | "Oh, I see..." and "I see..." for the same line; both correct |
| 214:03e25, 220:04900 | option of 37 characters, over the guide's 35; the tool accepts it, check in game |
| 215:009c3, 00a30 | the owner is unnamed; "him/his" assumes a Guardian. Other banks use "them" |
| 215:01505 | the rival's name is written out in the source, so a renamed rival would still appear as "Rosalia" |
| 215:02b97 | vague remark about the rival; "about what one would expect of her" is an interpretation |
| 216:0194f + 019a9 | subject omitted in the source; read as one sentence across two boxes |
| 214:01bc9 | who attaches importance to small talk is not stated; impersonal "one" kept |
| 219:041bd, 220:0439b | the gift is unnamed; "aroma" fits sweets or tea |
| 213:034ba and equivalents | "this {155:0}" reads wrongly if a gift name is plural |
| 219:03c1f | the closeness is "probably" mutual in the source; "I believe" kept |
| 221:00717, 221:052d0 | tags {162}, {163}, {164}, {144:n}: effect unknown, kept at the matching point |

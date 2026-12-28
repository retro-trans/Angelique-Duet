# Accuracy and editorial review: share A (banks 153-161, 163, 164)

Every unique line was read against the Japanese in scene order, with the editorial check made in the same reading rather than
in a separate full reread. Changed lines were rechecked against the Japanese. Two scripts then compared repeated lines (same
Japanese with different English, and the reverse). Nothing was viewed in game; fit was checked by `review.py` only.

| Bank | Unique lines examined / in share | Units in bank with repeats | Lines changed |
|---|---|---|---|
| 153 | 36/36 | 36 | 0 |
| 154 | 224/224 | 227 | 1 |
| 155 | 93/93 | 139 | 0 |
| 156 | 12/12 | 12 | 0 |
| 157 | 117/117 | 119 | 0 |
| 158 | 90/90 | 94 | 6 |
| 159 | 341/341 | 355 | 2 |
| 160 | 18/18 | 18 | 1 |
| 161 | 393/393 | 410 | 2 |
| 163 | 314/314 | 365 | 33 |
| 164 | 295/295 | 344 | 2 |
| **Total** | **1,933/1,933** | **2,119** | **47** |

The share was announced as about 2,220 unique lines; `review.py dump` gives 1,933. No unit in these banks is untranslated.
The `-ing` changes for Zephel in `edits.tsv` are not part of this review.

## Errors found
- Wrong line: 159:02394 (Dia's "I see... That's a pity.") carried the English of 159:02424.
- Meaning: 154:03126 (Zephel repeats his demand, he does not explain it), 160:000cc (a special favor, not "just once"),
  161:07770 ("only joking", not "just like that"), 158:006f5 (the Guardian just named, not an unnamed other person).
- Added content: 163:00cac ("You oughta be grateful"), 158:016eb ("your guest").
- Unclear or awkward English: 159:02424, 158:0006a, 164:00116, 164:04412.
- Terms: 161:01dd7 ("1 point of my power"); "Forest Lake" to "the Forest Lake" in 35 lines (3 in 158, 32 in 163), because the
  other banks use the article almost everywhere. In 163:05241 "Really?" became "Oh?" to keep the question on one line.

## For the reviewers of other banks
- 189 still has "Forest Lake" without the article in 31 lines; so do 162:0f334, 167:14be3, 188:0efc5 and 193:1403e. The parallel lines of 163 now have it.
- 187:01e6b still says "1 of my power"; 161:01dd7 is now "1 point of my power".
- 190:00122 has the tense problem corrected in 164:00116 ("You certainly come by a lot today").

## Doubt settled
- 161:0718c: tag {48} is a Guardian's name; 168:0363e, 194:034fb and 194:03537 use it the same way.

## Doubts left open
- 158:006f5: "He" relies on this line following 158:006b0, and on that run-time name always being a Guardian. Check in game.
- 158:01088, 010e9, 01137, 0122f: written as endings of 158:01066. 0122f may also be shown alone.
- 159:005b9/0061a and the similar pairs: one sentence over two boxes; wrong if the boxes are not shown in succession.
- 159:02d6e: described without seeing the picture.
- 159:03a05-06cfa: which heroine each confession set addresses is inferred from content only.
- 159:0439f, 043c9: the object "you" is supplied; the source has none in 0439f.
- 160:002d3, 00324, 0037b: depend on run-time phrases not checked here; width and grammar need a look in game.
- 161:05368, 053a6: the order title / number / title of the run-time words is assumed.
- 161:07016: word 0 = element, word 1 = name is assumed.
- 157:00c99, 01aa5: Luva does not say who would be pleased; "someone" kept.
- 164:00b0e, 00c8b: "{155:0}'s heart" reads wrongly if the word is already a pair of names.
- 163:05714: "Let's go outside!" here, "Let's go out!" for the same line in banks 213-229. Kept, because here it is set against
  "Let's talk here!"; the later banks may differ on purpose.

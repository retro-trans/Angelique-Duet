# Accuracy and editorial review, share E (banks 167, 169, 170, 195, 196)

Two passes on every line: Japanese against English in scene order, then the English alone in scene order.
Changed lines were compared with the Japanese again. Format and fit were checked by `review.py fix`; nothing was viewed in game.

| Bank | Lines examined / in share | Changed |
|---|---|---|
| 167 | 1343 / 1343 | 63 |
| 169 | 25 / 25 | 0 |
| 170 | 215 / 215 | 7 |
| 195 | 16 / 16 | 0 |
| 196 | 215 / 215 | 5 |
| Total | 1814 / 1814 | 75 |

"Lines" are unique lines first used in that bank; repeats of earlier banks belong to those banks. Identical copies in other
banks (mostly 193, some 168) were updated by the tool. All old and new texts are in `edits.tsv`.

## Kinds of errors
| Kind | Lines |
|---|---|
| "go home for today" is not natural English; the first half of 167 already had "for the day" | 31 in 167; "rest for today" 2 in 170, 2 in 196 |
| "the park" for the place name, now "the Park" as in the other banks | 7 in 167 |
| "developing" for the nurture term, now "nurturing" ("develop" is kept for growth of the land) | 6 in 167 |
| Meaning: choice option read as a complaint, not as "I wouldn't go that far" | 167:0e143 |
| Meaning: "will also need to hear" had become "must also need" | 167:0506a |
| Meaning: wrong idiom or nuance | 167:0f429, 10a2e, 03e86, 14830; 170:00050, 00234; 196:03bec |
| Yes/no polarity of an answer was wrong in English | 196:0229a |
| Sentence over two boxes did not join | 167:0534f, 08f6c |
| Clumsy, ungrammatical or stilted English | the rest |

## Open doubts
- **167:0f429 / 168:04c33**: the same Japanese with another speaker field. 167 now says "Let us call off my date with {30}."
  168:04c33 still has "wipe the slate clean of my date"; so do 193:0e6fc and 194:0487d ("of that date"). The idiom means
  forgiving a past wrong, not cancelling. The owners of 168, 193 and 194 should change them.
- **"home for today"** is still in 58 units outside this share: 163, 165, 166, 168, 173, 188, 189, 191, 192, 194, 199.
  168 and 194 hold most of them and are the companion scenes of 167 and 193, so they should be changed in the same way.
- **Laughs**: "Hee hee" and "Hehe" are both used for the same laughs, in this share and in the whole script. Left as they are;
  one rule for the whole script would be better.
- 167:0e11b: the player says only that the Guardian is the Guardian. "is no better" is an interpretation; kept.
- 167:08c81: who need not get along with the other Guardians is not stated; kept impersonal.
- 167:0171d: "he" is the other Guardian who claimed a date; inferred from the scene.
- 167:1097e: the number of Guardians is not stated; "they" kept.
- 167:00abf: tags stand between "Still..." and the rest of the sentence; the join should be seen in game.
- 167:04fca + 05037 and the other questions cut over two boxes: they read correctly only if the second box follows directly.
- 167:134ae: the pause before "the golden hair" is Clavis's and is kept.
- 170:026e4, 02752, 196:025d0, 02624: "the {155:0}" for a present handed over now sounds slightly stiff, but follows the
  settled rule for `{155:0}` entries.
- 196:02797: Angelique calls for "Nanny", a line shared with Rosalia's bank; probably an oversight in the original. Kept.
- 196:03f91: the trader's gender is not given; "they" kept.
- 193:072c7, 193:073ba (outside this share) still say "developing" for the nurture term; 167 now says "nurturing".

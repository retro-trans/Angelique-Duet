# Accuracy and editorial review: share G (banks 193, 171, 172, 173, 197, 198, 199)

Two passes over every line: first against the Japanese in scene order, then an English-only reread in scene order.
Lines are the unique lines first used in each bank (`review.py dump`); repeats first used elsewhere belong to other shares.

| Bank | Player | Examined / in share | Changed |
|---|---|---|---|
| 193 | Rosalia | 618/618 | 7 |
| 171 | Angelique | 219/219 | 1 |
| 172 | Angelique | 208/208 | 3 |
| 173 | Angelique | 202/202 | 2 |
| 197 | Rosalia | 214/214 | 1 |
| 198 | Rosalia | 206/206 | 4 |
| 199 | Rosalia | 146/146 | 4 |
| Total | | 1813/1813 | 22 |

Every edit is in `edits.tsv` with its reason.

## Errors found
- Untranslated (4): 172:04e57, 173:01403, 199:0083d, 199:01448 were empty.
- Meaning (8): 193:03a4b (he decides for himself, not "let's"), 193:03bcb and 198:00f90 (added words), 172:03cdb (shared taste,
  not friendliness), 173:028cd ("whatever the time" read as the hour), 198:03bb4 (praise lost), 198:03c0b (liking unclear),
  199:04fc6 ("worthy of you" was not in the source).
- English and term (10): 193:055b1, 07824, 12818 (Queen's Aide), 17ac5, 188e3; 171:038a0; 172:03ac8; 197:01a76;
  198:013a9 (did not answer the question); 199:00e11.

## Doubts left open
| ID | Doubt |
|---|---|
| 167:03d9e (not in this share) | same wording as 193:03a4b before the fix ("Let's go home today and try again"); needs the same change |
| 171:04dc3, 159:02e23 and many more | delighted squeal with a heart is "Eek" in all banks; it can read as fright. A script-wide choice, left alone |
| 173:03c01, 173:03c43 | labelled as the player, but the content is Olivie's; kept in his voice. The name shown may be wrong in the original |
| 173:01250, 028cd-0298f, 042dd; 199:0299b-02a34, 04413, 04459 | no speaker label; read as Julious continuing. The content supports it |
| 172:0240c-02589, 02932-029f6, 03a61-03b1d, 03b68-03bf3; 198 equivalents | drink not named in the text; not checked against the menu |
| 173:00bd0, 199:00bff and similar | the player clinging to the Guardian is never stated in text, only implied by the replies |
| 199:03b7f | the scribbled note has no explanation in these banks |
| 193:015a2 | "he" = the Guardian who claimed the date; agreed with the translator, but not proved by the scene |
| 193:0d52d | "is no better" is an interpretation; the source only repeats the name |
| 193:0fd2a | "They" kept: how many Guardians is not stated |
| 193:0864b | "him" kept: it can only be a Guardian |
| 193:02e76, 03023, 03372, 07b11, 086eb-08ad5, 09af6 | the choice box starts in lower case and must directly follow the box before it |
| 193:18fa7, 172:012ca, 173:024e1, 198:030a4, 03480 | tags {164}/{163} print nothing as far as known; not checked in game |
| 193:12bd6, 1380c | "a facility that gives support" is a little stiff; left, because bank 167 has near twins in another share |

Fit was checked by `review.py fix` for changed lines only. Nothing was viewed in game.

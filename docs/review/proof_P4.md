# Proofreading, share P4: banks 200-230

Every line listed by `review.py dump BANK --en` was read in order. Lines first used in an earlier bank are not listed there and
belong to the other shares. A pattern check (doubled words, spacing, quotes, articles, missing end marks, option length) was also run.

| Bank | Lines in share | Read | Changed |
|---|---|---|---|
| 200 | 9 | 9 | 0 |
| 201 | 55 | 55 | 0 |
| 202 | 49 | 49 | 1 |
| 203 | 44 | 44 | 0 |
| 204 | 189 | 189 | 0 |
| 205 | 95 | 95 | 0 |
| 206 | 40 | 40 | 0 |
| 207 | 37 | 37 | 1 |
| 208 | 105 | 105 | 0 |
| 209 | 161 | 161 | 0 |
| 210 | 20 | 20 | 0 |
| 211 | 4 | 4 | 0 |
| 212 | 113 | 113 | 0 |
| 213 | 244 | 244 | 0 |
| 214 | 104 | 104 | 1 |
| 215 | 179 | 179 | 0 |
| 216 | 80 | 80 | 1 |
| 217 | 190 | 190 | 3 |
| 218 | 90 | 90 | 1 |
| 219 | 201 | 201 | 1 |
| 220 | 85 | 85 | 1 |
| 221 | 213 | 213 | 1 |
| 222 | 89 | 89 | 1 |
| 223 | 212 | 212 | 5 |
| 224 | 82 | 82 | 4 |
| 225 | 204 | 204 | 0 |
| 226 | 84 | 84 | 1 |
| 227 | 207 | 207 | 0 |
| 228 | 84 | 84 | 1 |
| 229 | 211 | 211 | 0 |
| 230 | 89 | 89 | 1 |
| Total | 3569 | 3569 | 24 |

Nothing was rejected by `review.py fix`. "Changed" counts IDs given to the tool; identical copies were updated with them.
Fix files: `work/build/proof_<bank>_1.txt`.

## What was changed
- **Options over 35 characters (11).** "Where shall I invite him, I wonder..." is now "Where shall I invite him...?" (214:03e25, 216:0360c,
  218:03e63, 220:04900, 222:049bc, 224:044d8, 226:04336, 228:044e1, 230:04b18); 202:0072c and 207:00cf9 shortened by a word or two.
  No option in these banks is over 35 now. This closes the doubt about this option in `accuracy_J.md`.
- **Laughs (12).** "Hehe" to the settled "Hee hee" for Marcel (223, 224), and "Hehehe" to "Hee hee hee" (223:00612). "Ha ha" / "Ha ha ha"
  to "Haha" / "Hahaha" for Randy (217) and Oscar (221), the spelling most of the script uses.
- **Capital inside a sentence (1).** 219:03fb8.

## Open doubts
| ID | Doubt |
|---|---|
| 200-208 against 209-230 | "too" at the end of a sentence has a comma in the first group (", too") and mostly none in the second. Both are correct; left alone |
| 225:03ced, 226:03e05 | "Uh... thanks" and "Uh... Thanks" for the same moment in the two versions; harmless, left alone |
| other shares | "Hehe" and "Ha ha" were still present in banks 154-193 when this share ended (find them with `review.py grep "Hehe|Ha ha"`) |

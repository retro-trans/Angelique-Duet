# Review guide

Read `BASE_RULES.md` (review sections) and `docs/translator_guide.md` (voices, terms, format rules) first.

Each reviewer owns a set of banks translated by somebody else, and does two separate stages on them:
1. **Accuracy**: compare every line with the Japanese in scene order. Check full meaning, missing or added detail, who speaks to
   whom, subjects and verbs restored, emotional force, choice roles, tags at the matching point of the sentence.
2. **Editorial**: reread as English in scene order: clear, spoken, in character, consistent terms. Fix what is wrong, leave what is
   merely different. Recheck changed lines against the Japanese.
Proofreading is a later stage by another agent; still fix typos you see.

## Commands (run from the project folder)
- `python tools/review.py dump BANK START COUNT` prints `ID|speaker|Japanese|English` for lines first used in that bank
  (repeats are shown once; `/` = original line break; `?3`/`?4` = choice list). Read about 150 lines at a time.
- `python tools/review.py fix FILE` applies `ID|new English|short reason` lines, checks format and fit, and updates every
  identical copy in all banks. Write only changed lines. Use `|` nowhere else. Write FILE to `work/build/rev_<bank>_<n>.txt`.
- `python tools/review.py grep REGEX` (English) or `grep REGEX --jp` (Japanese) searches all banks: use it before settling a term.
Do not edit translation json files by hand, do not run build.py or fill_repeats.py, do not change files in `tools/`,
and do not use the emulator.

## Settled decisions (do not change)
- Spellings: Julious, Clavis, Randy, Lumiale, Oscar, Marcel, Zephel, Olivie, Luva, Dia, Sara, Pastha, Chupi, Elysion, Felicia.
- "Sanctuary" (the Guardians' building), "Holy Land", "Sacred Guardian", "Queen Candidate", "Queen's Exam", "Sacrea", "Intimacy",
  "Compatibility", "High Priest", "Lake of Lovers", "Sugar Stars", "date" for a Sunday appointment.
- Item, drink and flower names: `work/translation/en/exe.en.json` (items 800C5E00..., flowers 800C6A24...).
- Zephel is blunt and contracted but uses full "-ing" forms.
- A name entered by the player has at most 10 letters.
- `{155:0}` entries carry no article.

## Report
Write `docs/review/accuracy_<share>.md`: lines examined and lines in share per bank, number changed, the kinds of errors found, and
every doubt left open with its ID (no Japanese sentences; single terms are fine). Your final message: the same in at most 15 lines.

## Proofreading stage
Read the English in order with `python tools/review.py dump BANK START COUNT --en` (about 250 lines at a time; `ID|speaker|English`).
Fix only spelling, grammar, punctuation, typos, missing or doubled words, wrong names, broken joins between neighbouring boxes and
format slips. `...` may open or close a line; interruptions and fragments are deliberate; drawn-out words ("Sooo") are voice.
Choice options may exceed nothing: 35 characters. Do not restyle. If a line looks wrong in meaning, check the Japanese (dump without
`--en`) and fix it only when the error is clear; otherwise list it. Settled since the review: "date" for Sunday appointments,
"for the day" (not "for today") when somebody goes home, "the Forest Lake", "Hee hee", "Horse Riding" item = "Introduction to Horse Riding".
Report file: `docs/review/proof_<share>.md`.

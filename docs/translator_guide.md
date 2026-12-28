# Translator guide: Angelique Duet (JP -> EN)

Romance / Queen-training simulation, 1998. Two girls compete to become the next Queen while nine Sacred Guardians
advise and court them. **Read `BASE_RULES.md` first**; its rules apply (accuracy, editorial and proofreading stages,
no softening, restore dropped subjects, never guess gender from a name, one unit in / one unit out).

## Workflow per bank
1. `python tools/dump.py BANK [START COUNT] --new` prints untranslated unique units: `OFFSET|SPEAKER|text`.
   `/` marks the original line breaks, `?3`/`?4` after the speaker marks a choice list. (Without `--new` you see all
   units, including repeats translated elsewhere, for context.)
2. Work in slices of about 80 units, in order, reading the neighbours. Write `OFFSET|English` lines (UTF-8) to
   `work/translation/en/drafts/BBB_nn.txt`, then run `python tools/import_tr.py BBB work/translation/en/drafts/BBB_nn.txt`.
   It merges the good lines and prints BAD/UNKNOWN lines with the reason. Fix and re-import only those.
3. After each slice reread it against the Japanese (accuracy), then as English (voice, flow), then proofread.
   Re-importing an offset replaces it.
4. Ignore exact repeats of lines from other banks: `--new` hides them and `tools/fill_repeats.py` copies them later.
   Do not run fill_repeats.py or build.py yourself, and never edit another bank's files or anything in `tools/`.

Settled wording: power costs are "2 points of your power"; `{155:0}` list entries have no article, so write "the {155:0}",
"this {155:0}" where English needs one; "found item" owners not named to the listener are "the owner"/"them".

## Format rules (checked by the importer)
- Plain ASCII only: `...` for the ellipsis, `--` for a dash, straight quotes. No Japanese, no hearts or notes.
- Every `{...}` tag must appear unchanged and **in the original order**. `{29}` = the player's name, `{30}` = the rival's
  name, `{29:_LAND}` = the player's continent, `{30:_LAND}` = the rival's; `{47}` and other bare numbers 31-54 = a
  character's name (word order around it is yours, order between tags is not). `{155:n}` = run-time word (a name,
  place or number), `{156:n}` = item or place name, `{157}` = a heart. `{143:750}` = pause, `{58:F2}` or `{58:DIR_L}` =
  expression or movement; these print nothing, so keep them at the matching point in the sentence.
- **Do not insert `/`** in dialogue: the builder wraps lines. Limit: 4 lines of about 38 characters (about 140 characters
  in all). The importer reports `5 lines` when it is too long; tighten the wording, never drop the end.
- Units containing `?3`: exactly 3 lines, `?4`: exactly 4 lines, separated by `/`, in the original roles
  (question line or lines, then the options). Each line at most 38 characters (options 35). Options are what the heroine
  says or does; keep their attitude distinct.
- A sentence may continue across units. Cut the English at the matching point.
- Terse stage lines such as "error" strings (`エラーだす`) become `Error`.

## Voice notes
- PLAYER lines exist in two versions: casual girl speech (…かな, …ちゃった) is Angelique; refined speech (…かしら, …ですわ)
  is Rosalia. Often both follow each other for the same moment. Write them differently.
- The Queen is addressed "Your Majesty". Guardians are addressed by name without honorific ("Julious"), except that the
  heroines say "Lord Julious" and so on for 〜様 (every Guardian), "Lady Dia" for ディア様. お嬢ちゃん (Oscar) = "little lady".
- Use contractions for Zephel, Oscar, Olivie, Randy, Marcel and Angelique; few for Julious, Clavis, Dia and Pastha.

## Characters
- アンジェリーク・リモージュ = **Angelique** (she/her): Cheerful, ordinary schoolgirl; casual, bubbly, easily flustered. Polite but unpolished to Guardians.
- ロザリア・デ・カタルヘナ = **Rosalia** (she/her): Proud aristocrat; elegant, haughty with her rival, impeccably polite to Guardians, kind underneath.
- 女王 = **the Queen** (she/her): Serene and commanding; tired warmth in private with Dia.
- ディア = **Dia** (she/her): Gentle, gracious, motherly guidance.
- 大神官・大陸の民 = **High Priest and continent residents** (they/them): Childlike, adoring, simple eager sentences. Speaker 68 is sniffy with the player.
- ジュリアス = **Julious** (he/him): Dignified and disciplined. Use measured, direct sentences.
- クラヴィス = **Clavis** (he/him): Reserved and laconic. Give his pauses room.
- ランディ = **Randy** (he/him): Upbeat, friendly and straightforward. Gets flustered around girls; keep his interrupted confessions unfinished. His concern becomes earnest and protective.
- リュミエール = **Lumiale** (he/him): Gentle and tactful, with a courteous register. Preserve his water, warmth and sweetness imagery, hesitant admissions, and firm statements about duty.
- オスカー = **Oscar** (he/him): Bold and openly flirtatious, with teasing confidence and theatrical self-importance. Keep the rosebud, knight, stage and flowing-time images, and the vulnerability beneath his confessions and gracious exits.
- マルセル = **Marcel** (he/him): Open, boyish and affectionate, with a spoiled streak. Preserve his laughter, nature friends, dependence, jealousy and abrupt hurt; distinguish liking someone deeply from saying the grown-up words "I love you."
- ゼフェル = **Zephel** (he/him): Blunt, restless and defensive. Use casual contractions. Preserve angry outbursts and concealed concern; keep offers of help distinct from demands for exclusivity, and leave interrupted confessions unfinished.
- オリヴィエ = **Olivie** (he/him): Playful, expressive and perceptive. Keep teasing, laughter and beauty advice conversational; preserve sharp criticism, dream imagery, earnest affection and gracious farewells.
- ルヴァ = **Luva** (he/him): Warm, thoughtful and unhurried. Keep courteous hesitations, bookish explanations, homesickness and gentle advice; preserve sharp disappointment, romantic anxiety and unfinished admissions.
- サラ = **Sara** (she/her): Fortune teller. Warm, worldly, teasing older-sister manner; romantic and frank.
- パスハ = **Pastha** (he/him): Researcher at the Royal Institute; Sara's partner. Curt, formal, factual.
- チュピ = **Chupi** (it/its; gender unverified): No spoken line here. Do not infer a gender or add a personality beyond the scene.

## Terms
女王候補 = Queen Candidate; 女王補佐官 = Queen's Aide; 守護聖 = Sacred Guardian; 聖地 = Holy Land; 王立研究院 = Royal Institute; 庭園 = Garden; 公園 = Park; 森の湖 = Forest Lake; 占いの館 = Fortune-Telling Hall; 私の部屋 = My Room; サクリア = Sacrea; 女王試験 = Queen's Exam; 精神 = Spirit; 品位 = Dignity; 親密度 = Intimacy; 相性 = Compatibility; 育成 = nurture; 妨害 = sabotage; 時の精霊 = Spirit of Time; 望み = Wishes; 占い = fortune reading; おまじない = charm; 謁見の間 = Audience Chamber; ラブラブフラッシュ = Love-Love Flash; 王立スモルニィ女学院 = Royal Smolny Academy; スモルニィの精神 = the Smolny spirit; 定期審査 = periodic review; 女王の資質 = queenly qualities; 牡羊 = Aries; 牡牛 = Taurus; 双子 = Gemini; 蟹 = Cancer; 獅子 = Leo; 乙女 = Virgo; 天秤 = Libra; 蠍 = Scorpio; 射手 = Sagittarius; 山羊 = Capricorn; 水瓶 = Aquarius; 魚 = Pisces; 主星 = main planet; 土の曜日 = Saturday; 飛空都市 = Floating City; エリューシオン = Elysion; フェリシア = Felicia; 首座の守護聖 = presiding Guardian; 執務室 = office; 天使様 = Angel; 大神官 = High Priest; 次元回廊 = Dimensional Corridor; 守護星座 = guardian constellation; 遊星盤 = Planetary Disc; 格言書 = Book of Maxims; システムデータ = System Data; メモリーカード = Memory Card; 物語を記す = record the story (save); 物語を読む = read the story (load); 中の島 = central island; 大陸 = continent; 日の曜日 = Sunday; 月の曜日 = Monday; 力を送る = send power; 光 = Light; 闇 = Darkness; 風 = Wind; 水 = Water; 炎 = Fire; 緑 = Green; 鋼 = Steel; 夢 = Dreams; 地 = Earth; 宇宙 = universe; 女王陛下 = Your Majesty / Her Majesty the Queen; 肖像画 = portrait; ばあや = Nanny

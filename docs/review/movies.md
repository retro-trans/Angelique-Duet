# Movie subtitles: how the lines were made, and what to check

330 subtitles in 40 movies (`work/translation/en/movies.en.json`: first frame, last frame + 1, one or two lines; 15 frames per second).

**No person has listened to them yet.** The Japanese was taken down by speech recognition: a full pass with each of two models (Whisper large-v3 and
large-v2), then every line cut out and recognised alone. The passes agree on nearly every line. Times come from a voice detector. The Japanese
transcripts stay local (`work/source/movies/`). The English then had an accuracy, an editing and a proofreading pass, with the voices of
`docs/translator_guide.md` (Marcel says "I like you so much", never "I love you").

A Japanese speaker should listen to these first. The passes differed, or the sound is covered by music, rain or shouting:

| Movie | Time (s) | English | Doubt |
| --- | --- | --- | --- |
| 01 | 20.8 | My angel, for eternity. | quiet, heard by one model only |
| 04 | 18.8 | As long as I live, my lady, | the word of address |
| 04 | 33.8 | Share your life with me. | quiet, heard by one model only |
| 06 | 0.5 | I... Look, I... | "I" or "this" |
| 13 | 16.9 | You've shown me the truth... / and taught me what love is. | where the phrase is cut: maybe "taught me true love" |
| 17 | 20-23 | (none) | hesitation sounds, left without a subtitle |
| 24 | 12.0 | and then you had to go first! | exact words unclear, meaning from the context |
| 28 | 16.7 | Your eyes shall be my star. | one pass missed "your eyes" |
| 32 | 0-3 | (none) | a gasp or a short word, left without a subtitle |
| 36 | 58-97 | the friends in the rain | chatter under rain and music; "I think it stopped!" and "I'm soaked!" are the least certain |
| 38 | 96-104 | Seriously?! / Hey, don't stop so suddenly! / You idiot! | shouting off screen |
| 39 | 41.1 | Treating me like a kid... | slurred |
| 39 | 61.5 | And then Zephel goes... | starts in the middle of a talk |
| 39 | 107-122 | greetings at the door | who says which hello |

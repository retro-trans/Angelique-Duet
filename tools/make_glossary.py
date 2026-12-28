# -*- coding: utf-8 -*-
"""Create work/glossary/angelique-duet.en.json from the approved sister-game glossary plus Duet entries,
and append the readable summary to docs/translator_guide.md."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 'E:/Projects/Angelique Special 2/work/glossary/angelique-special-2.en.json'
OUT = os.path.join(ROOT, 'work/glossary/angelique-duet.en.json')
GUIDE = os.path.join(ROOT, 'docs/translator_guide.md')
g = json.load(open(S, encoding='utf8'))
keep = {'ジュリアス', 'クラヴィス', 'ランディ', 'リュミエール', 'オスカー', 'マルセル', 'ゼフェル', 'オリヴィエ', 'ルヴァ', 'サラ', 'パスハ', 'チュピ'}
ch = [c for c in g['characters'] if c['jp'] in keep]
for c in ch:
    c.pop('voice_evidence', None)
    if c['jp'] == 'サラ': c.update(pronouns='she/her', voice="Fortune teller. Warm, worldly, teasing older-sister manner; romantic and frank.")
    if c['jp'] == 'パスハ': c.update(pronouns='he/him', voice="Researcher at the Royal Institute; Sara's partner. Curt, formal, factual.")
ch = [
    dict(jp='アンジェリーク・リモージュ', en='Angelique Limoges', display='Angelique', pronouns='she/her', role='Playable Queen Candidate, golden-haired',
         voice='Cheerful, ordinary schoolgirl; casual, bubbly, easily flustered. Polite but unpolished to Guardians.'),
    dict(jp='ロザリア・デ・カタルヘナ', en='Rosalia de Catargena', display='Rosalia', pronouns='she/her', role='Playable Queen Candidate, blue-eyed',
         voice='Proud aristocrat; elegant, haughty with her rival, impeccably polite to Guardians, kind underneath.'),
    dict(jp='女王', en='the Queen', pronouns='she/her', role='Reigning Queen', voice='Serene and commanding; tired warmth in private with Dia.'),
    dict(jp='ディア', en='Dia', pronouns='she/her', role="Queen's Aide", voice='Gentle, gracious, motherly guidance.'),
    dict(jp='大神官・大陸の民', en='High Priest and continent residents', role='Speakers 67 (player continent) and 68 (rival continent)',
         voice='Childlike, adoring, quirky "desu" speech; simple eager sentences. Speaker 68 is sniffy with the player.'),
] + ch
want = ('女王候補 女王補佐官 守護聖 聖地 飛空都市 王立研究院 庭園 公園 森の湖 占いの館 私の部屋 サクリア 女王試験 精神 品位 親密度 相性 育成 妨害 '
        '時の精霊 望み 占い おまじない 謁見の間 ラブラブフラッシュ 王立スモルニィ女学院 スモルニィの精神 定期審査 女王の資質 牡羊 牡牛 双子 蟹 獅子 乙女 '
        '天秤 蠍 射手 山羊 水瓶 魚 主星 土の曜日 エリューシオン フェリシア 首座の守護聖').split()
terms = [dict(jp=t['jp'], en=t['en']) for t in g['terms'] if t['jp'] in want]
extra = {'執務室': 'office', '天使様': 'Angel', '大神官': 'High Priest', '次元回廊': 'Dimensional Corridor', '守護星座': 'guardian constellation',
         '遊星盤': 'Planetary Disc', '格言書': 'Book of Maxims', 'システムデータ': 'System Data', 'メモリーカード': 'Memory Card',
         '物語を記す': 'record the story (save)', '物語を読む': 'read the story (load)', '中の島': 'central island', '大陸': 'continent',
         '日の曜日': 'Sunday', '月の曜日': 'Monday', '力を送る': 'send power', '光': 'Light', '闇': 'Darkness', '風': 'Wind', '水': 'Water',
         '炎': 'Fire', '緑': 'Green', '鋼': 'Steel', '夢': 'Dreams', '地': 'Earth', '宇宙': 'universe', '女王陛下': 'Your Majesty / Her Majesty the Queen',
         '肖像画': 'portrait', 'ばあや': 'Nanny'}
terms += [dict(jp=k, en=v) for k, v in extra.items()]
names = {56: 'current heroine', 57: 'rival heroine', 58: 'Julious', 59: 'Clavis', 60: 'Randy', 61: 'Lumiale', 62: 'Oscar', 63: 'Marcel', 64: 'Zephel',
         65: 'Olivie', 66: 'Luva', 67: "player's continent residents", 68: "rival's continent residents", 69: 'Dia', 70: 'Sara', 71: 'Pastha',
         72: 'Queen', 80: 'Angelique', 81: 'Rosalia'}
json.dump(dict(game='Angelique Duet', revision='SLPS-01337', language='en', sources=g['sources'], speakers={str(k): v for k, v in names.items()},
               characters=ch, terms=terms), open(OUT, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=1)
md = ['## Characters'] + ['- %s = **%s** (%s): %s' % (c['jp'], c.get('display', c['en']), c.get('pronouns', 'they/them'), c['voice']) for c in ch]
md += ['', '## Terms', '; '.join('%s = %s' % (t['jp'], t['en']) for t in terms), '']
t = open(GUIDE, encoding='utf8').read().split('## Characters')[0].rstrip() + '\n\n' + '\n'.join(md)
open(GUIDE, 'w', encoding='utf8', newline='\n').write(t)
print(len(ch), 'characters', len(terms), 'terms; missing', len(set(want) - {t['jp'] for t in g['terms']}))

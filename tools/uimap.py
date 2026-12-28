"""Write the UI map: work/ui/elements.json (every redrawn image element: disc file, image, box, English) and labelled in-game
screenshots work/ui/screen-*.png made from the playtest gallery.
uimap.py RUN_DIR   (RUN_DIR = work/playtests/<run>)

Boxes are x, y, width, height. "image" boxes are pixels inside the image of the disc file. "screen" boxes are 320x240 screen pixels."""
import json, os, sys
from PIL import Image, ImageDraw
import images as im
from lettering import DRINKS, CREDITS
from script import ROOT
OUT = os.path.join(ROOT, 'work/ui')

def elements():
    E = []
    def add(id, file, image, box, text, **k): E.append(dict(id=id, file=file, image=image, box=list(box), text=text, **k))
    note = 'texture page 704,0 of the 832x256 4bpp strip'
    for t, u, v, w in im.PLACES+[('Closed', 200, 128, 48)]: add('map.'+t, 0, 'strip', (u, v, w, 16), t, font='12px', where=note)
    for i, t in enumerate(im.DAYS): add('day.'+t, 0, 'strip', (48+16*(i % 5), 96+16*(i//5), 16, 16), t, font='8px', where=note)
    add('dateplate', 0, 'strip', (48, 64, 80, 24), 'Day', font='8px', where=note); add('population', 0, 'strip', (80, 112, 8, 8), '(small person)', where=note)
    page2 = 'texture page 832,0 of the strip'
    for t, u, v in im.CAKE: add('cake.'+t, 0, 'strip', (u, v, 56, 16), t, font='12px', where=page2)
    add('cake.title', 0, 'strip', (104, 176, 104, 16), 'Ingredients Needed', font='12px', where=page2)
    for t, b in (('Intimacy', (21, 57, 38, 12)), ('Compat.', (21, 73, 38, 12))): add('reading.'+t, 62, 0, b, t, font='8px')
    add('compat.good', 63, 0, (6, 24, 116, 16), 'Gets Along With', font='12px'); add('compat.bad', 63, 0, (198, 24, 116, 16), "Doesn't Get Along", font='12px')
    for x in (29, 250):
        for y, t in ((49, 'Intimacy'), (85, 'Compat.'), (149, 'Intimacy'), (185, 'Compat.')): add('compat.%s.%d.%d' % (t, x, y), 63, 0, (x, y, 41, 14), t, font='8px')
    add('data.Intimacy', 64, 0, (25, 74, 42, 13), 'Intimacy', font='8px'); add('data.Compat.', 64, 0, (25, 90, 42, 13), 'Compat.', font='8px')
    for x in (78, 201): add('data.People.%d' % x, 64, 0, (x, 184, 42, 13), 'People', font='8px'); add('data.Left.%d' % x, 64, 0, (x, 200, 42, 13), 'Left', font='8px')
    add('data.Current', 64, 0, (130, 199, 62, 16), 'Current', font='12px', also='sprite 52 covers the same place')
    for f in (62, 63, 64):
        for i, t in enumerate(im.SIGN3): add('badge%d.%s' % (f, t), f, 1+i, (0, 0, 32, 16), t, font='8px')
    for t, b in (('State of the Continent', (112, 18, 96, 19)), ('Current Number', (49, 47, 96, 17)), ("People's Wishes", (220, 47, 96, 17))): add('continent.'+t, 65, 0, b, t, font='12px')
    for i, t in enumerate(('Light', 'Darkness', 'Wind', 'Water', 'Fire', 'Green', 'Steel', 'Dreams', 'Earth')):
        add('continent.'+t, 65, 0, (40+95*(i % 3), 70+51*(i//3), 48, 17), t, font='12px')
    add('name.keys.ABC', 67, 0, (44, 92, 233, 132), '|'.join(im.KEYS1), font='12px', where='15x6 keys, 13x24 px apart, 19 px between groups')
    add('name.keys.abc', 67, 1, (0, 0, 233, 132), '|'.join(im.KEYS2), font='12px')
    for i, (t, x) in enumerate((('ABC', 84), ('abc', 136), ('OK', 188))): add('name.tab.'+t, 67, 2+i, (6, 4, 20, 11), t, font='12px', screen=[x, 56, 32, 20])
    for i, t in enumerate(im.SIGN12): add('sign.'+t, 68, 0, (35+44*(i % 6), 129+60*(i//6), 30, 14), t, font='8px', also='lit copies: images %d, %d' % (2+2*i, 3+2*i))
    add('sign.OK', 68, 32, (6, 4, 20, 11), 'OK', font='12px')
    for i, t in ((38, 'My sign is'), (39, 'My blood type:'), (40, 'Sign'), (41, 'Blood type')): add('sign.label.%d' % i, 68, i, (0, 0, 0, 0), t, font='12px', where='whole image')
    for i, t in enumerate(DRINKS): add('cafe.%d' % (i+1), 74, 12+2*i, (0, 0, 144, 12), t, font='Noto Sans', also='highlighted: image %d' % (13+2*i))
    add('title.logo', 81, 2, (0, 0, 0, 0), 'Angelique Duet', font='drawn', where='whole image', also='file 82 image 1')
    for i, t in ((2, 'New Game'), (3, 'Continue'), (4, 'Extras')): add('menu.'+t, 82, i, (12, 11, 72, 14), t, font='12px')
    for i, t in ((2, 'Opening'), (3, 'Pictures'), (4, 'Movies')): add('extras.'+t, 83, i, (4, 9, 56, 14), t, font='12px')
    add('brand', 280, 'raw 8bpp', (0, 0, 144, 24), 'Neoromance Game', font='Noto Sans')
    for i, c in enumerate(CREDITS): add('credit.%d' % (i+1), 281, 'raw 4bpp at 0x21E0', (0, 32*i, 224, 32), c if isinstance(c, str) else '   '.join(c), font='Noto Sans')
    return E

# gallery screen -> output name, labels (id, screen box)
SCREENS = {
    'Main menu': ('main-menu', [('title.logo', (62, 20, 188, 84)), ('menu.New Game', (47, 136, 96, 36)), ('menu.Continue', (175, 136, 96, 36)), ('menu.Extras', (111, 179, 96, 36))]),
    'Name entry, abc tab': ('name-entry', [('name.tab.ABC', (84, 52, 32, 21)), ('name.tab.abc', (136, 52, 32, 21)), ('name.tab.OK', (188, 52, 32, 21)), ('name.keys.abc', (42, 88, 236, 146))]),
    'Reading card': ('reading-card', [('reading.Intimacy', (20, 52, 40, 14)), ('reading.Compat.', (20, 68, 40, 14)), ('badge62.*', (143, 162, 34, 18))]),
    'State of the Continent': ('continent', [('continent.State of the Continent', (100, 12, 118, 18)), ('continent.Current Number', (48, 43, 82, 16)), ("continent.People's Wishes", (219, 43, 90, 16)),
                               ('continent.Light', (40, 68, 48, 15)), ('continent.Earth', (230, 177, 48, 15))]),
    'Sunday map': ('map', [('dateplate + day.*', (119, 11, 80, 24)), ('map.My Room', (115, 153, 52, 16)), ('map.Closed', (53, 93, 40, 15))]),
    'Cafe menu, first drink': ('cafe-menu', [('cafe.* (highlighted)', (30, 32, 144, 14)), ('cafe.*', (30, 54, 144, 56))]),
    'Extras, Movies tab': ('extras', [('extras.Pictures', (47, 90, 64, 34)), ('extras.Opening', (127, 90, 64, 34)), ('extras.Movies', (207, 90, 64, 34))]),
    'Credits reached in normal play': ('credits', [('credit.1', (48, 192, 224, 30))]),
    'Neoromance Game card': ('brand-card', [('brand', (88, 100, 144, 24))]),
}
def screens(run):
    L = json.load(open(os.path.join(run, 'screenshots.json'), encoding='utf-8')); L = L if isinstance(L, list) else L['screenshots']; done = {}
    for name, (out, labels) in SCREENS.items():
        r = [x for x in L if x['screen'] == name]
        if not r: print('no frame for', name); continue
        f = Image.open(os.path.join(run, r[-1]['file'])).convert('RGB').resize((960, 720)); d = ImageDraw.Draw(f)
        for id, (x, y, w, h) in labels:
            d.rectangle((3*x, 3*y, 3*(x+w), 3*(y+h)), outline=(255, 40, 40), width=2); tw = d.textlength(id)
            ty = 3*y-13 if y > 6 else 3*(y+h)+1
            d.rectangle((3*x, ty, 3*x+tw+4, ty+12), fill=(255, 40, 40)); d.text((3*x+2, ty), id, fill=(255, 255, 255))
        f.save(os.path.join(OUT, 'screen-%s.png' % out)); done['screen-%s.png' % out] = [dict(id=i, screen=list(b)) for i, b in labels]
    return done
if __name__ == '__main__':
    E = elements(); S = screens(sys.argv[1])
    with open(os.path.join(OUT, 'elements.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('{"note": %s,\n"screens": %s,\n"elements": [\n' % (json.dumps(__doc__.split('\n\n')[1]), json.dumps(S)))
        f.write(',\n'.join(json.dumps(e, ensure_ascii=False) for e in E)+'\n]}\n')
    print(len(E), 'elements,', len(S), 'screens')

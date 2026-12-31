"""Saves the list of pictures in the centre's public Google Drive folder to photos.json for the photo gallery.
Only file ids and names are saved: the pictures stay in Drive, so deleting one there takes it off the website.
A folder inside the main folder becomes an album. If Drive cannot be read, photos.json is left as it is."""
import datetime, html, json, pathlib, re, sys, urllib.request

FOLDER = '1qmR6RIvPa4cE1YyRnwzx9YWN2dq9VwOu'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'photos.json'


def entries(folder):
    request = urllib.request.Request('https://drive.google.com/embeddedfolderview?id=' + folder,
                                     headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=30) as r:
        page = r.read().decode('utf-8')
    if 'class="flip-entries"' not in page:
        raise ValueError('unexpected page for folder ' + folder)
    for part in page.split('<div class="flip-entry" id="entry-')[1:]:
        kind = re.search(r'/type/([\w.+/-]+)"', part)
        name = re.search(r'class="flip-entry-title">(.*?)</div>', part, re.S)
        if kind and name:
            yield part[:part.index('"')], kind[1], html.unescape(name[1]).strip()


def caption(name):
    name = re.sub(r'\.\w{2,5}$', '', name)
    # names given by cameras and phones say nothing to a visitor
    if re.match(r'(img|dsc|dscn|pxl|mvimg|photo|image|screenshot|whatsapp image|snapchat|\d)[\s_\-\d().]*', name, re.I) \
            and not re.search(r'[a-z]{4,}', re.sub(r'(?i)^(img|dsc|dscn|pxl|mvimg|photo|image|screenshot|whatsapp image|snapchat)', '', name)):
        return ''
    return re.sub(r'\s+', ' ', name.replace('_', ' ')).strip()


try:
    found = []
    for file_id, kind, name in entries(FOLDER):
        if kind.startswith('image/'):
            found.append((file_id, name, ''))
        elif kind == 'application/vnd.google-apps.folder':
            found += [(i, n, name) for i, k, n in entries(file_id) if k.startswith('image/')]
except (OSError, ValueError) as e:
    sys.exit(f'Google Drive could not be read, nothing changed: {e}')

saved = {i['id']: i['added'] for i in json.loads(OUT.read_text(encoding='utf-8'))['items']} if OUT.exists() else {}
today = datetime.date.today().isoformat()
items = [{'id': i, 'caption': caption(n), 'album': a, 'added': saved.get(i, today)} for i, n, a in found]
items.sort(key=lambda i: i['caption'].lower())
items.sort(key=lambda i: i['added'], reverse=True)
OUT.write_text(json.dumps({'items': items}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(items), 'photos')

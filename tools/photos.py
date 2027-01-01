"""Saves the list of pictures in the centre's public Google Drive folder to photos.json for the photo gallery.
Only file ids are saved: the pictures stay in Drive, so deleting one there takes it off the website.
Pictures in folders inside the main folder are included. If Drive cannot be read, photos.json is left as it is."""
import datetime, json, pathlib, re, sys, urllib.request

FOLDER = '1qmR6RIvPa4cE1YyRnwzx9YWN2dq9VwOu'
SKIP = '1ez6Wz5zNA4wO-rFWCcWQkzdv2EfiAykC'  # "Announcement images": for the notice board, not the gallery
OUT = pathlib.Path(__file__).resolve().parent.parent / 'photos.json'


def pictures(folder, depth=0):
    request = urllib.request.Request('https://drive.google.com/embeddedfolderview?id=' + folder,
                                     headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=30) as r:
        page = r.read().decode('utf-8')
    if 'class="flip-entries"' not in page:
        raise ValueError('unexpected page for folder ' + folder)
    for part in page.split('<div class="flip-entry" id="entry-')[1:]:
        file_id = part[:part.index('"')]
        if '/type/image/' in part:
            yield file_id
        elif 'href="https://drive.google.com/drive/folders/' in part and depth < 2 and file_id != SKIP:
            yield from pictures(file_id, depth + 1)


try:
    found = list(dict.fromkeys(pictures(FOLDER)))
except (OSError, ValueError) as e:
    sys.exit(f'Google Drive could not be read, nothing changed: {e}')

saved = {i['id']: i['added'] for i in json.loads(OUT.read_text(encoding='utf-8'))['items']} if OUT.exists() else {}
today = datetime.date.today().isoformat()
items = sorted(({'id': i, 'added': saved.get(i, today)} for i in found), key=lambda i: i['added'], reverse=True)
OUT.write_text(json.dumps({'items': items}, indent=1) + '\n', encoding='utf-8')
print(len(items), 'photos')

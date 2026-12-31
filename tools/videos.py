"""Saves the channel's public videos and Shorts to videos.json for the "Performances & Events" section.
Run by .github/workflows/videos.yml. If YouTube cannot be read, videos.json is left as it is."""
import json, pathlib, sys, urllib.error, urllib.request, xml.etree.ElementTree as ET

CHANNEL = 'UCHraGYNd5nyyQubwa8TJcYw'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'videos.json'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
FEED_LIMIT = 15  # YouTube lists only the newest 15


def read(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30) as r:
        return r.read()


def still_public(video_id):
    try:
        read('https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=' + video_id)
        return True
    except urllib.error.HTTPError as e:
        return e.code not in (400, 401, 403, 404)  # deleted or private; keep it on a passing error
    except OSError:
        return True


try:
    feed = ET.fromstring(read('https://www.youtube.com/feeds/videos.xml?channel_id=' + CHANNEL))
except (OSError, ET.ParseError) as e:
    sys.exit(f'YouTube could not be read, nothing changed: {e}')

items = []
for e in feed.findall('a:entry', NS):
    items.append({
        'id': e.findtext('yt:videoId', '', NS),
        'title': e.findtext('a:title', '', NS).strip(),
        'date': e.findtext('a:published', '', NS)[:10],
        'short': '/shorts/' in e.find('a:link', NS).get('href', ''),
    })

# Older videos drop off YouTube's list, so keep the saved ones that are still public.
if len(items) >= FEED_LIMIT and OUT.exists():
    known, oldest = {i['id'] for i in items}, min(i['date'] for i in items)
    items += [i for i in json.loads(OUT.read_text(encoding='utf-8'))['items']
              if i['id'] not in known and i['date'] <= oldest and still_public(i['id'])]

items.sort(key=lambda i: i['date'], reverse=True)
OUT.write_text(json.dumps({'items': items}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(len(items), 'videos')

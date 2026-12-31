"""Saves the latest child-friendly headlines to news.json for the "News for Curious Kids" section.

It takes the newest suitable story from each topic below, and keeps only the topic, headline, date and link.
Run daily by .github/workflows/news.yml.
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

SITE = 'https://www.snexplores.org/'
# Topic on the news site -> label shown on the card. Topics such as health are left out on purpose.
TOPICS = {'math': 'Maths', 'space': 'Space', 'animals': 'Animals', 'plants': 'Plants', 'fossils': 'Fossils',
          'earth': 'Our planet', 'physics': 'Science', 'tech': 'Technology'}
# Headlines with these words are skipped, because children read this website.
SKIP = re.compile(r'\b(kill\w*|murder\w*|dead|deadly|death\w*|die[sd]?|dying|suicid\w*|sex\w*|porn\w*|rape\w*|abus\w*|drug\w*|alcohol\w*|vap(e|es|ing)|'
                  r'smok(er|ers|ing)|gun\w*|shoot\w*|weapon\w*|bomb\w*|war|wars|terror\w*|menstrua\w*|period|periods|pregnan\w*|puberty|boob\w*|'
                  r'mental|depress\w*|anxiety|disease\w*|infect\w*|cancer\w*|virus\w*|gambl\w*|casino\w*|brain rot|brain-eating)\b', re.I)


def read(topic):
    request = urllib.request.Request(f'{SITE}topic/{topic}/feed', headers={'User-Agent': 'Mozilla/5.0 (compatible; daily headline reader)'})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return reply.read()


def stories(xml):
    for item in ET.fromstring(xml).iter('item'):
        title = ' '.join((item.findtext('title') or '').split())
        link = (item.findtext('link') or '').strip()
        date = item.findtext('pubDate')
        if title and date and link.startswith(SITE) and not SKIP.search(title):
            yield {'title': title[:160], 'link': link, 'date': parsedate_to_datetime(date).date().isoformat()}


def collect(read=read):
    items, used = [], set()
    for topic, label in TOPICS.items():
        try:
            story = next((s for s in stories(read(topic)) if s['link'] not in used), None)
        except (OSError, ET.ParseError) as problem:
            print(f'Skipped {topic}: {problem}')
            continue
        if story:
            used.add(story['link'])
            items.append({'topic': label, **story})
    return sorted(items, key=lambda i: i['date'], reverse=True)


if __name__ == '__main__':
    items = collect()
    if len(items) < 4:
        sys.exit('Too few headlines, so the saved ones stay.')
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump({'items': items}, f, ensure_ascii=False, indent=1)
        f.write('\n')

"""Saves the latest child-friendly stories to news.json for the "News for Curious Kids" section.

Up to 20 stories are kept for each topic button. Only the headline, date, link and picture are saved, never the article.
Pictures: NASA's own photos where NASA is the only credit and nobody is shown, otherwise our own drawings in news-art/ or a large
emoji chosen from the headline (the page draws its background).
Run daily by .github/workflows/news.yml.
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import quote

EXPLORES = 'https://www.snexplores.org/'
NASA = 'https://www.nasa.gov/'
AGENT = {'User-Agent': 'Mozilla/5.0 (compatible; daily headline reader)'}
PER_TOPIC = 20
PAGES = 3  # how far back to look in each feed
# Topic button -> feeds, best first. Topics such as health are left out on purpose.
TOPICS = {
    'Space': [NASA + 'category/solar-system/feed/', EXPLORES + 'topic/space/feed'],
    'Animals': [EXPLORES + 'topic/animals/feed'],
    'AI': [EXPLORES + 'topic/artificial-intelligence/feed'],
    'Our planet': [NASA + 'category/earth/feed/', EXPLORES + 'topic/earth/feed'],
    'Science': [EXPLORES + 'topic/physics/feed'],
    'Maths': [EXPLORES + 'topic/math/feed'],
    'Plants': [EXPLORES + 'topic/plants/feed'],
    'Fossils': [EXPLORES + 'topic/fossils/feed'],
    'Technology': [EXPLORES + 'topic/tech/feed'],
}
DRAWINGS = {'AI': 4}  # the other topics have two drawings each
# First match in the headline wins, unless that emoji is already used in the topic.
EMOJI = [(re.compile(rf'\b({words})', re.I), emoji) for words, emoji in (
    ('snake', '🐍'), ('scorpion', '🦂'), ('penguin', '🐧'), ('sea lion|seal', '🦭'), ('turtle', '🐢'), ('baboon|monkey|ape', '🐒'), ('octopus', '🐙'),
    ('orca|whale', '🐋'), ('dolphin', '🐬'), ('shark', '🦈'), ('sunfish|fish', '🐟'), ('sea slug|slug|snail', '🐌'), ('spider', '🕷️'), ('mosquito', '🦟'), ('ants?\\b', '🐜'),
    ('bees?\\b|pollinat', '🐝'), ('wasp|insect|leafhopper|bug', '🪲'), ('butterfl|moth', '🦋'), ('dogs?\\b|pets?\\b', '🐶'), ('cats?\\b|chatty', '🐱'), ('rhino', '🦏'), ('hippo', '🦛'),
    ('elephant', '🐘'), ('bear', '🐻'), ('bat|bats', '🦇'), ('frog', '🐸'), ('mole|rats?\\b|mouse|mice|squirrel', '🐭'), ('armadillo|robot|android', '🤖'), ('egret|bird|flap|wing', '🐦'),
    ('sea star|star', '⭐'), ('t\\. rex|tyrannosaur|theropod', '🦖'), ('dino|spinosaur|paleontolog', '🦕'), ('teeth|tooth', '🦷'), ('bone|skelet', '🦴'), ('footprint|trace', '🐾'),
    ('planet beyond|solar system|planets?\\b', '🪐'), ('northern light|aurora', '🌌'), ('black hole|event horizon|galax|dark matter|ordinary', '🌌'), ('moon', '🌙'), ('sun\\b|solar|sunscreen', '☀️'), ('rocket', '🚀'),
    ('life on other', '👽'), ('comet|asteroid|pluto', '☄️'), ('cotton candy', '🍭'), ('telescope|occultation', '🔭'), ('satellite', '🛰️'), ('kaboom|explo', '💥'), ('firework', '🎆'), ('magnet', '🧲'),
    ('wi-fi|signal', '📶'), ('static|electric|lightning', '⚡'), ('buoyancy|ships?\\b|boat', '🚢'), ('wave', '🌊'), ('(rain)?water\\b|rain\\b|hydrogel|virga', '💧'), ('nobel|prize|award', '🏅'), ('random', '🎲'), ('clock|time\\b', '⏰'),
    ('gold', '🪙'), ('pyramid', '🔺'), ('atom|particle|nucle|quantum|photon|antimatter|alloy|metal', '⚛️'), ('experiment|chemi', '🧪'), ('noise|sound|song|hear|vibration|pitch', '🎵'),
    ('fibonacci', '🐚'), ('equation|math symbols|exponent|logarithm', '🧮'), ('origami', '🦢'), ('paradox|mystery|clue', '🔍'), ('symmetry', '🦋'), ('topology', '🍩'), ('brain|think|reason|dumber', '🧠'),
    ('algorithm|boolean|software|writ', '💻'), ('pottery|ancient', '🏺'), ('shatter', '🔨'), ('fractal|snow|ice\\b', '❄️'), ('pattern', '🔷'), ('rose|petal', '🌹'), ('corn', '🌽'), ('algal|kelp|alga', '🌿'), ('superbloom|bloom', '🌼'),
    ('spore|fung|mushroom', '🍄'), ('world cup', '⚽'), ('pollen|allerg', '🤧'), ('tree|bark|pinecone|forest', '🌲'), ('protein|bean', '🫘'), ('flower|flies', '🌺'), ('autumn|leaves', '🍁'),
    ('potato|tomato', '🍅'), ('banana', '🍌'), ('stinky', '👃'), ('photos?\\b|image', '📷'), ('drone', '🚁'), ('vr\\b|virtual', '🥽'), ('nail', '💅'), ('minecraft|video game|pok.mon|play', '🎮'), ('map', '🗺️'),
    ('chatbot|speak|talk|lip', '💬'), ('phone|touch', '📱'), ('farm', '🚜'), ('engineer|tool', '🛠️'), ('germ|microbe', '🦠'), ('dna|genetic', '🧬'), ('teen|kid', '🎓'),
    ('guard|shield|cyber', '🛡️'), ('watermark|art\\b|color', '🎨'), ('tutor|homework|citation|science-fair', '📚'), ('help', '🤝'), ('cyclone|storm|hurricane', '🌀'), ('drought|desert|heat', '🏜️'), ('ocean|sea\\b|el ni', '🌊'),
    ('avalanche|mountain|fjord', '🏔️'), ('earthquake|seism', '🌋'), ('cit(y|ies)', '🏙️'), ('snowball|cold', '⛄'), ('green|eco|recycl', '♻️'), ('weather|cloud', '🌦️'), ('gem|crystal|mineral', '💎'), ('monster', '🐉'),
    ('fossil', '🦴'), ('space', '🚀'), ('earth', '🌍'), ('ai\\b', '🤖'), ('math', '➗'))]
SPARE = {'Space': '🚀🌙🌠🔭🌞🌑', 'Animals': '🦊🦉🐼🦒🐨🦓', 'AI': '🤖💡💻🧠💬', 'Our planet': '🌍🌊🌋🌧🌈🏝', 'Science': '🔬🧪💡🧲🌡', 'Maths': '🔢📐📏🧩🎯📊',
         'Plants': '🌱🌻🌳🍀🌵🌷', 'Fossils': '🦕🦴🐚🪨⛏🦣', 'Technology': '💡🔋🖥🔧🎧📡'}
# Headlines with these words are skipped, because children read this website.
SKIP = re.compile(r'\b(kill\w*|murder\w*|dead|deadly|death\w*|die[sd]?|dying|suicid\w*|sex\w*|porn\w*|rape\w*|abus\w*|drug\w*|alcohol\w*|vap(e|es|ing)|'
                  r'smok(e|er|ers|ing)|gun\w*|shoot\w*|weapon\w*|bomb\w*|war|wars|terror\w*|menstrua\w*|period|periods|pregnan\w*|puberty|boob\w*|'
                  r'mental|depress\w*|anxiety|disease\w*|infect\w*|cancer\w*|virus\w*|diet\w*|hack\w*|gambl\w*|casino\w*|brain rot|brain-eating|'
                  r'fires?|wildfires?|prey|naked|blood spatter|smash\w*|racial|racis\w*|prejudiced|stressed|job-screening|predator dined|rotting flesh)\b', re.I)
# NASA office news that would not interest children.
OFFICE = re.compile(r'\b(awards?|contract\w*|interns?|names|selects|honor\w*|graphic|media|coverage|invites|budget|administrator|test countdown|TB \d)\b', re.I)
OWN_PHOTO = re.compile(r"(credits?:\s*)?NASA( Earth Observatory|/JPL-Caltech| Goddard)?(\s*/\s*[A-Z][\w.'’-]+( [A-Z][\w.'’-]+){1,2})?", re.I)
OTHERS = re.compile(r'\b(ESA|CSA|JAXA|STScI|MSSS|ASU|SpaceX|University|Observatory of|Lockheed|Boeing|Getty|Reuters)\b|©')
PEOPLE = re.compile(r'\b(panel\w*|stage|seated|sit|sits|sitting|stand|stands|standing|speak\w*|audience|event|ceremony|man|men|woman|women|person|people|crew|astronauts?|engineers?|workers?|technicians?|team|student\w*|child\w*|he|she|his|her|they|selfie|logo|insignia|meatball)\b', re.I)

# The picture's description must name one of these, because descriptions do not always mention the people shown.
NATURE = re.compile(r'\b(satellite|mars|martian|moon|lunar|earth|planet\w*|jupiter|saturn|venus|mercury|uranus|neptune|pluto|sun|solar|comet|asteroid|crater\w*|star|stars|'
                    r'galax\w+|nebula|aurora\w*|rover|telescope|cyclones?|hurricane|storm\w*|clouds?|lakes?|rivers?|ocean|sea|islands?|glacier\w*|ice|snow\w*|volcano\w*|'
                    r'desert|forest|mountains?|coast\w*|birds?|egret|eagle|heron|owl|turtles?|alligator|dolphins?|manatee|bobcat|wetlands?|flowers?)\b', re.I)


def read(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as reply:
        return reply.read()


def is_picture(url):
    try:
        request = urllib.request.Request(url, headers={**AGENT, 'Referer': 'https://rishikasandeep.github.io/'})
        with urllib.request.urlopen(request, timeout=30) as reply:
            return reply.headers.get_content_type() in ('image/jpeg', 'image/png', 'image/webp')
    except OSError:
        return False


def nasa_photo(item, check):
    """Returns the story's first picture and its credit, only when it is clearly NASA's own and shows no people."""
    page = item.findtext('{http://purl.org/rss/1.0/modules/content/}encoded') or ''
    image = re.search(r'<img[^>]*>', page)
    credits = [' '.join(html.unescape(re.sub('<[^>]+>', '', c)).split()) for c in re.findall(r'(?s)class="[^"]*\bcredits\b[^"]*"[^>]*>(.*?)</div>', page)]
    if not image or not credits or any(OTHERS.search(c) or not OWN_PHOTO.fullmatch(c) for c in credits):
        return {}
    source = re.search(r'\bsrc="([^"]+)"', image[0])
    about = html.unescape((re.search(r'\balt="([^"]*)"', image[0]) or ['', ''])[1])
    if not source or PEOPLE.search(about) or not NATURE.search(about):
        return {}
    url = quote(html.unescape(source[1]).split('?')[0], safe=':/%') + '?w=640'
    if not re.match(r'https://(www|assets\.science|images-assets)\.nasa\.gov/', url) or not check(url):
        return {}
    return {'photo': url, 'credit': re.sub(r'(?i)^credits?:\s*', '', credits[0])[:60]}


def stories(xml, check):
    for item in ET.fromstring(xml).iter('item'):
        title = ' '.join((item.findtext('title') or '').split())
        link = (item.findtext('link') or '').strip()
        date = item.findtext('pubDate')
        nasa = bool(re.match(r'https://(www|science)\.nasa\.gov/', link))
        if not title or not date or not (nasa or link.startswith(EXPLORES)) or SKIP.search(title) or nasa and OFFICE.search(title):
            continue
        yield {'title': title[:160], 'link': link, 'date': parsedate_to_datetime(date).date().isoformat(), 'item': item, 'nasa': nasa}


def recent(feed, read, check):
    for page in range(1, PAGES + 1):
        try:
            yield from stories(read(feed if page == 1 else f'{feed}?paged={page}'), check)
        except (OSError, ET.ParseError) as problem:
            print(f'Skipped {feed} page {page}: {problem}')
            return


def collect(read=read, check=is_picture):
    used, topics = set(), []
    for topic, feeds in TOPICS.items():
        chosen = []
        for number, feed in enumerate(feeds):
            room = PER_TOPIC // len(feeds) * (number + 1)
            for story in recent(feed, read, check):
                if len(chosen) >= room:
                    break
                if story['link'] in used or topic == 'AI' and not re.search(r'\bAIs?\b', story['title']):
                    continue
                item, nasa = story.pop('item'), story.pop('nasa')
                photo = nasa_photo(item, check) if nasa else {}
                if nasa and not photo:
                    continue
                used.add(story['link'])
                chosen.append({'topic': topic, **story, **photo})
        chosen.sort(key=lambda s: s['date'], reverse=True)
        shown, drawn = set(), 0
        for story in chosen:
            if 'photo' in story:
                continue
            fits = [emoji for words, emoji in EMOJI if words.search(story['title']) and emoji not in shown]
            if not fits and drawn < DRAWINGS.get(topic, 2):
                drawn += 1
                story['art'] = f"{topic.lower().replace(' ', '-')}-{drawn}"
                continue
            story['emoji'] = (fits or [e for e in SPARE[topic] if e not in shown] or SPARE[topic])[0]
            shown.add(story['emoji'])
        topics.append(chosen)
    # One story from every topic, then the second from every topic, and so on, so "All" starts with a mix.
    return [chosen[n] for n in range(PER_TOPIC) for chosen in topics if n < len(chosen)]


if __name__ == '__main__':
    items = collect()
    if len(items) < 40:
        sys.exit('Too few stories, so the saved ones stay.')
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump({'items': items}, f, ensure_ascii=False, indent=1)
        f.write('\n')

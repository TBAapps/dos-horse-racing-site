"""Builds every page of timbukalso.com/pritters from one place (2.0 redesign, Dec 2026).

    python3 _build/gen.py

Facts come from the game code (TBAapps/Pritters, branch v2) and are kept in _build/creatures.json and below.
Jekyll ignores folders that start with "_", so this folder is never published.
"""
import html, json, os, re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://timbukalso.com'
APP = 'https://apps.apple.com/app/id6822543541'
TODAY = date.today().isoformat()
E = html.escape

CREATURES = json.load(open(os.path.join(ROOT, '_build', 'creatures.json')))
RARITIES = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary']
RARITY_POINTS = {'Common': 1, 'Uncommon': 2, 'Rare': 3, 'Epic': 4, 'Legendary': 5}

AREAS = [
    dict(id='fanwart', slug='fanwart-ponds', name='Fanwart Ponds', short='Fanwart Ponds', rank=1, mult='1×', blurb='Your home fishing spot, a quiet pond in the woods beside Fanwart Village.', shot='collection', count=20),
    dict(id='swamp', slug='swamp', name='Swamp', short='the Swamp', rank=8, mult='1.5×', blurb='A misty old bog to the south-west, where the fishing is famously strange.', shot='swamp', count=25),
    dict(id='geyser', slug='geyser-basin', name='Geyser Basin', short='Geyser Basin', rank=16, mult='2×', blurb='Rainbow hot springs out east, bubbling and steaming all day long.', shot='geyser', count=25),
    dict(id='oasis', slug='desert-oasis', name='Desert Oasis', short='the Desert Oasis', rank=24, mult='2.5×', blurb='The bluest pool you ever saw, past the south-east dunes.', shot='oasis', count=25),
    dict(id='lake', slug='frozen-lake', name='Frozen Lake', short='the Frozen Lake', rank=32, mult='3×', blurb='A frozen lake way up north, fished through holes in the ice.', shot='lake', count=25),
]
AREA = {a['id']: a for a in AREAS}
BY_AREA = {a['id']: [c for c in CREATURES if c['area'] == a['id']] for a in AREAS}
BY_ID = {c['id']: c for c in CREATURES}

PRITTER_DAYS = [('2027-01-05', ['peartle']), ('2027-01-26', ['mermatee']), ('2027-02-16', ['gillzard']), ('2027-03-09', ['xolmander']),
    ('2027-03-30', ['mistwisp']), ('2027-04-20', ['squecho']), ('2027-05-11', ['shrimpington']), ('2027-06-01', ['haibyss']),
    ('2027-06-22', ['kelpromancer']), ('2027-07-13', ['splirt', 'shoral']), ('2027-08-03', ['gupgulp']), ('2027-08-24', ['currentail']),
    ('2027-09-14', ['thuddie']), ('2027-10-05', ['leviatitan']), ('2027-10-26', ['deweaver']), ('2027-11-16', ['plotter']),
    ('2027-12-07', ['driplet']), ('2027-12-28', ['belboggan', 'flipple'])]
SUNDAYS = ['2027-01-03', '2027-02-07', '2027-03-07', '2027-04-04', '2027-05-02', '2027-06-06', '2027-07-04', '2027-08-01',
    '2027-09-05', '2027-10-03', '2027-11-07', '2027-12-05']
DAY_OF = {pid: d for d, ids in PRITTER_DAYS for pid in ids}

def nice(d, weekday=True):
    y, m, dd = map(int, d.split('-'))
    dt = date(y, m, dd)
    return dt.strftime(('%a, ' if weekday else '') + '%b ') + str(dd) + (', ' + str(y) if not weekday else '')

def img(c, kind=''):
    return f"/pritters/img/p/{c['id']}{'-' + kind if kind else ''}.webp"

NAV = [('Guide', '/pritters/guide/'), ('Tips', '/pritters/tips/'), ('Areas', '/pritters/areas/'), ('Pritters', '/pritters/collection/'),
       ('Events', '/pritters/events/'), ('Support', '/pritters/support/')]

def page(path, title, desc, body, *, jsonld=(), image='/pritters/social-card.jpg', current=None, crumbs=None):
    url = BASE + path
    ld = list(jsonld)
    if crumbs:
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(crumbs)]})
    nav = ''.join(f'<a href="{u}"{" aria-current=page" if current == n else ""}>{n}</a>' for n, u in NAV)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="apple-itunes-app" content="app-id=6822543541">
<meta name="theme-color" content="#17301F">
<link rel="icon" type="image/x-icon" href="/pritters/favicon/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/pritters/favicon/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/pritters/favicon/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pritters: Catch &amp; Collect">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{BASE}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{BASE}{image}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/pritters/site.css">
{''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="w">
  <a class="brand" href="/pritters/"><img src="/pritters/images/app-icon-72.png" alt="" width="36" height="36">Pritters</a>
  <nav class="nav" aria-label="Pritters">{nav}</nav>
  <a class="get" href="{APP}">Get the game</a>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="w">
  <div class="cols">
    <div><h4>Play</h4><a href="/pritters/guide/">How to play</a><a href="/pritters/tips/">Hints &amp; tips</a><a href="/pritters/events/">Events calendar</a><a href="{APP}">App Store</a></div>
    <div><h4>Explore</h4><a href="/pritters/areas/">The five waters</a><a href="/pritters/collection/">All 120 Pritters</a><a href="/pritters/press/">Press kit</a></div>
    <div><h4>Help</h4><a href="/pritters/support/">Support</a><a href="/pritters/privacy/">Privacy policy</a><a href="mailto:admin@timbukalso.com">admin@timbukalso.com</a></div>
    <div><h4>Timbuk-Also</h4><a href="/">Studio home</a><a href="/dos/">DOS Horse Racing</a></div>
  </div>
  <p class="legal-line">&copy; 2026 Timbuk-Also LLC. Pritters is a trademark of Timbuk-Also LLC.</p>
</div></footer>
</body>
</html>
'''
    dst = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w').write(out)
    SITEMAP.append(path)

SITEMAP = []

def ph(h1, lead, *, bg='fanwart', crumbs=None, extra=''):
    c = ''
    if crumbs:
        c = '<div class="crumbs">' + ' › '.join(f'<a href="{u}">{E(n)}</a>' for n, u in crumbs[:-1]) + f' › {E(crumbs[-1][0])}</div>'
    return f'''<div class="ph"><img class="bg" src="/pritters/img/areas/{bg}-wide.webp" alt="" fetchpriority="high"><div class="w">{c}<h1>{h1}</h1><p>{lead}</p>{extra}</div></div>'''

def band():
    return f'''<div class="band"><div class="w"><h2>Grab your rod</h2><p>Pritters is free on the App Store for iPhone. No account, and it plays offline.</p><a class="btn" href="{APP}">Download free</a></div></div>'''

def tile(c, sub=None):
    return (f'<a class="tile r-{c["rarity"]}" href="/pritters/{c["id"]}/"><img src="{img(c)}" alt="{E(c["name"])}" loading="lazy" width="110" height="110">'
            f'<b>{E(c["name"])}</b><span>{E(sub if sub is not None else c["rarity"])}</span></a>')

def faq_ld(qas):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in qas]}

def faq_html(qas):
    return ''.join(f'<details><summary>{E(q)}</summary><p>{a}</p></details>' for q, a in qas)

GAME_LD = {'@context': 'https://schema.org', '@type': 'VideoGame', 'name': 'Pritters: Catch & Collect', 'alternateName': 'Pritters',
    'url': BASE + '/pritters/', 'image': BASE + '/pritters/images/key-art.jpg',
    'description': 'A free cozy fishing and creature-collecting game for iPhone. Catch 120 Pritters across five waters, unlock their Underworld and Auroral forms, earn trophies, and join Party Pool events.',
    'gamePlatform': 'iPhone', 'operatingSystem': 'iOS', 'applicationCategory': 'Game', 'genre': ['Casual', 'Simulation', 'Collecting', 'Fishing'],
    'playMode': 'SinglePlayer', 'numberOfPlayers': 1, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    'author': {'@type': 'Organization', 'name': 'Timbuk-Also LLC', 'url': BASE + '/'}, 'publisher': {'@type': 'Organization', 'name': 'Timbuk-Also LLC'},
    'installUrl': APP, 'softwareVersion': '2.0'}

# ---------------------------------------------------------------- home
def home():
    qas = [
        ('Is Pritters free?', 'Yes. Pritters is free to download and play. The only ads are ones you choose to watch for bonus Bait Berries, and the optional purchases (Golden Lure, Event Lure and Tackle Boxes) are never required.'),
        ('How many Pritters are there?', '120 Pritters live in five waters: 20 in Fanwart Ponds and 25 each in the Swamp, Geyser Basin, Desert Oasis and Frozen Lake. Every Pritter also has an Underworld and an Auroral form, for 360 forms in all. Event Pritters visit the Party Pool too.'),
        ('Is Pritters on Android?', 'Not yet. Pritters is available for iPhone on the App Store.'),
        ('Do I need an account or internet?', 'No account, ever. Progress saves on your iPhone and the game plays offline. You only need a connection for the Party Pool, ads and purchases.'),
        ('Who makes Pritters?', 'Pritters is made by Timbuk-Also LLC, a one-person independent studio.'),
    ]
    feats = [
        ('Party Pool events', 'Pritter Days, New Pritter Sundays and holiday weeks bring featured Pritters, prizes and rare event forms.', '/pritters/events/'),
        ('Berry Garden', 'Three bushes behind your house grow a free Bait Berry every 2 hours each.', '/pritters/tips/#berries'),
        ('Fishing License', 'Your Fisher Rank, title and stats. Each new rank pays berries and opens new waters.', '/pritters/guide/#rank'),
        ('Secret forms', 'Finish an area and its Pritters start appearing in spooky Underworld and glowing Auroral forms.', '/pritters/guide/#forms'),
        ('Trophy room', 'Catch 15, 25 and 35 of a Pritter and Elder Harry carves it in wood, stone and gold.', '/pritters/guide/#trophies'),
        ('The Guardians', 'Something has been changing the Pritters. Catch every form of one kind and Elder Harry tells you what.', '/pritters/guide/#guardians'),
    ]
    picks = ['peartle', 'leviatitan'] + [c['id'] for a in AREAS[1:] for c in BY_AREA[a['id']] if c['rarity'] in ('Legendary',)][:4] + [BY_AREA[a][0]['id'] for a in ['swamp', 'geyser', 'oasis', 'lake']]
    shots = [('swamp', 'The Swamp'), ('lake', 'Frozen Lake'), ('geyser', 'Geyser Basin'), ('map', 'The Fanwart map'), ('garden', 'Berry Garden'),
             ('license', 'Fishing License'), ('collection', 'Collection'), ('oasis', 'Desert Oasis'), ('trophies', 'Trophy room')]
    body = f'''
<div class="hero"><img class="bg" src="/pritters/img/areas/fanwart-wide.webp" alt="" fetchpriority="high"><div class="w">
  <div>
    <h1 class="sr-h1"><span class="sr">Pritters: Catch &amp; Collect, </span><img class="logo" src="/pritters/img/ui/logo.webp" alt="" width="380"><span class="tag">A cozy fishing game where every catch is a critter</span></h1>
    <p class="lead">Time your cast, catch 120 odd little Pritters across five waters of Fanwart, and fill Elder Harry's trophy room. Free for iPhone.</p>
    <div class="btns"><a class="btn" href="{APP}">Download free</a><a class="btn ghost" href="/pritters/guide/">How to play</a></div>
    <small>Free · iPhone · No account · Plays offline</small>
  </div>
  <img class="phone" src="/pritters/img/shots/swamp.webp" alt="Fishing in the Swamp in Pritters" width="300">
</div></div>

<section><div class="w">
  <span class="kicker">At a glance</span>
  <h2 class="h2">Pritters: Catch &amp; Collect</h2>
  <p class="sub">A free cozy fishing and creature-collecting game for iPhone by Timbuk-Also LLC.</p>
  <dl class="glance">
    <div><dt>Pritters</dt><dd>120<small>in 5 waters</small></dd></div>
    <div><dt>Forms</dt><dd>360<small>Base, Underworld, Auroral</small></dd></div>
    <div><dt>Price</dt><dd>Free<small>optional ads and purchases</small></dd></div>
    <div><dt>Events</dt><dd>30 in 2027<small>at the Party Pool</small></dd></div>
    <div><dt>Account</dt><dd>None<small>saves on device, plays offline</small></dd></div>
    <div><dt>Platform</dt><dd>iPhone<small>iOS, App Store</small></dd></div>
  </dl>
</div></section>

<section class="alt"><div class="w">
  <span class="kicker">How it plays</span><h2 class="h2">Cast, catch, collect</h2><p class="sub">Every cast is a two-second skill game. Aim better, catch rarer.</p>
  <div class="g5">
    <div class="card"><span class="num">1</span><h3>Cast</h3><p>Stop the sliding marker in three targets. The more you hit, the rarer the bite.</p></div>
    <div class="card"><span class="num">2</span><h3>Collect</h3><p>Every catch joins your Collection: 120 Pritters and 240 secret forms.</p></div>
    <div class="card"><span class="num">3</span><h3>Earn bait</h3><p>Each cast costs a Bait Berry. Win mini games or pick your Berry Garden for more.</p></div>
    <div class="card"><span class="num">4</span><h3>Rank up</h3><p>Catches raise your Fisher Rank, which opens new waters and pays out berries.</p></div>
    <div class="card"><span class="num">5</span><h3>Win trophies</h3><p>Catch a Pritter 15, 25 and 35 times for wood, stone and gold trophies.</p></div>
  </div>
</div></section>

<section><div class="w">
  <span class="kicker">The world</span><h2 class="h2">Five waters to fish</h2><p class="sub">Start at Fanwart Ponds. Your Fisher Rank opens the rest, each with its own 25 Pritters.</p>
  <div class="g5">{''.join(f'<a class="area" href="/pritters/areas/{a["slug"]}/"><img src="/pritters/img/areas/{a["id"]}.webp" alt="" loading="lazy"><div class="in"><span class="pill dark">{"Start here" if a["rank"] == 1 else "Rank " + str(a["rank"])}</span><h3>{a["name"]}</h3><p>{a["count"]} Pritters</p></div></a>' for a in AREAS)}</div>
</div></section>

<section class="alt"><div class="w">
  <span class="kicker">What's inside</span><h2 class="h2">More than a fishing game</h2><p class="sub">Little things to come back for, every day.</p>
  <div class="g3">{''.join(f'<a class="card" style="text-decoration:none;color:inherit" href="{u}"><h3>{t}</h3><p>{d}</p></a>' for t, d, u in feats)}</div>
</div></section>

<section><div class="w">
  <span class="kicker">Screenshots</span><h2 class="h2">Take a look</h2>
  <div class="shots">{''.join(f'<figure><img src="/pritters/img/shots/{s}.webp" alt="{E(cap)} in Pritters" loading="lazy" width="230"><figcaption>{E(cap)}</figcaption></figure>' for s, cap in shots)}</div>
</div></section>

<section class="alt"><div class="w">
  <span class="kicker">Meet them</span><h2 class="h2">A few of the 120 Pritters</h2><p class="sub">From pond pebbles to legends of the deep. <a href="/pritters/collection/">See all 120</a>.</p>
  <div class="tiles">{''.join(tile(BY_ID[i], AREA[BY_ID[i]["area"]]["name"]) for i in picks)}</div>
</div></section>

<section><div class="w" style="max-width:820px">
  <h2 class="h2">Quick answers</h2><div style="margin-top:16px">{faq_html(qas)}</div>
</div></section>
{band()}'''
    page('/pritters/', 'Pritters: Catch & Collect | Cozy Fishing Game for iPhone',
         'Pritters is a free cozy fishing and creature-collecting game for iPhone. Catch 120 Pritters across five waters, unlock 240 secret forms, earn trophies and join Party Pool events.',
         body, jsonld=[GAME_LD, faq_ld(qas)], crumbs=None)

# ---------------------------------------------------------------- areas
def area_table():
    rows = ''.join(f'<tr><td><a href="/pritters/areas/{a["slug"]}/">{a["name"]}</a></td><td>{"Start" if a["rank"] == 1 else "Rank " + str(a["rank"])}</td><td>{a["count"]}</td><td>{a["mult"]}</td></tr>' for a in AREAS)
    return f'<div class="tw"><table><thead><tr><th>Area</th><th>Opens at</th><th>Pritters</th><th>Rank points</th></tr></thead><tbody>{rows}</tbody></table></div>'

def areas():
    body = ph('The five waters of Fanwart', 'Pritters has five fishing areas with 120 Pritters in all. Fanwart Ponds is open from the start, and your Fisher Rank opens the other four, one at a time.', bg='lake',
              crumbs=[('Pritters', '/pritters/'), ('Areas', '/pritters/areas/')])
    body += f'''<section><div class="w">
  <div class="g5">{''.join(f'<a class="area" href="/pritters/areas/{a["slug"]}/"><img src="/pritters/img/areas/{a["id"]}.webp" alt="" loading="lazy"><div class="in"><span class="pill dark">{"Start here" if a["rank"] == 1 else "Rank " + str(a["rank"])}</span><h3>{a["name"]}</h3><p>{E(a["blurb"])}</p></div></a>' for a in AREAS)}</div>
</div></section>
<section class="alt"><div class="w prose" style="max-width:860px">
  <h2>Compare the areas</h2>
  <p>Deeper waters pay more: every catch earns Fisher Rank points by rarity (Common 1 to Legendary 5), times the area's multiplier.</p>
  {area_table()}
  <p>Each newer area holds 9 Common, 7 Uncommon, 4 Rare, 3 Epic and 2 Legendary Pritters. Fanwart Ponds holds 8, 6, 3, 2 and 1.</p>
  <h2>Finishing an area</h2>
  <p>Catch every base Pritter in an area to unlock its secret Underworld and Auroral forms. Catch every form and Elder Harry gives you 30 Bait Berries and a Golden Lure. The very last area you finish gives an Event Lure instead.</p>
</div></section>{band()}'''
    page('/pritters/areas/', 'Pritters Areas: All Five Waters and When They Open',
         'The five fishing areas in Pritters: Fanwart Ponds, Swamp (Rank 8), Geyser Basin (Rank 16), Desert Oasis (Rank 24) and Frozen Lake (Rank 32), with 120 Pritters in all.',
         body, current='Areas', crumbs=[('Pritters', '/pritters/'), ('Areas', '/pritters/areas/')])
    for a in AREAS:
        cs = BY_AREA[a['id']]
        counts = {r: sum(1 for c in cs if c['rarity'] == r) for r in RARITIES}
        split = ', '.join(f'{counts[r]} {r}' for r in RARITIES)
        opens = 'is open from the start' if a['rank'] == 1 else f'opens at Fisher Rank {a["rank"]}'
        lead = f'{a["short"][0].upper() + a["short"][1:]} {opens} and is home to {len(cs)} Pritters: {split}.'
        groups = ''.join(f'<div class="rh r-{r}"><span class="dot"></span><h3>{r}</h3><span>{counts[r]}</span></div><div class="tiles">{"".join(tile(c) for c in cs if c["rarity"] == r)}</div>' for r in RARITIES)
        nxt = AREAS[(AREAS.index(a) + 1) % len(AREAS)]
        prv = AREAS[AREAS.index(a) - 1]
        body = ph(a['name'], E(lead), bg=a['id'], crumbs=[('Pritters', '/pritters/'), ('Areas', '/pritters/areas/'), (a['name'], f'/pritters/areas/{a["slug"]}/')])
        body += f'''<section><div class="w"><div class="split">
  <div class="prose">
    <p style="font-size:19px">{E(a["blurb"])}</p>
    <dl class="facts" style="margin-top:20px">
      <dt>Opens</dt><dd>{"From the start" if a["rank"] == 1 else "At Fisher Rank " + str(a["rank"])}</dd>
      <dt>Pritters</dt><dd>{len(cs)} ({len(cs) * 3} forms with their Underworld and Auroral forms)</dd>
      <dt>Rank points</dt><dd>{a["mult"]} per catch</dd>
      <dt>Secret forms</dt><dd>Appear after you catch all {len(cs)} base Pritters here</dd>
      <dt>Completion gift</dt><dd>30 Bait Berries and a Golden Lure for catching all {len(cs) * 3} forms</dd>
    </dl>
  </div>
  <img class="shot" src="/pritters/img/shots/{a["shot"]}.webp" alt="{E(a["name"])} in Pritters" loading="lazy" width="300">
</div></div></section>
<section class="alt"><div class="w"><h2 class="h2">The {len(cs)} Pritters of {E(a["name"])}</h2>{groups}
<div class="pager"><a href="/pritters/areas/{prv["slug"]}/">‹ {prv["name"]}</a><a href="/pritters/areas/{nxt["slug"]}/">{nxt["name"]} ›</a></div></div></section>{band()}'''
        page(f'/pritters/areas/{a["slug"]}/', f'{a["name"]} in Pritters: All {len(cs)} Pritters and How to Unlock It',
             f'{lead} Catches here earn {a["mult"]} Fisher Rank points.', body, current='Areas', image=f'/pritters/img/areas/{a["id"]}-wide.webp',
             crumbs=[('Pritters', '/pritters/'), ('Areas', '/pritters/areas/'), (a['name'], f'/pritters/areas/{a["slug"]}/')])

# ---------------------------------------------------------------- collection + pritter pages
def collection():
    chips = ''.join(f'<a href="#{a["slug"]}">{a["name"]} · {a["count"]}</a>' for a in AREAS)
    secs = ''
    for a in AREAS:
        cs = BY_AREA[a['id']]
        secs += f'<h2 class="h2" id="{a["slug"]}" style="margin-top:40px;scroll-margin-top:120px"><a href="/pritters/areas/{a["slug"]}/" style="color:inherit;text-decoration:none">{a["name"]}</a></h2><p class="sub" style="margin-bottom:0">{len(cs)} Pritters · {"open from the start" if a["rank"] == 1 else "opens at Rank " + str(a["rank"])}</p>'
        for r in RARITIES:
            g = [c for c in cs if c['rarity'] == r]
            secs += f'<div class="rh r-{r}"><span class="dot"></span><h3>{r}</h3><span>{len(g)}</span></div><div class="tiles">{"".join(tile(c) for c in g)}</div>'
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'All 120 Pritters', 'numberOfItems': len(CREATURES),
          'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': c['name'], 'url': f'{BASE}/pritters/{c["id"]}/'} for i, c in enumerate(CREATURES)]}
    body = ph('All 120 Pritters', 'Every Pritter in the game, by area and rarity. Each one also has an Underworld and an Auroral form, for 360 forms in all.', bg='geyser',
              crumbs=[('Pritters', '/pritters/'), ('All Pritters', '/pritters/collection/')], extra=f'<div class="toc">{"".join(f"<a href=\"#{a["slug"]}\">{a["name"]}</a>" for a in AREAS)}</div>')
    body += f'<section><div class="w">{secs}</div></section>{band()}'
    page('/pritters/collection/', 'All 120 Pritters: Complete List by Area and Rarity',
         'The complete list of all 120 Pritters in Pritters: Catch & Collect, sorted by area (Fanwart Ponds, Swamp, Geyser Basin, Desert Oasis, Frozen Lake) and rarity.',
         body, current='Pritters', jsonld=[ld], crumbs=[('Pritters', '/pritters/'), ('All Pritters', '/pritters/collection/')])

def pritter_pages():
    for a in AREAS:
        cs = BY_AREA[a['id']]
        for i, c in enumerate(cs):
            prv, nxt = cs[i - 1], cs[(i + 1) % len(cs)]
            n = c['name']
            opens = 'open from the start' if a['rank'] == 1 else f'which opens at Fisher Rank {a["rank"]}'
            lead = f'{n} is a {c["rarity"]} Pritter that lives in {a["short"]} ({opens}) in Pritters: Catch &amp; Collect for iPhone.'
            day = DAY_OF.get(c['id'])
            event = f'<dt>Pritter Day</dt><dd><a href="/pritters/events/">{nice(day)}, 2027</a> at the Party Pool</dd>' if day else ''
            say = f'<p class="say">Say it: {E(c["say"])}</p>' if c.get('say') else ''
            others = [x for x in cs if x['id'] != c['id']][:6] if False else [cs[(i + k) % len(cs)] for k in range(2, 8)]
            body = f'''<div class="ph" style="padding:0"><img class="bg" src="/pritters/img/areas/{a["id"]}-wide.webp" alt=""><div class="w" style="padding-top:18px;padding-bottom:18px"><div class="crumbs" style="margin:0"><a href="/pritters/">Pritters</a> › <a href="/pritters/areas/{a["slug"]}/">{a["name"]}</a> › {E(n)}</div></div></div>
<section><div class="w"><div class="pp">
  <div>
    <div class="stage"><img src="{img(c)}" alt="{E(n)}, a {c["rarity"]} Pritter" width="360" height="360"></div>
    <div class="forms">
      <figure><img src="{img(c)}" alt="{E(n)}" loading="lazy"><figcaption>Base</figcaption></figure>
      <figure><img src="{img(c, "underworld")}" alt="Underworld {E(n)}" loading="lazy"><figcaption>Underworld</figcaption></figure>
      <figure><img src="{img(c, "auroral")}" alt="Auroral {E(n)}" loading="lazy"><figcaption>Auroral</figcaption></figure>
    </div>
  </div>
  <div>
    <h1 style="font-size:clamp(38px,6vw,58px)">{E(n)}</h1>{say}
    <p style="margin-top:12px"><span class="rar r-{c["rarity"]}">{c["rarity"]}</span> <a class="pill" style="text-decoration:none;background:var(--white);border:1px solid var(--line)" href="/pritters/areas/{a["slug"]}/">{a["name"]}</a></p>
    <p class="quote">{E(c["description"])}</p>
    <p style="margin-bottom:18px">{lead}</p>
    <dl class="facts">
      <dt>Area</dt><dd><a href="/pritters/areas/{a["slug"]}/">{a["name"]}</a> ({"open from the start" if a["rank"] == 1 else "opens at Rank " + str(a["rank"])})</dd>
      <dt>Rarity</dt><dd>{c["rarity"]}. <a href="/pritters/guide/#casting">Better casts</a> catch rarer Pritters.</dd>
      <dt>Rank points</dt><dd>{RARITY_POINTS[c["rarity"]]} point{"s" if RARITY_POINTS[c["rarity"]] > 1 else ""} per catch{"" if a["rank"] == 1 else ", times " + a["mult"] + " in " + a["short"]}</dd>
      <dt>Secret forms</dt><dd>Underworld and Auroral, after you catch every base Pritter in {a["short"]}</dd>
      <dt>Trophies</dt><dd>Catch 15, 25 and 35 {E(n)} (any form) for wood, stone and gold</dd>
      {event}
    </dl>
  </div>
</div>
<div class="pager"><a href="/pritters/{prv["id"]}/">‹ {E(prv["name"])}</a><a href="/pritters/{nxt["id"]}/">{E(nxt["name"])} ›</a></div>
</div></section>
<section class="alt"><div class="w"><h2 class="h2">More from {E(a["name"])}</h2><div class="tiles" style="margin-top:16px">{"".join(tile(x) for x in others)}</div>
<p class="note"><a href="/pritters/areas/{a["slug"]}/">All {len(cs)} Pritters of {a["name"]}</a> · <a href="/pritters/collection/">All 120 Pritters</a></p></div></section>{band()}'''
            desc = f'{n} is a {c["rarity"]} Pritter from {a["short"]} in Pritters: Catch & Collect. {c["description"]}'
            page(f'/pritters/{c["id"]}/', f'{n} ({c["rarity"]}, {a["name"]}) | Pritters', desc[:300], body, current='Pritters',
                 image=img(c), crumbs=[('Pritters', '/pritters/'), (a['name'], f'/pritters/areas/{a["slug"]}/'), (n, f'/pritters/{c["id"]}/')])

# ---------------------------------------------------------------- guide
def guide():
    odds = [('Miss (0 targets)', [81.5, 16.3, 2, 0.2, 0.01]), ('Good (1)', [48, 32, 12, 6, 2]), ('Great (2)', [31, 31, 20, 13, 5]), ('Perfect (3)', [15, 25, 30, 20, 10])]
    otab = ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td>{v:g}%</td>' for v in vs) + '</tr>' for n, vs in odds)
    pus = [('slow_marker', 'Slower Marker', 'The marker sweeps half as fast on your next cast.'), ('bigger_target', 'Bigger Target', 'The targets are twice as wide on your next cast.'),
           ('zero_out_common', 'Zero-out Common', 'Your next cast can’t catch a Common.'), ('double_cast', 'Double Cast', 'Catch two Pritters; the second is always rarer.'),
           ('second_chance', 'Second Chance', 'Swap a non-Legendary catch for a hidden upgrade.'), ('variant_surge', 'Variant Surge', 'Your next catch is a secret form.'),
           ('dark_energy', 'Dark Energy', 'Your next catch is an Underworld form.'), ('starlight_beam', 'Starlight Beam', 'Your next catch is an Auroral form.')]
    puh = ''.join(f'<div class="card" style="display:flex;gap:14px;align-items:flex-start;padding:16px"><img src="/pritters/images/icons/{i}.webp" alt="" width="52" height="52" style="flex:none;border-radius:12px"><div><h3 style="font-size:18px">{t}</h3><p style="font-size:15px">{d}</p></div></div>' for i, t, d in pus)
    titles = [(1, 'Newcomer'), (8, 'Trailblazer'), (16, 'Explorer'), (24, 'Wayfinder'), (32, 'Voyager'), (40, 'Pritter Whisperer'), (48, 'Legend Seeker'), (56, 'Grand Angler'), (64, 'Master of Fanwart'), (72, 'Myth Hunter'), (80, 'Fanwart Legend')]
    qas = [
        ('How do I catch rare Pritters?', 'Land more targets. A Perfect cast (all three) gives a 10% chance at a Legendary, while a missed cast gives 0.01%.'),
        ('How do I get more Bait Berries?', 'Win any of the four mini games (3 berries, doubled with an optional ad), pick your Berry Garden, rank up, finish areas and win Party Pool prizes. Tackle Boxes are optional bait packs.'),
        ('How do I unlock new areas?', 'Raise your Fisher Rank by catching Pritters. The Swamp opens at Rank 8, Geyser Basin at 16, Desert Oasis at 24 and Frozen Lake at 32.'),
        ('How do I unlock secret forms?', 'Catch every base Pritter in an area. After that, its Pritters can also appear in Underworld and Auroral forms.'),
        ('How do trophies work?', 'Catch 15, 25 and 35 of the same Pritter (any form) for its wood, stone and gold trophy.'),
    ]
    toc = [('casting', 'Casting'), ('bait', 'Bait'), ('powerups', 'Power-ups'), ('rank', 'Rank & areas'), ('forms', 'Secret forms'), ('trophies', 'Trophies'), ('lures', 'Lures'), ('events', 'Events'), ('guardians', 'Guardians'), ('faq', 'FAQ')]
    body = ph('How to Play Pritters', 'Everything in one place: casting and odds, Bait Berries, power-ups, Fisher Rank, secret forms, trophies, events and the Guardians.', bg='fanwart',
              crumbs=[('Pritters', '/pritters/'), ('Guide', '/pritters/guide/')], extra='<div class="toc">' + ''.join(f'<a href="#{i}">{t}</a>' for i, t in toc) + '</div>')
    body += f'''<section><div class="w prose" style="max-width:880px">
<h2 id="casting">1. Casting</h2>
<div class="split"><div><p>Tap <b>CAST</b>, then tap <b>STOP</b> three times as the marker sweeps the bar: in the left target, the right target, then the center. Each new area has its own bar shape. The more targets you land, the rarer your catch can be.</p>
<p>A missed cast can snag junk (10% on a miss, 3% with one target, never with two or more). Junk washes away your power-ups and empties your battery.</p></div>
<img class="shot" src="/pritters/img/shots/geyser.webp" alt="Casting at Geyser Basin" loading="lazy" width="260"></div>
<div class="tw"><table><thead><tr><th>Your cast</th><th>Common</th><th>Uncommon</th><th>Rare</th><th>Epic</th><th>Legendary</th></tr></thead><tbody>{otab}</tbody></table></div>

<h2 id="bait">2. Bait Berries</h2>
<p>Every cast uses one Bait Berry. When you run out, <b>Cast</b> becomes <b>Get Bait</b>. Ways to get more:</p>
<div class="tw"><table><thead><tr><th>Source</th><th>Berries</th></tr></thead><tbody>
<tr><td>Win a mini game (Berry Match, Basket Catch, Image Shuffle, Memory Match)</td><td>3 (6 with an optional ad)</td></tr>
<tr><td>Berry Garden in Fanwart Village (3 bushes)</td><td>1 per bush every 2 hours</td></tr>
<tr><td>Optional ad on the Get Bait screen</td><td>3</td></tr>
<tr><td>Fisher Rank rewards</td><td>3 at Rank 4, 12, 20…; 6 at Rank 8, 16, 24…</td></tr>
<tr><td>Finish an area (every form)</td><td>30, plus a lure</td></tr>
<tr><td>Party Pool prizes</td><td>10 for 3 featured catches, 30 for 15</td></tr>
<tr><td>Tackle Box (optional purchase)</td><td>30 (Small) or 120 (Large)</td></tr>
</tbody></table></div>

<h2 id="powerups">3. Battery &amp; power-ups</h2>
<p>Each cast charges your battery by one (a Perfect cast by two). At 6 charges you earn a power-up. Hold two at a time and tap one before a cast. The last three appear once secret forms unlock.</p>
<div class="g2" style="margin-top:14px">{puh}</div>

<h2 id="rank">4. Fisher Rank &amp; new waters</h2>
<p>Every catch earns Fisher Rank points by rarity (Common 1 to Legendary 5), multiplied in the newer waters. Your rank, title and stats live on your <b>Fishing License</b>. New ranks open new waters:</p>
{area_table()}
<p>Every 8 ranks brings a new title and 6 Bait Berries: {", ".join(f"{t} ({r})" for r, t in titles)}. The ranks halfway between pay 3 berries, and rewards keep coming after Fanwart Legend.</p>

<h2 id="forms">5. Collection &amp; secret forms</h2>
<p>All 120 Pritters have an <b>Underworld</b> form and an <b>Auroral</b> form, for 360 forms in all. Catch every base Pritter in an area and its secret forms start to appear: about 65% of Common and Uncommon catches and 50% of rarer ones, split evenly between Underworld and Auroral. <a href="/pritters/collection/">Browse all 120 Pritters</a>.</p>

<h2 id="trophies">6. Trophies</h2>
<p>Catch 15, 25 and 35 of the same Pritter (any form) and Elder Harry carves its <b>wood</b>, <b>stone</b> and <b>gold</b> trophy for your trophy room in Fanwart Village.</p>

<h2 id="lures">7. Golden Lure &amp; Event Lure</h2>
<p>A <b>Golden Lure</b> guarantees a Pritter form you haven't caught yet. You earn one for finishing an area, or buy one. An <b>Event Lure</b> guarantees the rare event catch at the Party Pool. You earn them from Party Pool prizes and for finishing your last area, or buy one. Golden Lures never expire.</p>

<h2 id="events">8. Party Pool events</h2>
<p>The Party Pool on the map hosts <b>Pritter Days</b> (a featured Pritter, every third Tuesday), <b>New Pritter Sundays</b> (a brand-new Pritter, first Sunday of the month) and catch-up Thursdays for events you missed. It needs an internet connection to check the date. <a href="/pritters/events/">See the 2027 calendar</a>.</p>

<h2 id="guardians">9. The Guardians</h2>
<details class="spoiler"><summary>How to reach the endgame</summary>
<p>Catch <b>every Auroral form</b> (120) or <b>every Underworld form</b> (120) across all five waters, and Elder Harry brews a potion that calls one of two Guardians. Each capture attempt soaks 5 Bait Berries and has five rounds, one per bar shape, and every round needs a Perfect cast.</p>
<p>Your rank helps: from Rank 60 the marker is 20% slower on capture attempts, at Rank 80 the targets are 50% wider, and every rank from 85 slows the marker another 2%.</p></details>

<h2 id="faq">Quick answers</h2>
{faq_html(qas)}
<p class="note">Want the lesser-known stuff? Read <a href="/pritters/tips/">Hints &amp; Tips</a>.</p>
</div></section>{band()}'''
    page('/pritters/guide/', 'How to Play Pritters: Complete Guide (2.0)',
         'The complete Pritters guide: casting and rarity odds, every way to get Bait Berries, power-ups, Fisher Rank and new areas, secret forms, trophies, lures, events and the Guardians.',
         body, current='Guide', jsonld=[faq_ld(qas)], crumbs=[('Pritters', '/pritters/'), ('Guide', '/pritters/guide/')])

# ---------------------------------------------------------------- tips
def tips():
    qas = [
        ('How do I get free Bait Berries in Pritters?', 'Pick the Berry Garden behind your house in Fanwart Village: three bushes each grow one berry every 2 hours, and a bush stops growing until it is picked.'),
        ('How do I avoid catching junk?', 'Land at least two of the three targets. Junk only bites on a missed cast (10%) or a one-target cast (3%).'),
        ('How rare are event Pritters?', 'The special event form bites about 1 in 150 Party Pool casts, no matter how well you cast. An Event Lure makes it a sure catch.'),
        ('Does Fisher Rank help catch the Guardians?', 'Yes. From Rank 60 the marker is 20% slower on capture attempts, at Rank 80 the targets get 50% wider, and every rank from 85 on slows the marker another 2%.'),
    ]
    sections = [
        ('berries', 'Free Bait Berries', [
            '<b>Pick your Berry Garden every few hours.</b> Three bushes behind your house each grow a berry every 2 hours, but a bush stops growing until you pick it. Check in about every 6 hours to never waste one.',
            '<b>Rank up for berries.</b> Every 4 ranks pays: 3 berries halfway between titles, 6 berries with each new title. It keeps paying past Rank 80.',
            '<b>Finish an area.</b> Catch every form and Elder Harry gives you 30 berries and a Golden Lure.',
            '<b>Double mini game prizes</b> with an optional ad: 3 berries becomes 6.']),
        ('casting', 'Casting secrets', [
            '<b>Two targets means zero junk.</b> Junk only bites on a miss (10%) or a one-target cast (3%), so your power-ups stay safe.',
            '<b>Perfect beats miss 1,000 to 1 for Legendaries:</b> 10% against 0.01%.',
            '<b>Hunting secret forms? Commons are your friend.</b> 65% of Common and Uncommon catches come in a secret form, against 50% for Rare and up.',
            '<b>Perfect casts charge your battery twice as fast,</b> so you earn power-ups sooner.']),
        ('events', 'Party Pool &amp; events', [
            '<b>The rarest event catch is about 1 in 150,</b> however well you cast. Save Event Lures for it: they make it a sure catch.',
            '<b>Aim still matters for the featured Pritter:</b> 15% on a miss, up to 35% on a Perfect.',
            '<b>Missed an event? Check Thursdays.</b> Past events come back on catch-up Thursdays.',
            '<b>Free Event Lure:</b> catch 7 of every regular form of the featured Pritter.',
            '<b>Holiday weeks dress up 40% of base catches</b> (Valentine’s, Thanksgiving and Christmas weeks).']),
        ('areas', 'Areas &amp; Fisher Rank', [
            '<b>Rank up faster in newer waters:</b> catches earn 1.5× in the Swamp, 2× at Geyser Basin, 2.5× at Desert Oasis and 3× on Frozen Lake.',
            '<b>Keep your Golden Lures.</b> They never expire, so save one for an area’s last few forms.',
            '<b>Cichlidoscope comes in six colors.</b> Its card flips through every color you’ve found.']),
    ]
    secs = ''.join(f'<h2 id="{i}">{t}</h2><ul class="tips">{"".join(f"<li>{x}</li>" for x in items)}</ul>' for i, t, items in sections)
    body = ph('Pritters Hints &amp; Tips', 'The things most players miss: free berries, how to never catch junk, the real odds on event Pritters, and how rank helps with the Guardians.', bg='oasis',
              crumbs=[('Pritters', '/pritters/'), ('Tips', '/pritters/tips/')], extra='<div class="toc"><a href="#berries">Berries</a><a href="#casting">Casting</a><a href="#events">Events</a><a href="#areas">Areas</a><a href="#guardians">Guardians</a></div>')
    body += f'''<section><div class="w prose" style="max-width:860px">
<div class="harry"><img src="/pritters/img/harry/whisper.webp" alt="Elder Harry" width="84"><p>"A few things I’ve picked up on these waters. Don’t tell the other fishers."<br><b>Elder Harry</b></p></div>
<div style="margin-top:34px">{secs}</div>
<h2 id="guardians">The Guardians</h2>
<details class="spoiler"><summary>Tips for the endgame</summary>
<p>You need every Auroral form or every Underworld form across all five waters (120 forms). Starlight Beam and Dark Energy are the fastest way to fill the last gaps.</p>
<p>Each capture attempt costs 5 Bait Berries and needs five Perfect casts in a row, so come stocked.</p>
<p>Rank helps: 20% slower marker from Rank 60, 50% wider targets at Rank 80, and another 2% slower for every rank from 85 (about 29% slower at Rank 90, 42% at Rank 100).</p></details>
<p class="note">New to the game? Start with the <a href="/pritters/guide/">full guide</a>.</p>
</div></section>{band()}'''
    page('/pritters/tips/', 'Pritters Hints & Tips: Secrets Most Players Miss',
         'Little-known Pritters tips: free berries from the Berry Garden, how to never catch junk, the real odds on event Pritters, catch-up Thursdays, and how Fisher Rank helps with the Guardians.',
         body, current='Tips', jsonld=[faq_ld(qas)], crumbs=[('Pritters', '/pritters/'), ('Tips', '/pritters/tips/')])

# ---------------------------------------------------------------- events
def events():
    rows = ''
    for d, ids in PRITTER_DAYS:
        names = ' + '.join(f'<a href="/pritters/{i}/">{BY_ID[i]["name"]}</a>' for i in ids)
        rar = ' / '.join(BY_ID[i]['rarity'] for i in ids)
        rows += f'<tr><td>{nice(d)}</td><td>{names}</td><td>{rar}</td></tr>'
    sundays = ''.join(f'<li class="pill" style="background:var(--white);border:1px solid var(--line)">{nice(d)}</li>' for d in SUNDAYS)
    qas = [('When are Pritters events?', 'Pritter Days run every third Tuesday in 2027, starting January 5. New Pritter Sundays run on the first Sunday of every month, starting January 3. Each event lasts one day, midnight to midnight Pacific time.'),
           ('I missed an event. Can I still get it?', 'Yes. Missed events come back on catch-up Thursdays, oldest first.'),
           ('How do I catch Sareva, Elder Harry’s horse?', 'Visit the Party Pool before January 1, 2027. Your first visit gives a free Event Lure, which brings her in for sure. Without one she bites about 1 in 150 casts.')]
    body = ph('Pritters Events: 2027 Schedule', 'Events happen at the Party Pool on the Fanwart map, one day at a time, midnight to midnight Pacific time. The Party Pool needs an internet connection to check the date.', bg='geyser',
              crumbs=[('Pritters', '/pritters/'), ('Events', '/pritters/events/')], extra='<div class="toc"><a href="#launch">Launch Party</a><a href="#days">Pritter Days</a><a href="#sundays">New Pritter Sundays</a><a href="#prizes">Prizes</a><a href="#holidays">Holidays</a></div>')
    body += f'''<section><div class="w prose" style="max-width:880px">
<h2 id="launch">Launch Party: now through January 1, 2027</h2>
<p>Elder Harry left the gate open for one second, and his horse <b>Sareva</b> bolted into the Party Pool. Your first visit during the party comes with a free Event Lure that brings her in on your next cast. Without a lure she bites about 1 in 150 casts. Sareva is a one-time catch and never comes back.</p>

<h2 id="days">Pritter Days</h2>
<p>Every third Tuesday, one Fanwart Ponds Pritter is featured. It bites far more often there: 15% of catches on a missed cast, up to 35% on a Perfect one.</p>
<div class="tw"><table><thead><tr><th>Date (2027)</th><th>Featured Pritter</th><th>Rarity</th></tr></thead><tbody>{rows}</tbody></table></div>

<h2 id="sundays">New Pritter Sundays</h2>
<p>On the first Sunday of each month, a brand-new Pritter you can't catch anywhere else visits the Party Pool, with the same prizes as a Pritter Day. Who's next is a surprise.</p>
<ul style="list-style:none;display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">{sundays}</ul>

<h2 id="prizes">Prizes</h2>
<div class="tw"><table><thead><tr><th>Catch</th><th>Prize</th></tr></thead><tbody>
<tr><td>3 of the featured Pritter (any form)</td><td>10 Bait Berries</td></tr>
<tr><td>15 of the featured Pritter</td><td>30 Bait Berries</td></tr>
<tr><td>7 of every regular form you can get</td><td>A free Event Lure</td></tr>
<tr><td>The special event form (about 1 in 150 casts, or sure with an Event Lure)</td><td>Its trading card for your binder</td></tr>
</tbody></table></div>
<p>Every Party Pool catch earns 3 Fisher Rank points. Missed an event? It comes back for you on a <b>catch-up Thursday</b>, oldest first.</p>

<h2 id="holidays">Holiday weeks</h2>
<p>During a holiday week, 40% of base catches come out dressed for the occasion, and each holiday has its own page in your Collection. Weeks run from 7 days before the holiday through the day itself.</p>
<div class="tw"><table><thead><tr><th>Holiday</th><th>Dates</th></tr></thead><tbody><tr><td>Christmas</td><td>Dec 18 – 25</td></tr><tr><td>Valentine’s Day</td><td>Feb 7 – 14</td></tr><tr><td>Thanksgiving (US)</td><td>The week before the 4th Thursday of November</td></tr></tbody></table></div>

<h2>Quick answers</h2>{faq_html(qas)}
</div></section>{band()}'''
    ev_ld = [{'@context': 'https://schema.org', '@type': 'Event', 'name': f'Pritter Day: {" + ".join(BY_ID[i]["name"] for i in ids)}', 'startDate': d, 'endDate': d,
              'eventAttendanceMode': 'https://schema.org/OnlineEventAttendanceMode', 'eventStatus': 'https://schema.org/EventScheduled',
              'location': {'@type': 'VirtualLocation', 'url': BASE + '/pritters/events/'}, 'organizer': {'@type': 'Organization', 'name': 'Timbuk-Also LLC', 'url': BASE + '/'},
              'description': f'{" and ".join(BY_ID[i]["name"] for i in ids)} featured at the Party Pool in Pritters: Catch & Collect.'} for d, ids in PRITTER_DAYS]
    page('/pritters/events/', 'Pritters Events 2027: Pritter Days, New Pritter Sundays & Launch Party',
         'The 2027 Pritters event calendar: every Pritter Day and its featured Pritter, New Pritter Sundays, prizes, holiday weeks, catch-up Thursdays and the Launch Party (through Jan 1, 2027).',
         body, current='Events', jsonld=[faq_ld(qas)] + ev_ld, crumbs=[('Pritters', '/pritters/'), ('Events', '/pritters/events/')])

# ---------------------------------------------------------------- support
def support():
    qas = [
        ('I’m out of Bait Berries. What now?', 'Tap Get Bait. Win a mini game for 3 berries, watch an optional ad for 3 more, or pick your Berry Garden on the map (Fanwart Village). Tackle Boxes are optional bait packs on the same screen.'),
        ('How do I open the new areas?', 'Keep catching to raise your Fisher Rank. The Swamp opens at Rank 8, Geyser Basin at 16, Desert Oasis at 24 and Frozen Lake at 32. Open the map to travel.'),
        ('The Party Pool won’t open.', 'The Party Pool checks today’s date online, so it needs an internet connection. Everything else plays offline.'),
        ('Is my progress saved?', 'Yes, automatically, on your iPhone. There are no accounts or cloud saves yet, so deleting the app or switching phones starts you fresh.'),
        ('How do I see the tutorial or rules again?', 'Open the menu and tap Replay Tutorial, or open the Guide in the same menu.'),
        ('Does Pritters have ads or purchases?', 'There are no pop-up ads: the only ads are ones you choose to watch for bait. Optional purchases are the Golden Lure, the Event Lure and two Tackle Boxes, all under Perks in the menu.'),
        ('A purchase didn’t show up.', 'Open the menu, tap Perks, then Restore Purchases while signed in with the Apple ID you used. Lures and berries live on the phone you bought them on.'),
        ('How do I start over?', 'Open the menu and tap Reset Game. This erases your storyline progress and can’t be undone. Your event catches are kept.'),
        ('How do I change my ad tracking choice?', 'On iPhone, go to Settings › Privacy & Security › Tracking and switch Pritters on or off. Ads still appear when you choose to watch one, just less tailored.'),
    ]
    body = ph('Pritters Support', 'Something not working, or a question about the game? We read every message.', bg='village', crumbs=[('Pritters', '/pritters/'), ('Support', '/pritters/support/')])
    body += f'''<section><div class="w prose" style="max-width:820px">
<div class="card"><h3>Email us</h3><p style="font-size:18px;color:var(--ink)"><a href="mailto:admin@timbukalso.com">admin@timbukalso.com</a></p><p>For a problem, include your iPhone model, iOS version and what happened. A screenshot helps a lot.</p></div>
<h2 style="margin-top:40px">Common questions</h2>{faq_html(qas)}
<p class="note">How-to questions are covered in the <a href="/pritters/guide/">guide</a>.</p>
</div></section>'''
    page('/pritters/support/', 'Pritters Support & Help', 'Get help with Pritters: Catch & Collect. Contact support, restore purchases, find more Bait Berries, open new areas and fix the Party Pool.',
         body, current='Support', jsonld=[faq_ld(qas)], crumbs=[('Pritters', '/pritters/'), ('Support', '/pritters/support/')])

# ---------------------------------------------------------------- press
def press():
    assets = [('/pritters/images/logo.png', 'Logo (PNG)'), ('/pritters/images/app-icon.png', 'App icon (PNG)'), ('/pritters/images/key-art.jpg', 'Key art (JPG)'),
              ('/pritters/press/images/pritters-banner.jpg', 'Banner (JPG)')]
    shots = [('swamp', 'Swamp'), ('lake', 'Frozen Lake'), ('geyser', 'Geyser Basin'), ('oasis', 'Desert Oasis'), ('map', 'Map'), ('license', 'Fishing License'), ('garden', 'Berry Garden'), ('collection', 'Collection'), ('trophies', 'Trophy room')]
    body = ph('Pritters Press Kit', 'Facts, descriptions, art and screenshots for writing about Pritters. All images may be used in coverage of the game.', bg='swamp', crumbs=[('Pritters', '/pritters/'), ('Press', '/pritters/press/')])
    body += f'''<section><div class="w prose" style="max-width:900px">
<h2>Fact sheet</h2>
<dl class="facts">
<dt>Game</dt><dd>Pritters: Catch &amp; Collect</dd><dt>Developer</dt><dd>Timbuk-Also LLC (independent, one-person studio)</dd>
<dt>Platform</dt><dd>iPhone (iOS)</dd><dt>Released</dt><dd>November 2026 (1.0); December 2026 (2.0: four new areas and 100 new Pritters)</dd>
<dt>Price</dt><dd>Free, with optional ads the player chooses to watch and optional in-app purchases</dd><dt>Genre</dt><dd>Cozy fishing and creature collecting</dd>
<dt>App Store</dt><dd><a href="{APP}">apps.apple.com/app/id6822543541</a></dd><dt>Contact</dt><dd><a href="mailto:admin@timbukalso.com">admin@timbukalso.com</a></dd>
</dl>
<h2>About the game</h2>
<p><b>Short:</b> Pritters is a cozy fishing and collecting game for iPhone. Time your cast, catch odd little critters called Pritters, and fill your trophy room.</p>
<p><b>Long:</b> You've just moved to Fanwart Village, where everybody fishes, but what they catch aren't fish. They're Pritters: 120 strange, lovable critters living across five waters, from a quiet pond to a frozen lake up north. Every cast is a quick timing game, and the better your cast, the rarer your catch. Raise your Fisher Rank to open new waters, unlock each Pritter's Underworld and Auroral forms, win trophies carved by Elder Harry, and drop by the Party Pool for regular events. No accounts, and it plays offline.</p>
<h2>Features</h2>
<ul class="tips">
<li>120 Pritters across five areas, each with Underworld and Auroral forms: 360 to collect</li>
<li>A skill-based cast with a different bar shape in every area</li>
<li>Fisher Rank and a Fishing License, with titles and berry rewards</li>
<li>Party Pool events: Pritter Days, New Pritter Sundays, holiday weeks and catch-up Thursdays</li>
<li>Four mini games and a Berry Garden for free bait</li>
<li>Wood, stone and gold trophies for every Pritter, and an endgame with two Guardians</li>
</ul>
<h2>Logos &amp; art</h2>
<div class="g4">{''.join(f'<a class="card" style="text-align:center;text-decoration:none;color:var(--ink)" href="{u}"><img src="{u}" alt="" style="height:110px;width:100%;object-fit:contain" loading="lazy"><b style="display:block;margin-top:8px">{t}</b></a>' for u, t in assets)}</div>
<h2>Screenshots</h2><p>Tap a screenshot to open it full size.</p>
<div class="shots">{''.join(f'<figure><a href="/pritters/press/images/2-{s}.jpg"><img src="/pritters/img/shots/{s}.webp" alt="{E(cap)}" loading="lazy" width="230"></a><figcaption>{E(cap)}</figcaption></figure>' for s, cap in shots)}</div>
</div></section>'''
    page('/pritters/press/', 'Pritters Press Kit', 'Press kit for Pritters: Catch & Collect: fact sheet, game descriptions, features, logos, key art and 2.0 screenshots.', body,
         crumbs=[('Pritters', '/pritters/'), ('Press', '/pritters/press/')])

def privacy(legal_html):
    body = ph('Pritters Privacy Policy', 'What Pritters collects, what stays on your iPhone, and your choices.', bg='village', crumbs=[('Pritters', '/pritters/'), ('Privacy', '/pritters/privacy/')])
    body += f'<section><div class="w prose legal" style="max-width:820px">{legal_html}</div></section>'
    page('/pritters/privacy/', 'Pritters Privacy Policy', 'The privacy policy for Pritters: Catch & Collect by Timbuk-Also LLC.', body, crumbs=[('Pritters', '/pritters/'), ('Privacy', '/pritters/privacy/')])

def sitemap_and_llms():
    extra = ['/', '/dos/', '/dos/privacy/']
    urls = extra + SITEMAP
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm)
    lines = [
        '# Timbuk-Also LLC', '',
        '> Timbuk-Also LLC is a one-person independent studio that makes mobile games. Its main game is Pritters: Catch & Collect, a free cozy fishing and creature-collecting game for iPhone.', '',
        '- Studio home: https://timbukalso.com/', '',
        '## Pritters: Catch & Collect', '',
        '- Platform: iPhone (iOS). Price: free, with optional ads the player chooses to watch and optional in-app purchases (Golden Lure, Event Lure, Tackle Boxes).',
        f'- App Store: {APP}',
        '- Current version: 2.0 (December 2026).',
        '- What it is: You move to Fanwart Village, where everybody fishes for Pritters, odd little water critters. Each cast is a short timing game: stop a sliding marker in three targets. Landing more targets gives better odds at rarer Pritters (Common, Uncommon, Rare, Epic, Legendary).',
        '- Pritters: 120 in five areas. Fanwart Ponds has 20 (open from the start). Swamp (Fisher Rank 8), Geyser Basin (Rank 16), Desert Oasis (Rank 24) and Frozen Lake (Rank 32) have 25 each. Newer areas earn 1.5x, 2x, 2.5x and 3x Fisher Rank points.',
        '- Secret forms: every Pritter has an Underworld and an Auroral form (360 forms in all). They start appearing after you catch every base Pritter in that area.',
        '- Bait: each cast costs a Bait Berry. Free sources: four mini games (Berry Match, Basket Catch, Image Shuffle, Memory Match), the Berry Garden (3 bushes, 1 berry each every 2 hours), Fisher Rank rewards, finishing areas and Party Pool prizes.',
        '- Trophies: wood, stone and gold for catching 15, 25 and 35 of a Pritter.',
        '- Events: the Party Pool hosts Pritter Days (every third Tuesday), New Pritter Sundays (first Sunday of each month), holiday weeks and catch-up Thursdays. Event forms bite about 1 in 150 casts, or for sure with an Event Lure. Launch Party (Sareva, Elder Harry\'s horse) runs through January 1, 2027.',
        '- Endgame: catch every Auroral or every Underworld form (120) to call one of two Guardians. Fisher Rank 60, 80 and 85+ make capture attempts easier.',
        '- No account. Progress saves on the device. Plays offline except the Party Pool, ads and purchases.', '',
        '## Pages', '',
        '- Home: https://timbukalso.com/pritters/',
        '- Complete guide (casting odds, bait, power-ups, rank, forms, trophies, lures, events, Guardians): https://timbukalso.com/pritters/guide/',
        '- Hints and tips most players miss: https://timbukalso.com/pritters/tips/',
        '- The five areas and when they open: https://timbukalso.com/pritters/areas/',
        '- All 120 Pritters by area and rarity (each has its own page at /pritters/<name>/): https://timbukalso.com/pritters/collection/',
        '- 2027 event schedule: https://timbukalso.com/pritters/events/',
        '- Support and FAQ: https://timbukalso.com/pritters/support/',
        '- Press kit: https://timbukalso.com/pritters/press/',
        '- Privacy policy: https://timbukalso.com/pritters/privacy/', '',
        '## DOS Horse Racing', '',
        '- A retro pixel-art horse racing game for iPhone and iPad: pick a horse and bet virtual currency on odds-weighted races that play out live. Simulated gambling only; no real money. Free on the App Store: https://apps.apple.com/us/app/dos-horse-racing/id6797715297. Not intended for players under 18.',
        '- Page: https://timbukalso.com/dos/', '',
        '## Contact', '', '- admin@timbukalso.com', '']
    open(os.path.join(ROOT, 'llms.txt'), 'w').write('\n'.join(lines))

if __name__ == '__main__':
    legal = open(os.path.join(ROOT, '_build', 'privacy-body.html')).read()
    home(); areas(); collection(); pritter_pages(); guide(); tips(); events(); support(); press(); privacy(legal)
    sitemap_and_llms()
    print(len(SITEMAP), 'pages')

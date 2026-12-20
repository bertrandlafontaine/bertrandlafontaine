#!/usr/bin/env python3
"""Bouwt de site van Bertrand Lafontaine als statische HTML.

Inhoud: _bron/inhoud.json (films, filmografie, schrijfwerk, moderatie, nieuws) + de vaste teksten hieronder.
Beelden en loops: worden uit Input/ verkleind naar assets/ (enkel als ze nog ontbreken). Loops vragen ffmpeg.

    python3 _bron/build.py
"""
import html
import json
import os
import subprocess
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT = os.path.join(ROOT, 'Input')
DATA = json.load(open(os.path.join(ROOT, '_bron', 'inhoud.json'), encoding='utf-8'))

E = html.escape
NIEUW_VENSTER = ' target="_blank" rel="noopener"'
HUIDIG = ' aria-current="page"'
NAAM = 'Bertrand Lafontaine'
ROL = 'Documentairemaker, schrijver en moderator'
BASIS = 'https://bertrandlafontaine.be/'


# ---------------------------------------------------------------- beelden

def _bronbestanden():
    """Map NFC-pad (relatief t.o.v. Input) -> echt pad. macOS bewaart namen in NFD."""
    m = {}
    for d, _, files in os.walk(INPUT):
        for f in files:
            echt = os.path.join(d, f)
            rel = unicodedata.normalize('NFC', os.path.relpath(echt, INPUT))
            m[rel] = echt
    return m

BRON = _bronbestanden() if os.path.isdir(INPUT) else {}


def beeld(bron, doel, maat, kwaliteit=74):
    """Verklein bron (pad in Input/) naar assets/beeld/<doel>.jpg en geef het publieke pad terug."""
    rel = f'assets/beeld/{doel}.jpg'
    uit = os.path.join(ROOT, rel)
    if not os.path.exists(uit):
        echt = BRON.get(unicodedata.normalize('NFC', bron))
        if not echt:
            raise SystemExit(f'Beeld niet gevonden in Input/: {bron}')
        os.makedirs(os.path.dirname(uit), exist_ok=True)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(kwaliteit),
                        '-Z', str(maat), echt, '--out', uit], check=True, capture_output=True)
    return rel


def loop(bron, slug):
    """Maak een lichte, stille webversie van een videoloop, plus het eerste beeld als poster."""
    vid, poster = f'assets/video/{slug}.mp4', f'assets/beeld/loop/{slug}.jpg'
    for rel, opties in ((vid, ['-an', '-vf', 'scale=1600:-2', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow',
                              '-pix_fmt', 'yuv420p', '-movflags', '+faststart']),
                        (poster, ['-frames:v', '1', '-vf', 'scale=1600:-2', '-q:v', '4'])):
        uit = os.path.join(ROOT, rel)
        if not os.path.exists(uit):
            os.makedirs(os.path.dirname(uit), exist_ok=True)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', BRON[unicodedata.normalize('NFC', bron)], *opties, uit], check=True)
    return {'src': vid, 'poster': poster}


# ---------------------------------------------------------------- vaste inhoud (uit masterbriefing v16)

NAV = [('Documentaire', 'documentaire/'), ('Schrijfwerk', 'schrijfwerk/'), ('Moderatie', 'moderatie/'),
       ('Nieuws', 'nieuws/'), ('Over', 'over/'), ('Contact', 'contact/')]

# Volgorde van de elf loops op de homepage
HOMELOOPS = ['de-canvasconnectie', 'francis-alys', 'future-fusion', 'heilige-huisjes', 'houses-for-the-common-good',
             'leven-in-een-ballon', 'exploring-nu-architectuuratelier', 'ark', 'ontwerpen-aan-onze-toekomst',
             'rene-heyvaert', 'walter-leblanc']

# Schudt de loops bij elk bezoek, vóór de eerste video laadt; nooit twee keer na elkaar met dezelfde film beginnen
SCHUD = """(function () {
  var home = document.querySelector('.loops'), rij = JSON.parse(home.dataset.loops), vorige, i, j, x;
  for (i = rij.length - 1; i > 0; i--) { j = Math.floor(Math.random() * (i + 1)); x = rij[i]; rij[i] = rij[j]; rij[j] = x; }
  try { vorige = sessionStorage.getItem('eersteloop'); } catch (e) {}
  if (rij[0].src === vorige) rij.push(rij.shift());
  try { sessionStorage.setItem('eersteloop', rij[0].src); } catch (e) {}
  home.dataset.loops = JSON.stringify(rij);
  var video = home.querySelector('video'), titel = home.querySelector('.loop-titel');
  video.poster = rij[0].poster; video.src = rij[0].src;
  titel.querySelector('em').textContent = rij[0].naam;
  titel.querySelector('.loop-jaar').textContent = ' (' + rij[0].jaar + ')';
  titel.href = rij[0].href;
})();"""

OVER = [
    '‘Life is what happens to you while you’re busy making other plans’, zong John Lennon in 1980. Mijn eigen plannen als kind van de jaren tachtig tekenden zich kristalhelder af tegen een strakblauwe hemel: als kapitein van een kolossaal vrachtschip zou ik de zeven wereldzeeën bevaren, klievend door de golven van het ene avontuur naar het andere.',
    'Gaandeweg wijzigde ik mijn koers. Als nieuwslezer op televisie zou ik miljoenen huishoudens tegelijk toespreken en hen in bevattelijke woorden en met een onberispelijke uitspraak wegwijs maken in de kronkels van de wereldpolitiek.',
    'Kapitein Haddock en Bavo Claes. Draaide dat even anders uit. Alhoewel…',
    'Mijn werk als <a href="documentaire/">documentairemaker</a>, <a href="schrijfwerk/">schrijver</a> en <a href="moderatie/">moderator</a> voert me steeds weer naar onvermoede bestemmingen. En ook mijn fascinatie voor de wereld in al haar complexiteit is gebleven, net als het verlangen om die wereld een beetje leesbaarder te maken.',
]
CONTACT = 'De mooiste projecten beginnen vaak met een fijn eerste gesprek. Heb je een idee dat je graag eens aftoetst, een verhaal dat je wilt delen, een voorstel voor een samenwerking of gewoon een vraag? Ik maak graag tijd voor een kennismaking.'
MAIL = 'info@bertrandlafontaine.be'
TEL = '+32 497 46 63 21'
LINKEDIN = 'https://www.linkedin.com/in/bertrand-lafontaine-a811a6243/'

# Concept: feitelijke beschrijving van wat de site nu doet. Nog na te lezen door Bertrand.
PRIVACY = [
    'Deze website gebruikt zelf geen statistieken of contactformulier.',
    'Op de homepage is een videospeler van Vimeo ingebed. Zodra de speler laadt, kan Vimeo technische gegevens, zoals je IP-adres, ontvangen. De speler is ingesteld met de privacyoptie Do Not Track. Voor de verwerking door Vimeo geldt het privacybeleid van Vimeo.',
    'De site wordt gehost bij GitHub Pages en laadt een lettertype via Google Fonts. Daarbij ontvangen GitHub en Google technische gegevens, zoals je IP-adres.',
    'Links naar andere websites, zoals VRT MAX, Vimeo en LinkedIn, vallen onder het privacybeleid van die websites.',
    'Als je mailt of belt, worden je gegevens enkel gebruikt om je te antwoorden.',
]


# ---------------------------------------------------------------- data voorbereiden

FG = DATA['filmografie']
TEKST = DATA['tekst']
LIJST = DATA['schrijfwerk']
MODERATIE = DATA['moderatie']
NIEUWS = DATA['nieuws']
_films = {f['slug']: f for f in DATA['film_uitgelicht']}
# Uitgelichte films in de volgorde van de filmografie, projecten in die van de schrijflijst
FILMS = [_films[x['slug']] for x in FG if x['slug']]
_teksten = {t['slug']: t for t in TEKST}
TEKST = [_teksten[x['slug']] for x in LIJST if x['slug']]

for f in FILMS:
    f['loop'] = loop(f['loop'], f['slug']) if f.get('loop') else None
    f['img'] = f['loop']['poster'] if f['loop'] else beeld(f['beeld'], f'documentaire/{f["slug"]}', 2000)
for x in FG:
    x['img'] = beeld(x['beeld'], f'documentaire/lijst/{x["nr"]:02d}', 800)
for t in TEKST:
    t['img'] = beeld(t['header'], f'schrijfwerk/{t["slug"]}', 2000)
    t['extra'] = [(beeld(b, f'schrijfwerk/{t["slug"]}-extra-{i + 1}', 1400), c, 'cover' in b.lower()) for i, (b, c) in enumerate(t['extra'])]
for x in LIJST:
    x['img'] = beeld(x['beeld'], f'schrijfwerk/lijst/{x["nr"]:02d}', 800)
for i, m in enumerate(MODERATIE):
    m['img'] = beeld(m['beeld'], f'moderatie/{i + 1:02d}', 1280)
CONTACTBEELD = beeld('update-16-12-26/Contact/contact.png', 'contact', 2000)


# ---------------------------------------------------------------- hulpfuncties

def ext(url):
    return url.startswith('http')


def link(url, tekst, r, cls=''):
    if ext(url):
        return f'<a class="{cls} extern" href="{E(url)}"{NIEUW_VENSTER}>{E(tekst)}</a>'
    return f'<a class="{cls}" href="{r}{url}">{E(tekst)}</a>'


def navlinks(r, actief=''):
    return ''.join(
        f'<a href="{(r or "./") if u[0] == "#" else r}{u}"{HUIDIG if actief == n else ""}>{n}</a>' for n, u in NAV)


def contactlinks():
    return (f'<a href="mailto:{MAIL}">{MAIL}</a><a href="tel:{TEL.replace(" ", "")}">{TEL}</a>'
            f'<a class="extern" href="{LINKEDIN}"{NIEUW_VENSTER}>LinkedIn</a>')


def lopende_tekst(tekst):
    """Escape tekst, met enkel expliciet gemarkeerde werktitels in cursief."""
    return E(tekst).replace('&lt;em&gt;', '<em>').replace('&lt;/em&gt;', '</em>')


def gelinkte_tekst(tekst, links):
    """Voeg expliciet opgegeven externe links toe aan reeds ge-escapete tekst."""
    for label, url in links.items():
        tekst = tekst.replace(E(label), f'<a href="{E(url)}"{NIEUW_VENSTER}>{E(label)}</a>')
    return tekst


def kort(tekst, n=170):
    tekst = tekst.replace('<em>', '').replace('</em>', '')
    return tekst if len(tekst) <= n else tekst[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def pagina(pad, titel, body, actief='', beschrijving=ROL + '. Films, teksten en gesprekken over kunst, vormgeving en architectuur.', ogbeeld=None):
    r = '../' * pad.count('/')
    volledig = f'{titel} · {NAAM}' if titel != NAAM else f'{NAAM} · {ROL}'
    og = f'<meta property="og:image" content="{BASIS}{ogbeeld}">\n' if ogbeeld else ''
    w = f'{r}assets/woordmerk/'
    klasse = {'': 'home', 'over/': 'overpagina', 'contact/': 'contact'}.get(pad, '')
    doc = f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(volledig)}</title>
<meta name="description" content="{E(beschrijving)}">
<meta property="og:title" content="{E(volledig)}">
<meta property="og:description" content="{E(beschrijving)}">
<meta property="og:url" content="{BASIS}{pad}">
{og}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400..600&display=swap">
<link rel="stylesheet" href="{r}assets/site.css">
</head>
<body class="{klasse}">
<a class="skip" href="#inhoud">Naar de inhoud</a>
<header class="kop">
  <a class="woordmerk" href="{r or './'}"><img src="{w}naam.svg" alt="{NAAM}" width="868" height="88"><img class="marker" src="{w}kop-marker.svg" alt=""><img class="streep" src="{w}kop-streep.svg" alt=""></a>
  <button class="menuknop" type="button" aria-expanded="false" aria-controls="menu"><span class="sr">Menu</span><i></i></button>
  <nav id="menu" aria-label="Hoofdmenu">{navlinks(r, actief)}</nav>
</header>
<main id="inhoud">
{body}
</main>
<footer class="voet">
  <div class="wrap voet-raster">
    <a class="afvink" href="{r or './'}" aria-label="{NAAM}, naar de homepage"><img class="marker" src="{w}afvink-marker.svg" alt=""><img src="{w}afvink-naam.svg" alt=""><img class="streep" src="{w}afvink-streep.svg" alt=""><img class="ok" src="{w}afvink-ok.svg" alt=""></a>
    <nav aria-label="Voetmenu">{navlinks(r)}</nav>
    <div class="voet-contact">{contactlinks()}</div>
    <div class="onder"><span>© 2026 {NAAM}</span><a href="{r}privacy/">Privacy</a></div>
  </div>
</footer>
<script src="{r}assets/site.js"></script>
</body>
</html>
'''
    uit = os.path.join(ROOT, pad, 'index.html')
    os.makedirs(os.path.dirname(uit), exist_ok=True)
    open(uit, 'w', encoding='utf-8').write(doc)


def paginakop(titel):
    return f'<header class="wrap paginakop"><h1>{E(titel)}</h1></header>'


def lijstrij(x, r, map_, meta):
    """Uitgelicht werk linkt als hele rij; extern werk enkel via de pijl."""
    metadata = E(meta)
    inner = (f'<div class="still"><img src="{r}{x["img"]}" alt="" loading="lazy" width="800" height="450"></div>'
             f'<div class="rij-tekst"><h2>{E(x["titel"])}</h2><span class="meta"><b>{E(x["jaar"])}</b> · {metadata}</span><p>{lopende_tekst(x["tekst"])}</p></div>')
    if x['slug']:
        return f'<li><a class="rij eigen" href="{r}{map_}/{x["slug"]}/">{inner}<span class="pijl" aria-hidden="true">→</span></a></li>'
    if x['link']:
        return (f'<li><div class="rij">{inner}<a class="pijl" href="{E(x["link"])}"{NIEUW_VENSTER} '
                f'aria-label="{E(x["titel"] + " (externe link)")}">↗</a></div></li>')
    return f'<li><div class="rij">{inner}</div></li>'


def nieuwsitem(n, r):
    j, m, d = n['datum'].split('-')
    info = f'<p class="info">{E(n["info"])}</p>' if n['info'] else ''
    links = ''.join(link(u, t, r, 'verder') for t, u in n['links'])
    return (f'<details name="nieuws"><summary><time datetime="{n["datum"]}">{d}.{m}.{j}</time><h3>{E(n["titel"])}</h3></summary>'
            f'<div class="bericht"><p>{lopende_tekst(n["tekst"])}</p>{info}<div class="links">{links}</div></div></details>')


PAUZE = '<button class="pauze" type="button" hidden>Pauzeer</button>'


def buren(items, i, r, map_, label, titel):
    v, n = items[i - 1], items[(i + 1) % len(items)]
    return f'''<nav class="wrap buren" aria-label="{label}">
    <a href="{r}{map_}/{v['slug']}/"><span class="meta">← Vorige</span><span class="t">{E(v[titel])}</span></a>
    <a href="{r}{map_}/{n['slug']}/"><span class="meta">Volgende →</span><span class="t">{E(n[titel])}</span></a>
  </nav>'''


# ---------------------------------------------------------------- pagina's

def home():
    loops = [{**_films[s]['loop'], 'titel': f'{_films[s]["kort"]} ({_films[s]["jaar"]})', 'naam': _films[s]['kort'], 'jaar': _films[s]['jaar'], 'href': f'documentaire/{s}/'} for s in HOMELOOPS]
    een = loops[0]
    body = f'''
<h1 class="sr">{NAAM}, {ROL[0].lower() + ROL[1:]}</h1>
<section class="loops" data-loops="{E(json.dumps(loops, ensure_ascii=False))}" aria-label="Stille fragmenten uit de documentaires">
  <div class="doek"><video class="aan" autoplay muted loop playsinline></video><noscript><video class="aan" autoplay muted loop playsinline src="{een['src']}" poster="{een['poster']}"></video></noscript></div>
  <div class="wrap onderschrift"><a class="loop-titel" href="{een['href']}"><span class="loop-naam">{E(een['naam'])}</span><span class="loop-jaar"> ({E(een['jaar'])})</span></a>{PAUZE}</div>
</section>
<script>{SCHUD}</script>
<section class="wrap sectie" id="welkom"><h2>Welkom! Zet u…</h2><div class="lopend groot"><p>… en kijk gerust wat rond. Scroll, swipe en klik je een weg door vijfentwintig jaar bedenken, schrijven, researchen, interviewen, regisseren, puzzelen en redigeren. Beschouw het als een kleine re-enactment van een parcours waarbij de ene ontmoeting naar de andere leidde, verhalen een onverwacht vervolg kregen en een ontdekking zelden een eindpunt was.</p></div></section>
<div class="rolkrant" id="rolkrant">
  <div class="rolkrant-venster">
    <div class="rolkrant-baan"><span class="rolkrant-tekst"><a href="schrijfwerk/attachment-plus/">Attachment+</a> • <a href="documentaire/#vormgevers">Vormgevers</a> • <a href="documentaire/de-canvasconnectie/">De Canvasconnectie</a> • <a href="documentaire/#hopen-op-de-goden">Hopen op de goden</a> • <a href="documentaire/#de-stad-van-morgen" title="Terzake: De Stad van Morgen">Terzake</a> • <a href="documentaire/rene-heyvaert/">René Heyvaert</a> • <a href="documentaire/#20-jaar-smak">20 jaar S.M.A.K.</a> • <a href="documentaire/marcel-broodthaers/">Marcel Broodthaers</a> • <a href="documentaire/luc-deleu/">Luc Deleu &amp; T.O.P. Office</a> • <a href="documentaire/#popart">Popart: van Warhol tot Panamarenko</a> • <a href="documentaire/francis-alys/">Francis Alÿs</a> • <a href="documentaire/leven-in-een-ballon/">Leven in een ballon</a> • <a href="schrijfwerk/woonstudie-gent/">Woonstudie Gent</a> • <a href="documentaire/exploring-nu-architectuuratelier/">NU architectuuratelier</a> • <a href="documentaire/ark/">ARK</a> • <a href="documentaire/walter-leblanc/">Walter Leblanc</a> • <a href="schrijfwerk/pionieren-met-wooncooperaties/">Pionieren met wooncoöperaties</a> • <a href="moderatie/#recast">RECAST</a> • <a href="schrijfwerk/makers-van-architectuurwijzer/">Makers van Architectuurwijzer</a> • <a href="documentaire/houses-for-the-common-good/">Houses for the Common Good</a> • <a href="documentaire/unlock-the-housing-stock/">Unlock the Housing Stock</a></span></div>
  </div>
  <button class="rolkrant-pauze" type="button" aria-label="Pauzeer rolkrant" hidden>Pauzeer</button>
</div>
<section class="wrap home-vimeo" id="home-vimeo" aria-labelledby="vimeo-kop">
  <div class="home-vimeo-inhoud">
    <h2 id="vimeo-kop">Bekijk een documentaire</h2>
    <div class="vimeo-keuze" role="group" aria-label="Kies een documentaire"><a href="https://vimeo.com/1228609931/f9269b1d17">Possible Futures</a><a href="https://vimeo.com/1228602003/7b2e28f6c0">ARK</a><a href="https://vimeo.com/858936081/17d1ecf2b2">A Gentle Pressure</a><a href="https://vimeo.com/307835769/954450f3cf">René Heyvaert</a><a href="https://vimeo.com/909955398/3e7c6cc71c">Walter Leblanc</a></div>
    <div class="vimeo-venster" hidden><iframe title="Documentaire op Vimeo" allow="autoplay; fullscreen; picture-in-picture; encrypted-media" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
    <div class="vimeo-bijschrift" hidden><span class="vimeo-naam" aria-live="polite"></span><a class="vimeo-op-site extern" href="https://vimeo.com/1228609931/f9269b1d17" target="_blank" rel="noopener">Bekijk op Vimeo</a></div>
  </div>
</section>
<section class="wrap sectie" id="samenwerkingen"><h2>Samenwerkingen en opdrachtgevers</h2><div class="lopend groot"><p>51N4E · Agentschap Wonen in Vlaanderen · Architectuurwijzer · bigtrees · Brugge 2002 · Cera · CIVA · CRIT. architects · Departement Omgeving · De Persgroep · KU Leuven · Lannoo · Louwers Mediagroep · NAV · Nederlandse Rijksoverheid · NU architectuuratelier · Orde van Architecten – Vlaamse Raad · Palindroom · RECAST · Stad Brugge · Stad Gent · Stad Leuven · Stedenbeleid · Team Vlaams Bouwmeester · VAi · VRT Canvas · VRT NWS · Walter &amp; Nicole Leblanc Foundation · WORKROOM</p></div></section>
'''
    pagina('', NAAM, body, ogbeeld=_films['ark']['img'])


def documentaire():
    r = '../'
    body = f'''{paginakop('Documentaire')}
<section class="wrap"><ul class="lijst">{''.join(lijstrij(x, r, 'documentaire', x['meta']) for x in FG)}</ul></section>'''
    pagina('documentaire/', 'Documentaire', body, 'Documentaire', 'Documentaires, reeksen en korte films over kunst, vormgeving en architectuur.', FILMS[0]['img'])


KIJK = {'Kijklink': 'Bekijk de film', 'Bekijklink': 'Bekijk de film', 'VRT MAX': 'Bekijk op VRT MAX', 'Teaser': 'Bekijk de teaser'}


def film_detail(i, f):
    r = '../../'
    syn = f['synopsis']
    if f['loop']:
        open_ = f'<div class="doek"><video autoplay muted loop playsinline src="{r}{f["loop"]["src"]}" poster="{r}{f["loop"]["poster"]}" aria-label="Stil fragment uit {E(f["titel"])}"></video></div>'
    else:
        open_ = f'<img class="volbreed" src="{r}{f["img"]}" alt="Still uit {E(f["titel"])}">'
    knoppen = ''
    for n, (k, u) in enumerate(sorted(f['links'], key=lambda l: l[0] not in KIJK)):
        t = 'Bekijk de films' if f['slug'] == 'houses-for-the-common-good' and k in KIJK else KIJK.get(k, k)
        knoppen += link(u, t, r, 'knop vol' if n == 0 and k in KIJK else 'knop')
    info = [('Jaar', f['jaar']), ('Duur', f['duur'])]
    if f.get('opdrachtgever'):
        info.append(('Opdrachtgever', f['opdrachtgever']))
    if f.get('alt_titel'):
        info.append(tuple(x.strip() for x in f['alt_titel'].split(':', 1)))
    tekst = ''.join(f'<p>{gelinkte_tekst(lopende_tekst(p), f.get("tekstlinks", {}))}</p>' for p in syn)
    if f.get('pers'):
        tekst += f'<figure class="citaat"><blockquote>“{E(f["pers"][0])}”</blockquote><figcaption>{E(f["pers"][1])}</figcaption></figure>'
    credits = list(f.get('credits', []))
    if f.get('beeldcredit'):
        credits.append(['Beeld', f['beeldcredit'].replace('Still ', '')])
    blokken = ''
    for kop, rijen in (('De vijf films', f.get('delen')), ('Credits', credits)):
        if rijen:
            blokken += f'<section class="blok"><h2>{kop}</h2><dl>' + ''.join(f'<dt>{E(k)}</dt><dd>{E(v)}</dd>' for k, v in rijen) + '</dl></section>'
    if f.get('vertoningen'):
        blokken += '<section class="blok"><h2>Vertoningen</h2><ul>' + ''.join(f'<li>{gelinkte_tekst(E(v), f.get("vertoningslinks", {}))}</li>' for v in f['vertoningen']) + '</ul></section>'
    if f.get('reviews'):
        blokken += '<section class="blok"><h2>Reviews</h2><ul>' + ''.join(f'<li>{link(u, t, r, "reviewlink")}</li>' for t, u in f['reviews']) + '</ul></section>'
    body = f'''<article>
  <div class="opening">{open_}{f'<div class="wrap onderschrift">{PAUZE}</div>' if f['loop'] else ''}</div>
  {projectkop(f['titel'], info, knoppen)}
  <div class="wrap projecttekst"><div class="lopend">{tekst}</div>{blokken}</div>
  {buren(FILMS, i, r, 'documentaire', 'Andere documentaires', 'kort')}
</article>'''
    pagina(f'documentaire/{f["slug"]}/', f['titel'], body, 'Documentaire', kort(syn[0]), f['img'])


def projectkop(titel, info, knoppen):
    dl = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in info)
    return f'<header class="wrap projectkop"><h1>{E(titel)}</h1><dl class="gegevens">{dl}</dl>{f'<div class="knoppen">{knoppen}</div>' if knoppen else ""}</header>'


def schrijfwerk():
    r = '../'
    body = f'''{paginakop('Schrijfwerk')}
<section class="wrap"><ul class="lijst">{''.join(lijstrij(x, r, 'schrijfwerk', x['medium']) for x in LIJST)}</ul></section>'''
    pagina('schrijfwerk/', 'Schrijfwerk', body, 'Schrijfwerk', 'Artikels, interviews, publicaties en tentoonstellingsteksten over kunst en architectuur.', TEKST[0]['img'])


def schrijf_detail(i, t):
    r = '../../'
    info = [('Soort', t['meta'].split(' · ')[0])] + [tuple(x) for x in t['info']]
    if not any(k in ('Jaar', 'Periode', 'Publicatie') for k, _ in info):
        info.append(('Periode', t['meta'].split(' · ')[-1]))
    info.sort(key=lambda item: item[0] not in ('Jaar', 'Periode', 'Publicatie'))
    knoppen = ''.join(link(u, k, r, 'knop vol' if n == 0 else 'knop') for n, (k, u) in enumerate(t['links']))
    extra = ''.join(
        f'<figure class="extra{" staand" if st else ""}"><img src="{r}{b}" alt="{"Cover" if st else E(c)}" loading="lazy">'
        f'{f"<figcaption>{E(c)}</figcaption>" if c else ""}</figure>' for b, c, st in t['extra'])
    body = f'''<article>
  <div class="opening"><img class="volbreed" src="{r}{t['img']}" alt=""></div>
  {projectkop(t['titel'], info, knoppen)}
  <div class="wrap projecttekst"><div class="lopend">{''.join(f'<p>{lopende_tekst(p)}</p>' for p in t['tekst'])}</div>{extra}</div>
  {buren(TEKST, i, r, 'schrijfwerk', 'Ander schrijfwerk', 'titel')}
</article>'''
    pagina(f'schrijfwerk/{t["slug"]}/', t['titel'], body, 'Schrijfwerk', kort(t['tekst'][0]), t['img'])


def moderatie():
    r = '../'
    stroken = ''.join(
        f'<article class="strook"><img src="{r}{m["img"]}" alt="" loading="lazy" width="1280" height="720">'
        f'<div><h2>{E(m["titel"])}</h2><span class="meta"><b>{E(m["jaar"])}</b> · {E(m["meta"])}</span><p>{lopende_tekst(m["tekst"])}</p>'
        f'{link(m["link"], "Beluister de podcast" if "podcast" in m["meta"].lower() else "Lees meer", r, "verder")}</div></article>' for m in MODERATIE)
    pagina('moderatie/', 'Moderatie', f'{paginakop("Moderatie")}<div class="wrap">{stroken}</div>', 'Moderatie',
           'Panelgesprekken en podcasts over architectuur, stedenbouw en ontwerp.', MODERATIE[0]['img'])


def nieuws():
    r = '../'
    groepen = ''
    for jaar in sorted({n['datum'][:4] for n in NIEUWS}, reverse=True):
        groepen += f'<section class="jaargroep"><h2>{jaar}</h2><div class="nieuwslijst">' + ''.join(nieuwsitem(n, r) for n in NIEUWS if n['datum'].startswith(jaar)) + '</div></section>'
    pagina('nieuws/', 'Nieuws', f'{paginakop("Nieuws")}<div class="wrap">{groepen}</div>', 'Nieuws', 'Premières, vertoningen, publicaties en gesprekken.')


def over():
    tekst = ''.join(f'<p>{p}</p>' for p in OVER).replace('href="documentaire/', 'href="../documentaire/').replace('href="schrijfwerk/', 'href="../schrijfwerk/').replace('href="moderatie/', 'href="../moderatie/')
    body = f'{paginakop("Over")}<section class="wrap sectie" id="over"><h2>Filmmaker,<br>schrijver,<br>moderator,<br>...</h2><div class="lopend groot">{tekst}</div></section>'
    pagina('over/', 'Over', body, 'Over', 'Over Bertrand Lafontaine, filmmaker, schrijver en moderator.')


def contact():
    body = f'''<img class="volbreed" src="../{CONTACTBEELD}" alt="Een lege zwarte stoel in een straat in Venetië" fetchpriority="high" width="1920" height="1080">
{paginakop("Contact")}
<div class="wrap contactpagina" id="contact"><div class="lopend groot"><p>{E(CONTACT)}</p><div class="contactlinks">{contactlinks()}</div></div></div>'''
    pagina('contact/', 'Contact', body, 'Contact', 'Neem contact op met Bertrand Lafontaine, filmmaker, schrijver en moderator.', CONTACTBEELD)


def privacy():
    pagina('privacy/', 'Privacy', f'{paginakop("Privacy")}<div class="wrap projecttekst"><div class="lopend">{"".join(f"<p>{E(p)}</p>" for p in PRIVACY)}</div></div>')


if __name__ == '__main__':
    home()
    documentaire()
    for i, f in enumerate(FILMS):
        film_detail(i, f)
    schrijfwerk()
    for i, t in enumerate(TEKST):
        schrijf_detail(i, t)
    moderatie()
    nieuws()
    over()
    contact()
    privacy()
    print(f'Klaar: {len(FG)} producties ({len(FILMS)} uitgelicht), {len(LIJST)} teksten ({len(TEKST)} uitgelicht), {len(MODERATIE)} moderaties, {len(NIEUWS)} nieuwsberichten.')

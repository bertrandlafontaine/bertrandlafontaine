# Bertrand Lafontaine

Website voor Bertrand Lafontaine: documentaires, schrijfwerk en moderatie over kunst, vormgeving en architectuur.

Online: https://bertrandlafontaine.be/

Prototype 2 volgt de masterbriefing v16 (inhoud) en Visuele identiteit en vormgeving v1.1 (vorm), beide van 16.12.2026.

## Opbouw

- `_bron/inhoud.json`: films, filmografie, schrijfwerk, moderatie en nieuws.
- `_bron/build.py`: maakt alle pagina's. Over, Contact en Privacy staan bovenaan dit script.
- `assets/`: stijl, script, woordmerk, verkleinde beelden en videoloops.
- `styleguide.html`: stijlgids v0.1 van het eerste prototype. Vervangen door de visuele briefing.
- `Input/`: bronmateriaal (Word, stills, video). Staat niet in git.

## Bouwen

```bash
python3 _bron/build.py
```

Beelden en loops worden enkel opnieuw gemaakt als ze nog niet in `assets/` staan. Verwijder een bestand daar om het opnieuw te laten maken. Voor de loops is ffmpeg nodig.

## Hosting

GitHub Pages serveert de branch `main` van github.com/bertrandlafontaine/bertrandlafontaine. Het bestand `CNAME` koppelt het domein. Domeinnaam, DNS en mailbox zitten bij Combell.

## Nieuws toevoegen

Zet een bericht bovenaan `nieuws` in `_bron/inhoud.json` (nieuwste eerst) en bouw opnieuw. De homepage toont altijd de drie recentste.

# Lidl Tilbud

- `index.html`: selve siden
- `tilbud.json`: alle varer fra denne og kommende aviser, én pr. linje
- `ikoner.js`: tegninger, som kun vises, hvis et foto ikke kan hentes

## Datoer
Hver vare har sin egen periode, så en del af en avis kan starte senere end resten:

    "fra": "2026-12-30", "til": "2026-12-31"

Siden finder selv ud af, om varen er aktiv, venter eller er udløbet. Udløbne varer skjules.

## Billeder
Fotoet er et udsnit af avissiden og hentes direkte fra Lidl, så det virker også for
varer uden link:

    "avis": "https://www.lidl.dk/l/da/tilbudsavis/<avisens navn>/view/flyer/page/",
    "side": 2, "foto": [6, 12, 50, 40]

Tallene er venstre, top, højre og bund i procent af avissiden.

## Kør projektet på egen computer
    python3 -m http.server 8000
og åbn http://localhost:8000

Uofficiel oversigt uden tilknytning til Lidl.

## Daglig opdatering
En planlagt opgave i Claude følger `OPDATERING.md`. `hent.py` henter siderne og hjælper med at finde
billedudsnit, og `tjek.py` stopper en ufuldstændig liste.

# Feiertagsdienste: Wer arbeitet an Heiligabend? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-feiertagsdienst-demo.streamlit.app/)**

Fall-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (`demos.html`). Eine Gruppe verteilt über mehrere Jahre die
Feiertagsdienste, zum Beispiel im ärztlichen Notdienst: 13 Feiertage, je zwei Personen. Die Demo vergleicht Los, Reihum-Liste und Punktekonto auf
denselben Ausfällen.

## Warum dieses Problem

„Wer hatte letztes Jahr Heiligabend?“ Eine Regel, die fair klingt, kann über Jahre ungleich sein: Das Los streut stark, und eine Reihum-Liste kann mit
dem Kalender im Gleichschritt laufen.

## Modell

- 13 Feiertage mit Gewicht: Heiligabend und Silvester 3 Punkte, 1. Weihnachtstag 2,5, Neujahr 2, Ostersonntag, Pfingstsonntag und 2. Weihnachtstag
  1,5, die übrigen 1. Zusammen 21 Punkte, mit zwei Personen 42 je Jahr.
- Jede Person fällt je Feiertag mit der eingestellten Wahrscheinlichkeit aus; mindestens zwei Personen bleiben immer verfügbar.
- Wünsche: jede Person arbeitet eine der Gruppen Ostern, Weihnachten, Jahreswechsel ungern (Faktor 2), eine andere macht ihr wenig aus (0,5).

## Methodik

- **Los:** je Feiertag zwei zufällige Verfügbare.
- **Reihum-Liste:** die nächste verfügbare Person der Liste, dann ans Ende; wer ausfällt, bleibt vorn.
- **Punktekonto:** schwerster Feiertag zuerst an das niedrigste Konto; denselben Feiertag nicht zwei Jahre hintereinander, außer es geht nicht anders.
  Mit Wunschgewicht κ ist der Schlüssel Konto + κ · Gewicht · (Faktor − 1).
- **Exakt (Vergleich):** ein Jahr als ganzzahliges Programm (HiGHS), kleinster Abstand der Konten, mit ehrlichem Status bei Zeitgrenze.

## Befunde (gemessen, keine Behauptungen)

„Abstand“ ist die Punktzahl der Person mit den meisten minus die mit den wenigsten.

**Die drei Regeln** (30 Personen, 5 Jahre, 1000 Gruppen):

| Ausfall | Abstand Los | Reihum | Konto | Heiligabend doppelt: Los | Reihum | Konto |
|---|---|---|---|---|---|---|
| 0 % | 14,5 | 5,0 | 1,5 | 0,53 | 0,00 | 0,00 |
| 20 % | 14,5 | 6,0 | 1,8 | 0,51 | 0,11 | 0,00 |
| 40 % | 14,5 | 6,7 | 2,0 | 0,52 | 0,58 | 0,00 |

„Heiligabend doppelt“: wie oft je Gruppe jemand Heiligabend zwei Jahre hintereinander hatte.

**Die Reihum-Falle** (kein Ausfall, 5 Jahre, 26 Plätze im Jahr):

| Personen | Abstand | Heiligabend doppelt |
|---|---|---|
| 13 | 12,5 | 8 |
| 26 | 10,0 | 8 |
| 30 | 5,0 | 0 |

Auch mit 25 und 27 Personen wiederholt sich Heiligabend (je 4-mal).

**Wünsche** (30 Personen, 5 Jahre, 20 % Ausfall, 200 Gruppen):

| Wunschgewicht | gefühlte Last (Summe) | Abstand |
|---|---|---|
| 0,0 | 237 | 1,8 |
| 0,5 | 145 | 2,2 |
| 1,0 | 139 | 2,3 |
| 2,0 | 136 | 2,8 |
| 5,0 | 133 | 3,6 |

Die Größe des Effekts folgt aus den gesetzten Faktoren und daraus, wie verschieden die Wünsche verteilt sind.

**Ausnutzen** (Wunschgewicht 1, 20 % Ausfall, 30 Personen, 5 Jahre, 600 Gruppen; eine Person meldet anders, alle anderen sind ehrlich; wahre gefühlte
Last dieser Person, kleiner ist besser für sie):

| Die Person meldet | wahre Last |
|---|---|
| ehrlich | 4,65 |
| alles ungeliebt außer dem, was wenig ausmacht | 3,40 |
| zwei Gruppen ungeliebt, die leichte ehrlich | 4,55 |
| Weihnachten ehrlich, alles andere ungeliebt | 5,11 |
| alles als ungeliebt | 5,97 |
| alles als normal | 7,06 |
| Weihnachten als etwas, das wenig ausmacht | 7,63 |

Die Regel mit Wünschen ist also ausnutzbar; bei Wunschgewicht 1 lohnt sich nicht jede Übertreibung. Der große Gewinn (3,40) setzt voraus, dass man
auch Tage außerhalb der drei Wunschgruppen (1. Mai, Himmelfahrt, Pfingsten, 3. Oktober) als ungeliebt melden darf. Unter den geprüften Meldungen, die
bei den drei Gruppen bleiben, ist „zwei Gruppen ungeliebt, die leichte ehrlich“ die günstigste; sie senkt die wahre Last nur von 4,65 auf 4,55.

## Ehrliche Grenzen

- Feiertagsgewichte und Wunschfaktoren sind gesetzt, nicht erhoben.
- Jede Person hat genau eine ungeliebte Feiertagsgruppe und eine, die ihr wenig ausmacht. Das begünstigt den Effekt der Wünsche.
- Die Gruppe bleibt gleich: niemand kommt neu dazu oder geht.
- Keine Ruhezeiten, Teilzeit, Qualifikationen oder Tausch untereinander; Ausfälle sind voneinander unabhängig, außer dass je Feiertag immer mindestens zwei Personen verfügbar bleiben.
- Der Abstand zwischen den meisten und den wenigsten Punkten ist nur ein Maß für Gerechtigkeit.
- Keine arbeitsrechtliche Aussage.

## Verifikation

- **Kern:** Handrechnung zu Reihum-Liste und Punktekonto, für das Los die Besetzungsprüfung; Randfälle (zwei Personen, fast niemand verfügbar,
  Reglerenden).
- **Orakel:** der exakte Löser gegen eine dynamische Programmierung über alle Kontostände kleiner Gruppen; Reihum-Liste und Punktekonto gegen
  unabhängig geschriebene zweite Fassungen.
- **Zahlen:** `tests/test_claims.py` rechnet jede Tabellenzahl neu.
- **Oberfläche:** AppTest (jeder Knopf, jeder Regler und das Seed-Feld an beiden Enden), Schnellstart, Verdikte, Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `ftd_scenario.py` | Gruppe: Verfügbarkeit und Wünsche |
| `ftd_rules.py` | Los, Reihum-Liste, Punktekonto, exakter Vergleich |
| `ftd_evaluation.py` | Kennzahlen, Verteilungen, Sätze der Kernfragen |
| `ftd_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `ftd_pdf_export.py` | Dienstplan als PDF |
| `ftd_constants.py`, `ftd_presets.py`, `ftd_layout.py` | Feiertage und Grenzen, Presets und Permalink, fester Kopf |
| `ftd_rng.py` | SplitMix64 (eigener Zufallsgenerator) |
| `tests/` | Tests |

## Bewusst nicht umgesetzt

Fluktuation, Tauschen untereinander, Mehrjahresplanung mit Vorauswissen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy, SciPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).

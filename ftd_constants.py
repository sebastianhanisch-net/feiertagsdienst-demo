"""Konstanten: Feiertage und Gewichte (Annahmen), Regler-Grenzen, Farben und Presets."""

# (Name, Gewicht in Punkten, Wunschgruppe). Die Gewichte sind gesetzt, nicht erhoben.
HOLIDAYS = (
    ("Karfreitag", 1.0, "Ostern"), ("Ostersonntag", 1.5, "Ostern"), ("Ostermontag", 1.0, "Ostern"), ("1. Mai", 1.0, ""),
    ("Himmelfahrt", 1.0, ""), ("Pfingstsonntag", 1.5, ""), ("Pfingstmontag", 1.0, ""), ("3. Oktober", 1.0, ""),
    ("Heiligabend", 3.0, "Weihnachten"), ("1. Weihnachtstag", 2.5, "Weihnachten"), ("2. Weihnachtstag", 1.5, "Weihnachten"),
    ("Silvester", 3.0, "Jahreswechsel"), ("Neujahr", 2.0, "Jahreswechsel"),
)
NAMES = tuple(h[0] for h in HOLIDAYS)
WEIGHTS = tuple(h[1] for h in HOLIDAYS)
WISH_GROUPS = ("Ostern", "Weihnachten", "Jahreswechsel")
XMAS_EVE = NAMES.index("Heiligabend")
PER_DAY = 2                      # Personen je Feiertag
DISLIKE, INDIFFERENT = 2.0, 0.5  # Faktor auf das Gewicht: ungeliebte Gruppe, Gruppe, die wenig ausmacht

N_MIN, N_MAX, DEFAULT_N = 13, 45, 30
YEARS_MIN, YEARS_MAX, DEFAULT_YEARS = 2, 10, 5
OUT_MIN, OUT_MAX, OUT_STEP, DEFAULT_OUT = 0, 50, 5, 20          # Ausfall in Prozent
KAPPAS = (0.0, 0.5, 1.0, 2.0, 5.0)
DEFAULT_KAPPA = 0.0
SEED_MAX, DEFAULT_SEED = 999999, 7
WORLDS = 50                      # Gruppen, über die die Verteilungen gehen
EXACT_TIME_LIMIT_S = 10.0

RULES = ("lottery", "rota", "account")
RULE_NAME = {"lottery": "Los", "rota": "Reihum-Liste", "account": "Punktekonto"}
RULE_COLOR = {"lottery": "#C8553D", "rota": "#B5892E", "account": "#2F6B65"}

_BASE = {"personen": DEFAULT_N, "jahre": DEFAULT_YEARS, "ausfall": DEFAULT_OUT, "kappa": DEFAULT_KAPPA, "seed": DEFAULT_SEED}
PRESETS = {
    "Praxisgemeinschaft (Voreinstellung)": dict(_BASE),
    "26 auf der Liste": dict(_BASE, personen=26, ausfall=0),
    "Mit Wünschen": dict(_BASE, kappa=1.0),
    "Viele Ausfälle": dict(_BASE, ausfall=40),
}
PRESET_HELP = {
    "Praxisgemeinschaft (Voreinstellung)": "30 Personen, 5 Jahre, je Feiertag fällt jede Person mit 20 % aus; Wünsche zählen nicht.",
    "26 auf der Liste": "Genau 26 Personen auf 26 Plätze im Jahr, niemand fällt aus: die Reihum-Falle.",
    "Mit Wünschen": "Wie die Voreinstellung, das Punktekonto berücksichtigt Wünsche mit Gewicht 1.",
    "Viele Ausfälle": "Jede Person fällt je Feiertag mit 40 % aus.",
}

# --- Annahmen (derselbe Text steht in der README, ein Test vergleicht) ----------------------------------------------------------------------
ASSUMPTIONS_MARKDOWN = """- Feiertagsgewichte und Wunschfaktoren sind gesetzt, nicht erhoben.
- Jede Person hat genau eine ungeliebte Feiertagsgruppe und eine, die ihr wenig ausmacht. Das begünstigt den Effekt der Wünsche.
- Die Gruppe bleibt gleich: niemand kommt neu dazu oder geht.
- Keine Ruhezeiten, Teilzeit, Qualifikationen oder Tausch untereinander; Ausfälle sind voneinander unabhängig, außer dass je Feiertag immer mindestens zwei Personen verfügbar bleiben.
- Der Abstand zwischen den meisten und den wenigsten Punkten ist nur ein Maß für Gerechtigkeit.
- Keine arbeitsrechtliche Aussage."""

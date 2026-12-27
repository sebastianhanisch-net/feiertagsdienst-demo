"""Kennzahlen, Verteilungen über viele Gruppen und die Sätze der drei Kernfragen."""

from dataclasses import dataclass

import numpy as np

import ftd_constants as C
import ftd_rules as R
from ftd_scenario import factors_of, make_world


@dataclass(frozen=True)
class Settings:
    persons: int = C.DEFAULT_N
    years: int = C.DEFAULT_YEARS
    outage: int = C.DEFAULT_OUT
    kappa: float = C.DEFAULT_KAPPA
    seed: int = C.DEFAULT_SEED


@dataclass(frozen=True)
class Stats:
    points: tuple      # Punkte je Person nach allen Jahren
    spread: float      # meiste minus wenigste
    repeats: int       # wie oft eine Person Heiligabend zwei Jahre hintereinander hatte
    felt: float        # Summe Gewicht · Wunschfaktor über alle Dienste


def stats(world, plan) -> Stats:
    points = (plan * R.W[None, :, None]).sum(axis=(0, 1))
    repeats = int((plan[1:, C.XMAS_EVE] & plan[:-1, C.XMAS_EVE]).sum())
    felt = float((plan * (R.W[:, None] * world.factor)[None]).sum())
    return Stats(tuple(float(x) for x in points), float(points.max() - points.min()), repeats, felt)


def run(settings: Settings):
    """Eine Gruppe: Welt, Pläne und Kennzahlen aller drei Regeln."""
    world = make_world(settings.persons, settings.years, settings.outage, settings.seed)
    plans = {rule: R.plan_of(rule, world, settings.seed, settings.kappa) for rule in C.RULES}
    return world, plans, {rule: stats(world, plans[rule]) for rule in C.RULES}


def group_seed(seed: int, k: int) -> int:
    return seed * 1000 + k


def distribution(persons: int, years: int, outage: int, kappa: float, seed: int, worlds: int = C.WORLDS) -> dict:
    """Je Regel: Abstand und Heiligabend-Wiederholungen über `worlds` Gruppen mit denselben Einstellungen."""
    spread = {rule: [] for rule in C.RULES}
    repeats = {rule: [] for rule in C.RULES}
    for k in range(worlds):
        _, _, result = run(Settings(persons, years, outage, kappa, group_seed(seed, k)))
        for rule in C.RULES:
            spread[rule].append(result[rule].spread)
            repeats[rule].append(result[rule].repeats)
    return {rule: {"spread": tuple(spread[rule]), "mean_spread": float(np.mean(spread[rule])), "mean_repeats": float(np.mean(repeats[rule]))}
            for rule in C.RULES}


def rota_without_outage(years: int) -> dict:
    """Die Reihum-Liste ohne jeden Ausfall, je Gruppengröße: {Personen: (Abstand, Heiligabend-Wiederholungen)}. Ohne Zufall."""
    out = {}
    for persons in range(C.N_MIN, C.N_MAX + 1):
        world = make_world(persons, years, 0, 0)
        s = stats(world, R.rota(world))
        out[persons] = (s.spread, s.repeats)
    return out


def wish_curve(persons: int, years: int, outage: int, seed: int, worlds: int = C.WORLDS) -> list:
    """Punktekonto je Wunschgewicht: mittlere gefühlte Last und mittlerer Abstand über dieselben Gruppen."""
    groups = [make_world(persons, years, outage, group_seed(seed, k)) for k in range(worlds)]
    rows = []
    for kappa in C.KAPPAS:
        results = [stats(w, R.account(w, kappa)) for w in groups]
        rows.append({"kappa": kappa, "felt": float(np.mean([s.felt for s in results])), "spread": float(np.mean([s.spread for s in results]))})
    return rows


# --- Ausnutzen ------------------------------------------------------------------------------------------------------------------------------

def _with(reported, person, values):
    out = reported.copy()
    out[:, person] = values
    return out


def _weihnachten(true):
    return np.array([C.INDIFFERENT if g == "Weihnachten" else true[f] for f, (_, _, g) in enumerate(C.HOLIDAYS)])


def _two_disliked(true):
    """Im erlaubten Format bleiben: die leichte Gruppe ehrlich, beide anderen Gruppen ungeliebt, übrige Feiertage normal."""
    return np.array([C.INDIFFERENT if true[f] == C.INDIFFERENT else C.DISLIKE if g else 1.0 for f, (_, _, g) in enumerate(C.HOLIDAYS)])


def _all_but_xmas(true):
    return np.array([true[f] if g == "Weihnachten" else C.DISLIKE for f, (_, _, g) in enumerate(C.HOLIDAYS)])


STRATEGIES = (
    ("ehrlich", None),
    ("alles ungeliebt außer dem, was wenig ausmacht", lambda true: np.where(true == C.INDIFFERENT, C.INDIFFERENT, C.DISLIKE)),
    ("zwei Gruppen ungeliebt, die leichte ehrlich", _two_disliked),
    ("Weihnachten ehrlich, alles andere ungeliebt", _all_but_xmas),
    ("alles als ungeliebt", lambda true: np.full(len(C.HOLIDAYS), C.DISLIKE)),
    ("alles als normal", lambda true: np.ones(len(C.HOLIDAYS))),
    ("Weihnachten als etwas, das wenig ausmacht", _weihnachten),
)


def lying(worlds: int = 600, persons: int = 30, years: int = 5, outage: int = 20, kappa: float = 1.0, seed: int = 1) -> list:
    """Eine Person meldet andere Wünsche, als sie hat; gemessen wird ihre wahre gefühlte Last. Alle anderen sind ehrlich."""
    totals = [0.0] * len(STRATEGIES)
    for k in range(worlds):
        world = make_world(persons, years, outage, group_seed(seed, k))
        person = k % persons
        true = world.factor[:, person]
        for j, (_, strategy) in enumerate(STRATEGIES):
            reported = world.factor if strategy is None else _with(world.factor, person, strategy(true))
            plan = R.account(world, kappa, reported)
            totals[j] += float((plan[:, :, person] * (R.W * true)[None]).sum())
    return [(name, total / worlds) for (name, _), total in zip(STRATEGIES, totals)]


# Ergebnis von `lying()` mit den Standardwerten (600 Gruppen, 30 Personen, 5 Jahre, 20 % Ausfall, Wunschgewicht 1), per Test nachgerechnet.
LYING_TABLE = (
    ("ehrlich", 4.65),
    ("alles ungeliebt außer dem, was wenig ausmacht", 3.40),
    ("zwei Gruppen ungeliebt, die leichte ehrlich", 4.55),
    ("Weihnachten ehrlich, alles andere ungeliebt", 5.11),
    ("alles als ungeliebt", 5.97),
    ("alles als normal", 7.06),
    ("Weihnachten als etwas, das wenig ausmacht", 7.63),
)


# --- Sätze ----------------------------------------------------------------------------------------------------------------------------------

def num(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def verdict_rules(result: dict, dist: dict, settings: Settings):
    los, rota, konto = (dist[r]["mean_spread"] for r in C.RULES)
    order = sorted(C.RULES, key=lambda r: dist[r]["mean_spread"])
    text = (
        f"Nach {settings.years} Jahren liegen zwischen der Person mit den meisten und der mit den wenigsten Punkten im Mittel über {C.WORLDS} Gruppen: "
        f"Los **{num(los)}**, Reihum-Liste **{num(rota)}**, Punktekonto **{num(konto)}** Punkte. In der gezeigten Gruppe: "
        f"{num(result['lottery'].spread)}, {num(result['rota'].spread)} und {num(result['account'].spread)}."
    )
    best = order[0]
    shown = {rule: round(dist[rule]["mean_spread"], 1) for rule in C.RULES}     # verglichen wird, was angezeigt wird
    if shown[best] < shown["account"]:
        return "warning", text + f" Hier ist die Regel {C.RULE_NAME[best]} im Mittel gleichmäßiger als das Punktekonto."
    ties = [C.RULE_NAME[rule] for rule in C.RULES if rule != "account" and shown[rule] == shown["account"]]
    if ties:
        text += f" {' und '.join(ties)} ist hier im Mittel so gleichmäßig wie das Punktekonto."
    return "success", text


def verdict_rota(free_rota: dict, dist: dict, settings: Settings):
    spread, repeats = free_rota[settings.persons]
    slots = len(C.HOLIDAYS) * C.PER_DAY
    text = f"Ohne jeden Ausfall käme die Reihum-Liste bei {settings.persons} Personen und {slots} Plätzen im Jahr nach {settings.years} Jahren auf **{num(spread)}** Punkte Abstand"
    if repeats:
        step = "im Gleichschritt" if repeats >= C.PER_DAY * (settings.years - 1) else "fast im Gleichschritt"
        text += f", und {repeats} Mal hätte jemand Heiligabend zwei Jahre hintereinander: Die Liste läuft {step} mit dem Kalender."
        kind = "warning"
    else:
        text += ", ohne dass jemand Heiligabend zwei Jahre hintereinander hätte."
        kind = "info"
    if settings.outage:
        text += f" Mit {settings.outage} % Ausfall sind es im Mittel {num(dist['rota']['mean_spread'])} Punkte und {num(dist['rota']['mean_repeats'], 2)} solche Wiederholungen je Gruppe."
    return kind, text


def verdict_wishes(curve: list, kappa: float):
    base = curve[0]
    row = next(r for r in curve if r["kappa"] == kappa)
    if kappa == 0:
        best = min(curve, key=lambda r: r["felt"])
        saving = 100 * (base["felt"] - best["felt"]) / base["felt"]
        return "info", (
            f"Wünsche zählen gerade nicht. Würden sie zählen, sänke die gefühlte Last im Mittel um bis zu **{num(saving, 0)} %** (bei den wählbaren Gewichten), "
            f"und der Abstand stiege von {num(base['spread'])} auf {num(best['spread'])} Punkte (Wunschgewicht {num(best['kappa'])})."
        )
    saving = 100 * (base["felt"] - row["felt"]) / base["felt"]
    return "success", (
        f"Mit Wunschgewicht {num(kappa)} sinkt die gefühlte Last im Mittel um **{num(saving, 0)} %** gegenüber einem Konto ohne Wünsche; "
        f"der Abstand der Punkte ändert sich von {num(base['spread'])} auf {num(row['spread'])}."
    )

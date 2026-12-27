"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text und jede Art."""

import ftd_evaluation as ev


def stats(spread):
    return ev.Stats((0.0, spread), spread, 0, 0.0)


def dist(los, rota, konto, repeats=0.0):
    return {r: {"mean_spread": v, "mean_repeats": repeats, "spread": (v,)} for r, v in zip(("lottery", "rota", "account"), (los, rota, konto))}


def test_rules_sentence_names_all_six_values():
    result = {"lottery": stats(17.5), "rota": stats(5.5), "account": stats(1.5)}
    kind, text = ev.verdict_rules(result, dist(14.8, 6.0, 1.8), ev.Settings())
    assert kind == "success"
    for part in ("**14,8**", "**6,0**", "**1,8**", "17,5, 5,5 und 1,5", "Nach 5 Jahren", "50 Gruppen"):
        assert part in text
    kind, text = ev.verdict_rules(result, dist(14.8, 1.0, 1.8), ev.Settings())
    assert kind == "warning" and "Reihum-Liste im Mittel gleichmäßiger" in text


def test_rota_sentence_with_and_without_repeats_and_outage():
    trap = {30: (5.0, 0), 26: (10.0, 8)}
    kind, text = ev.verdict_rota(trap, dist(1, 6.0, 1, 0.16), ev.Settings(persons=26, outage=0))
    assert kind == "warning" and "**10,0**" in text and "8 Mal" in text and "Ausfall sind" not in text
    kind, text = ev.verdict_rota(trap, dist(1, 6.0, 1, 0.16), ev.Settings(persons=30, outage=20))
    assert kind == "info" and "**5,0**" in text and "Mit 20 % Ausfall" in text and "0,16" in text


def test_wish_sentence():
    curve = [{"kappa": 0.0, "felt": 200.0, "spread": 2.0}, {"kappa": 1.0, "felt": 120.0, "spread": 2.5},
             {"kappa": 5.0, "felt": 110.0, "spread": 4.0}]
    kind, text = ev.verdict_wishes(curve, 0.0)
    assert kind == "info" and "**45 %**" in text and "von 2,0 auf 4,0" in text and "Wunschgewicht 5,0" in text
    kind, text = ev.verdict_wishes(curve, 1.0)
    assert kind == "success" and "**40 %**" in text and "von 2,0 auf 2,5" in text


def test_tie_with_the_account_is_not_reported_as_a_lead():
    result = {"lottery": stats(17.5), "rota": stats(2.0), "account": stats(2.0)}
    kind, text = ev.verdict_rules(result, dist(14.0, 2.0, 2.0), ev.Settings())
    assert kind == "success" and "so gleichmäßig wie das Punktekonto" in text and "gleichmäßiger als" not in text
    kind, text = ev.verdict_rules(result, dist(14.0, 1.98, 2.04), ev.Settings())     # beide werden als 2,0 angezeigt
    assert kind == "success" and "gleichmäßiger als" not in text


def test_rota_sentence_says_almost_in_step_when_only_every_second_time():
    kind, text = ev.verdict_rota({25: (7.5, 4)}, dist(1, 6.0, 1), ev.Settings(persons=25, outage=0))
    assert kind == "warning" and "fast im Gleichschritt" in text
    kind, text = ev.verdict_rota({26: (10.0, 8)}, dist(1, 6.0, 1), ev.Settings(persons=26, outage=0))
    assert "läuft im Gleichschritt" in text

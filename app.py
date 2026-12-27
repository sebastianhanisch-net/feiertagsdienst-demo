"""Feiertagsdienste: Wer arbeitet an Heiligabend? - interaktive Fall-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ftd_constants as C
import ftd_evaluation as ev
import ftd_rules as R
from ftd_layout import dunkles_design, kopf_css
from ftd_pdf_export import build_pdf
from ftd_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from ftd_visualization import build_points, build_rota_trap, build_wishes

st.set_page_config(page_title="Feiertagsdienste – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=30)
def _run(settings):
    return ev.run(settings)


@st.cache_data(show_spinner="Rechne 50 Gruppen durch ...", max_entries=30)
def _distribution(settings):
    return ev.distribution(settings.persons, settings.years, settings.outage, settings.kappa, settings.seed)


@st.cache_data(show_spinner=False, max_entries=30)
def _free_rota(years):
    return ev.rota_without_outage(years)


@st.cache_data(show_spinner=False, max_entries=30)
def _wishes(persons, years, outage, seed):
    return ev.wish_curve(persons, years, outage, seed)


@st.cache_data(show_spinner=False, max_entries=30)
def _exact(settings, year):
    """Ein Jahr exakt, ausgehend vom Stand des Punktekontos (ohne Wünsche) davor."""
    world, _, _ = ev.run(settings)
    plan = R.account(world, 0.0)
    points = (plan[: year - 1] * R.W[None, :, None]).sum(axis=(0, 1))
    last = plan[year - 2] if year > 1 else plan[0] & False
    exact, proven = R.exact_year(points, world.free[year - 1], last)
    greedy = float((points + R.W @ plan[year - 1]).max() - (points + R.W @ plan[year - 1]).min())
    if exact is None:
        return greedy, None, False
    after = points + R.W @ exact
    return greedy, float(after.max() - after.min()), proven


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ftd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("📅 Feiertagsdienste: Wer arbeitet an Heiligabend?")
st.markdown(
    """
Eine Gruppe muss über Jahre die **Feiertagsdienste** verteilen, zum Beispiel im ärztlichen Notdienst: 13 Feiertage, je zwei Personen. Heiligabend
zählt mehr als der 1. Mai. Wie ungleich sind **Los** und **Reihum-Liste**, was leistet ein **Punktekonto**, und was passiert, wenn es **Wünsche**
berücksichtigt?

Weiter unten: drei **Kernfragen** und der Expander **🔧 Wie wir das erreichen – vollständiger Methodenvergleich**.
"""
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    persons = st.slider("Personen", *bounds("personen_slider"), key="personen_slider", help="So viele teilen sich die 26 Dienste im Jahr.")
    years = st.slider("Jahre", *bounds("jahre_slider"), key="jahre_slider")
    outage = st.slider("Ausfall je Feiertag (%)", *bounds("ausfall_slider"), step=C.OUT_STEP, key="ausfall_slider",
                       help="Wahrscheinlichkeit, dass eine Person an einem Feiertag nicht kann (Urlaub, krank).")
    kappa = st.select_slider("Gewicht der Wünsche", options=C.KAPPAS, key="kappa_slider", format_func=lambda k: ev.num(k, 1),
                             help="Wirkt nur auf das Punktekonto. 0: Wünsche zählen nicht.")
    seed = st.number_input("Zufalls-Seed der Gruppe", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Gruppe", width="stretch", on_click=randomize_seed)

sync_query_params({"personen_slider": int(persons), "jahre_slider": int(years), "ausfall_slider": int(outage), "kappa_slider": float(kappa),
                   "seed_input": int(seed)})

settings = ev.Settings(int(persons), int(years), int(outage), float(kappa), int(seed))
world, plans, result = _run(settings)
dist = _distribution(settings)
free_rota = _free_rota(settings.years)
curve = _wishes(settings.persons, settings.years, settings.outage, settings.seed)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
row1 = st.columns(2)
row1[0].metric("Abstand mit Punktekonto", f"{ev.num(result['account'].spread)} Punkte",
               delta=f"{result['account'].spread - result['rota'].spread:+.1f} gegen Reihum-Liste".replace(".", ","), delta_color="inverse")
row1[1].metric("Abstand mit Reihum-Liste", f"{ev.num(result['rota'].spread)} Punkte",
               delta=f"{result['rota'].spread - result['lottery'].spread:+.1f} gegen Los".replace(".", ","), delta_color="inverse")
row2 = st.columns(2)
row2[0].metric("Abstand mit Los", f"{ev.num(result['lottery'].spread)} Punkte")
row2[1].metric("Heiligabend zweimal in Folge (Konto)", str(result["account"].repeats))

# Die gewählte Person steht als Auswahl unter dem Diagramm, die Zahl begrenzen, wenn die Gruppe kleiner wird.
if st.session_state.get("person_box", 1) > settings.persons:
    st.session_state["person_box"] = 1
person = st.session_state.get("person_box", 1)
st.plotly_chart(build_points(result, person - 1), width="stretch", key="points_chart")
st.caption("Punkte je Person nach allen Jahren, je Regel. Gleiche Höhenachse; die gewählte Person ist kräftig gefärbt.")

person = st.selectbox("Dienste dieser Person zeigen", range(1, settings.persons + 1), key="person_box", format_func=lambda i: f"Person {i}")
wish_names = {C.DISLIKE: "arbeitet ungern", C.INDIFFERENT: "macht wenig aus"}
wishes = {g: wish_names.get(float(world.factor[f, person - 1]), "normal") for f, (_, _, g) in enumerate(C.HOLIDAYS) if g}
st.caption("Wünsche: " + ", ".join(f"{g}: {w}" for g, w in wishes.items()) + ".")
table = []
for y in range(settings.years):
    row = {"Jahr": y + 1}
    for rule in C.RULES:
        names = [C.NAMES[f] for f in range(len(C.HOLIDAYS)) if plans[rule][y, f, person - 1]]
        row[C.RULE_NAME[rule]] = ", ".join(names) or "–"
    table.append(row)
st.dataframe(table, hide_index=True, width="stretch")

rules_sentence = ev.verdict_rules(result, dist, settings)
rota_sentence = ev.verdict_rota(free_rota, dist, settings)
wish_sentence = ev.verdict_wishes(curve, settings.kappa)

if st.button("📄 PDF erstellen", key="pdf_make"):
    st.session_state["pdf"] = (settings, build_pdf(settings, plans["account"], [rules_sentence[1], rota_sentence[1], wish_sentence[1]]))
if st.session_state.get("pdf", (None, None))[0] == settings:
    st.download_button("⬇️ PDF herunterladen", data=st.session_state["pdf"][1], file_name="feiertagsdienste.pdf", mime="application/pdf")

# --- Kernfragen ----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage 1: Wie ungleich sind die drei Regeln?")
getattr(st, rules_sentence[0])(rules_sentence[1])

st.markdown("## ❓ Kernfrage 2: Wann geht die Reihum-Liste schief?")
getattr(st, rota_sentence[0])(rota_sentence[1])
st.plotly_chart(build_rota_trap(free_rota, settings.persons), width="stretch", key="rota_chart")
st.caption("Ohne jeden Ausfall, je Gruppengröße. Rot: jemand hat Heiligabend zwei Jahre hintereinander.")

st.markdown("## ❓ Kernfrage 3: Was bringen Wünsche, und lässt sich die Regel ausnutzen?")
getattr(st, wish_sentence[0])(wish_sentence[1])
st.plotly_chart(build_wishes(curve, settings.kappa), width="stretch", key="wish_chart")
st.caption(f"Punktekonto über {C.WORLDS} Gruppen mit den eingestellten Personen, Jahren und Ausfällen.")
st.markdown("**Ausnutzen:** Eine Person meldet andere Wünsche, als sie hat. Ihre **wahre** gefühlte Last über 5 Jahre (kleiner ist besser für sie):")
st.dataframe([{"Die Person meldet": name, "wahre Last": ev.num(value, 2)} for name, value in ev.LYING_TABLE], hide_index=True, width="stretch")
st.caption(
    "Feste Messung, unabhängig von den Reglern: 600 Gruppen, 30 Personen, 5 Jahre, 20 % Ausfall, Wunschgewicht 1; alle anderen sind ehrlich. "
    "„Alles ungeliebt“ schließt Tage außerhalb der drei Gruppen ein (1. Mai, Himmelfahrt, Pfingsten, 3. Oktober), die hier keine ehrliche Person ungern meldet: "
    "Der große Gewinn hängt daran."
)

st.markdown("---")

# --- Methodenvergleich ---------------------------------------------------------------------------------------------------------------------

with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
    tab_all, tab_rules, tab_exact = st.tabs(["Alle drei Regeln", "Punktekonto (schnell)", "🧮 Exakt (HiGHS)"])
    with tab_all:
        st.dataframe(
            [{
                "Regel": C.RULE_NAME[rule],
                "Abstand (diese Gruppe)": ev.num(result[rule].spread),
                f"Abstand (Mittel, {C.WORLDS} Gruppen)": ev.num(dist[rule]["mean_spread"]),
                "Heiligabend doppelt (Mittel)": ev.num(dist[rule]["mean_repeats"], 2),
                "gefühlte Last (diese Gruppe)": ev.num(result[rule].felt, 0),
            } for rule in C.RULES],
            hide_index=True, width="stretch",
        )
        st.caption("Los und Reihum-Liste kennen weder Punkte noch Wünsche.")
    with tab_rules:
        st.markdown(
            "Das **Punktekonto** vergibt in jedem Jahr die schwersten Feiertage zuerst an die Personen mit den wenigsten Punkten (mit Wünschen: "
            "mit dem kleinsten Schlüssel aus Konto und Wunsch). Wer einen Feiertag im Vorjahr hatte, kommt dafür erst wieder dran, wenn sonst keine zwei Personen können. Das ist eine gierige Regel, kein bewiesenes Optimum."
        )
    with tab_exact:
        st.markdown(
            "Für **ein Jahr** lässt sich der Abstand der Konten exakt minimieren, ausgehend vom Stand, den das Punktekonto (ohne Wünsche) bis dahin "
            f"erreicht hat; die Vorjahressperre gilt auch hier. Der Löser hat höchstens {C.EXACT_TIME_LIMIT_S:.0f} Sekunden."
        )
        year = st.selectbox("Jahr", range(1, settings.years + 1), key="year_box")
        if st.button("Exakt lösen", key="exact_start"):
            st.session_state["exact_done"] = (settings, year)
        if st.session_state.get("exact_done") == (settings, year):
            with st.spinner("HiGHS rechnet ..."):
                greedy, exact, proven = _exact(settings, year)
            if exact is None:
                st.warning("Der Löser hat im Zeitlimit keine Lösung gefunden; ob es besser geht als das Punktekonto, bleibt offen.")
            else:
                status = "bewiesen optimal" if proven else "die beste im Zeitlimit gefundene Lösung, nicht bewiesen"
                cols = st.columns(2)
                cols[0].metric("Abstand mit Punktekonto (ohne Wünsche)", f"{ev.num(greedy)} Punkte")
                cols[1].metric("Abstand exakt", f"{ev.num(exact)} Punkte")
                st.markdown(f"Die exakte Lösung für Jahr {year} ist {status}.")

with st.expander("Wie funktioniert diese Demo?"):
    st.markdown(
        """
1. Aus dem Zufalls-Seed entsteht eine Gruppe: wer an welchem Feiertag welchen Jahres nicht kann, und wer Ostern, Weihnachten oder den Jahreswechsel ungern arbeitet.
2. Jeder der 13 Feiertage braucht zwei Personen. Heiligabend und Silvester zählen 3 Punkte, der 1. Weihnachtstag 2,5, Neujahr 2, Ostersonntag, Pfingstsonntag und der 2. Weihnachtstag 1,5, die übrigen 1.
3. **Los:** zufällig unter den Verfügbaren. **Reihum-Liste:** die nächste verfügbare Person auf der Liste; wer ausfällt, bleibt vorn. **Punktekonto:** schwerster Feiertag zuerst an das niedrigste Konto.
4. Alle drei Regeln sehen dieselben Ausfälle.
"""
    )
    st.markdown("**🚧 Wo die Annahmen enden**")
    st.markdown(C.ASSUMPTIONS_MARKDOWN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown("Feiertag $f$ mit Gewicht $w_f$, Person $i$, Konto $k_i$ (Punkte der Vorjahre und dieses Jahres bis hier), Wunschfaktor $s_{fi} \\in \\{0{,}5,\\,1,\\,2\\}$, Wunschgewicht $\\kappa$.")
    st.markdown("**Punktekonto:** Feiertage nach $w_f$ absteigend; $f$ erhalten die zwei verfügbaren Personen mit dem kleinsten Schlüssel, wer $f$ im Vorjahr hatte, zuletzt:")
    st.latex(r"k_i + \kappa \, w_f \, (s_{fi} - 1)")
    st.markdown("**Exakt, ein Jahr:** $x_{fi} = 1$, wenn $i$ an $f$ arbeitet; gesperrt ($x_{fi} = 0$), wenn $i$ nicht verfügbar ist oder $f$ im Vorjahr hatte "
                "(die Vorjahressperre gilt nur, soweit sonst noch zwei Personen bleiben). Hier ist $k_i$ der Punktestand der Vorjahre.")
    st.latex(r"\begin{aligned} \min\quad & M - m \\ \text{u.d.N.}\quad & \textstyle\sum_i x_{fi} = 2 \\ & m \le k_i + \textstyle\sum_f w_f\, x_{fi} \le M \\ & x_{fi} \in \{0,1\} \end{aligned}")
    st.markdown("**Gefühlte Last:** Summe $w_f \\cdot s_{fi}$ über alle Dienste.")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)

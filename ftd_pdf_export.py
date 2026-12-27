"""PDF-Export: die Dienste einer Gruppe nach dem Punktekonto und die drei Kernsätze (fpdf2, nur Kernschriften)."""

from fpdf import FPDF

import ftd_constants as C


def _txt(s: str) -> str:
    """Kernschriften kennen kein Unicode-Sonderzeichen außerhalb von Latin-1; Markdown-Sterne entfernen."""
    return s.replace("**", "").replace("–", "-").replace("—", "-").replace("→", "->").replace("„", '"').replace("“", '"')


def _para(pdf, height, text):
    pdf.multi_cell(0, height, _txt(text), new_x="LMARGIN", new_y="NEXT")


def build_pdf(settings, plan, sentences: list) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    _para(pdf, 8, "Feiertagsdienste: Dienstplan nach dem Punktekonto")
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)
    _para(pdf, 5, f"{settings.persons} Personen, {settings.years} Jahre, je Feiertag {C.PER_DAY} Personen, Ausfall {settings.outage} %, "
                  f"Wunschgewicht {settings.kappa:g}, Zufalls-Seed {settings.seed}.")
    pdf.ln(2)
    for sentence in sentences:
        _para(pdf, 5, sentence)
        pdf.ln(1)
    for year in range(plan.shape[0]):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 10)
        _para(pdf, 5, f"Jahr {year + 1}")
        pdf.set_font("Helvetica", "", 9)
        for f, (name, _, _) in enumerate(C.HOLIDAYS):
            people = ", ".join(f"Person {i + 1}" for i in plan[year, f].nonzero()[0])
            _para(pdf, 4.5, f"{name}: {people}")
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    _para(pdf, 4, "Erfundene Gruppe; Gewichte, Ausfälle und Wünsche sind Annahmen. Kein Dienstplan für den echten Einsatz. Quelle: sebastianhanisch.net")
    return bytes(pdf.output())

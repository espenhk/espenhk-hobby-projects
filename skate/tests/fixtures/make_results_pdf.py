"""Regenerate results_1500m.pdf. Needs reportlab; not run in CI, the PDF is committed."""

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_1500m.pdf")
doc = SimpleDocTemplate(out, pagesize=landscape(A4), invariant=1)
data = [
    ["Rank", "Lane", "Name", "NOC", "Lap Time 1", "Lap Time 2", "Lap Time 3", "Lap Time 4", "Time"],
    ["1", "I", "Alice Example", "NOR", "25.10", "30.00", "31.00", "32.40", "1:58.50"],
    ["2", "O", "Bob Sample", "NED", "25.50", "30.50", "31.20", "32.80", "2:00.00"],
    ["", "I", "Carl Test", "SWE", "26.00", "", "", "", "DQ"],
]
table = Table(data)
table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
doc.build([Paragraph("THU 19 FEB 2026 Men 1500m", getSampleStyleSheet()["Normal"]), table])

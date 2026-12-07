"""Export saved itineraries to JSON, CSV and PDF."""
import csv
import json
from pathlib import Path
from datetime import datetime
from paths import EXPORT_DIR


def export_json(trip, stops):
    path = EXPORT_DIR / f"trip_{trip['id']}.json"
    payload = {"trip": dict(trip), "stops": [dict(s) for s in stops],
               "generated_at": datetime.now().isoformat(timespec="seconds"),
               "note": "Distance and time values are approximate straight-line estimates, not live road directions."}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def export_csv(trip, stops):
    path = EXPORT_DIR / f"trip_{trip['id']}.csv"
    fields = ["stop_order", "name", "city", "category", "address", "estimated_cost", "visit_minutes", "leg_distance_km", "leg_minutes"]
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for stop in stops:
            writer.writerow({key: stop[key] for key in fields})
    return path


def export_pdf(trip, stops):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except ImportError as exc:
        raise RuntimeError("PDF export requires ReportLab. Install it with: pip install reportlab") from exc
    path = EXPORT_DIR / f"trip_{trip['id']}.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TripTitle", parent=styles["Title"], textColor=colors.HexColor("#174A68"), alignment=0)
    story = [Paragraph("Travel Discovery & Route Planner", styles["Heading2"]), Paragraph(trip["title"], title_style),
             Paragraph(f"Travel date: {trip['travel_date'] or 'Not specified'} | Transport: {trip['transport']}", styles["Normal"]),
             Spacer(1, 8), Paragraph(f"Estimated route: {trip['total_distance_km']:.2f} km | Total planned time: {trip['total_minutes']} minutes", styles["Normal"]), Spacer(1, 12)]
    data = [["Stop", "Destination", "City", "Visit (min)", "Leg (km)", "Leg (min)"]]
    for s in stops:
        data.append([str(s["stop_order"]), s["name"], s["city"], str(s["visit_minutes"]), f"{s['leg_distance_km']:.2f}", str(s["leg_minutes"])])
    table = Table(data, colWidths=[12*mm, 55*mm, 32*mm, 22*mm, 20*mm, 20*mm], repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0),colors.HexColor("#174A68")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#CBD5E1")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F5F9")]),
                               ("FONTSIZE",(0,0),(-1,-1),8),("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),6)]))
    story.extend([table, Spacer(1, 12), Paragraph("Planning notes", styles["Heading3"]),
                  Paragraph("Distances are straight-line estimates calculated from destination coordinates. Travel times use assumed average speeds and do not include traffic, road conditions, transfers or waiting time. Confirm local opening hours and access before travelling.", styles["BodyText"])])
    doc.build(story)
    return path

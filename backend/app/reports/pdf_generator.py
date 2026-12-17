"""Clinical-grade bilingual (EN/FR) PDF Report Generator with longitudinal evolution & time-scaled vector charts."""

from __future__ import annotations

import io
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.reports.labels import (
    BODY_COMP_FIELDS,
    PANEL_ORDER,
    format_date_short,
    format_elapsed,
    format_num,
    label_marker,
    label_measurement,
    label_panel,
)

NAVY = colors.HexColor("#0F2342")
TEAL = colors.HexColor("#0D9488")
TEAL_LIGHT = colors.HexColor("#CCFBF1")
SLATE = colors.HexColor("#475569")
SLATE_DARK = colors.HexColor("#1E293B")
LIGHT_BG = colors.HexColor("#F8FAFC")
HEADER_BG = colors.HexColor("#EEF2F6")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FEF3C7")
REF_GREEN_BG = colors.HexColor("#DCFCE7")
REF_GREEN_LINE = colors.HexColor("#16A34A")
UP_COLOR = colors.HexColor("#0369A1")
DOWN_COLOR = colors.HexColor("#0D9488")

SECTION_TITLES: dict[str, dict[str, str]] = {
    "en": {
        "full": "PhysioTrack — Complete Longitudinal Physiological Report",
        "labs": "PhysioTrack — Laboratory Results & Longitudinal Evolution Report",
        "measurements": "PhysioTrack — Anthropometric Measurements Evolution Report",
        "body_composition": "PhysioTrack — Body Composition Longitudinal Report",
        "cardiovascular": "PhysioTrack — Cardiovascular & Hemodynamic Evolution Report",
    },
    "fr": {
        "full": "PhysioTrack — Rapport Scientifique Complet de Suivi Physiologique",
        "labs": "PhysioTrack — Rapport d'Évolution des Résultats Biologiques",
        "measurements": "PhysioTrack — Rapport d'Évolution des Mesures Anthropométriques",
        "body_composition": "PhysioTrack — Rapport d'Évolution de la Composition Corporelle",
        "cardiovascular": "PhysioTrack — Rapport d'Évolution Cardiovasculaire",
    },
}

LABELS: dict[str, dict[str, str]] = {
    "en": {
        "disclaimer": (
            "IMPORTANT MEDICAL DISCLAIMER: This report is an informational quantitative summary generated from user-entered "
            "and imported physiological data. It does NOT constitute a medical diagnosis, clinical advice, or prescription, "
            "and must not replace evaluation by a qualified physician."
        ),
        "generated": "Generated on",
        "profile": "Personal Profile",
        "indicators": "Calculated Scientific Indicators & Reference Comparisons",
        "alerts": "Active Individual & Combined Health Alerts",
        "optimization": "Personalized Physiological Target Range & Uncertainty",
        "quality": "Data Quality, Missing Priority Data & Limitations",
        "references": "Key Scientific References",
        "labs_evolution": "Laboratory Biomarkers — Chronological Evolution",
        "measurements_evolution": "Anthropometric Measurements — Chronological Evolution",
        "body_comp_evolution": "Body Composition — Chronological Evolution",
        "cardio_evolution": "Resting Cardiovascular Parameters — Chronological Evolution",
        "no_data": "No data recorded for this section yet.",
        "no_alerts": "No active alerts detected based on available data.",
        "col_indicator": "Indicator",
        "col_value": "Value",
        "col_status": "Status",
        "col_conf": "Confidence",
        "col_ref": "Reference Band",
        "col_date": "Date",
        "col_elapsed": "Elapsed Time",
        "col_delta": "Change vs. Previous",
        "col_context": "Lab Ref / Context",
        "baseline": "Baseline",
        "latest": "Latest",
        "overall": "Overall change",
        "over": "over",
        "min_max": "Min / Max",
        "points": "measurements",
        "point": "measurement",
        "trajectory": "Chronological trajectory",
        "ref_band_label": "Lab reference range",
        "page": "Page",
    },
    "fr": {
        "disclaimer": (
            "AVERTISSEMENT MÉDICAL IMPORTANT : Ce rapport est une synthèse quantitative informative générée à partir de données "
            "saisies ou importées par l'utilisateur. Il ne constitue PAS un diagnostic médical ni une prescription et ne remplace "
            "jamais l'évaluation par un médecin qualifié."
        ),
        "generated": "Généré le",
        "profile": "Profil Personnel",
        "indicators": "Indicateurs Scientifiques Calculés & Comparaisons de Référence",
        "alerts": "Alertes Individuelles et Combinées Actives",
        "optimization": "Intervalles Cibles Physiologiques Personnalisés & Incertitudes",
        "quality": "Qualité des Données, Données Manquantes & Limites",
        "references": "Références Scientifiques Principales",
        "labs_evolution": "Résultats Biologiques — Évolution Chronologique",
        "measurements_evolution": "Mesures Anthropométriques — Évolution Chronologique",
        "body_comp_evolution": "Composition Corporelle — Évolution Chronologique",
        "cardio_evolution": "Paramètres Cardiovasculaires au Repos — Évolution Chronologique",
        "no_data": "Aucune donnée enregistrée dans cette section pour le moment.",
        "no_alerts": "Aucune alerte active détectée sur la base des données disponibles.",
        "col_indicator": "Indicateur",
        "col_value": "Valeur",
        "col_status": "Statut",
        "col_conf": "Confiance",
        "col_ref": "Plage de référence",
        "col_date": "Date",
        "col_elapsed": "Temps écoulé",
        "col_delta": "Variation",
        "col_context": "Réf. labo / Contexte",
        "baseline": "Mesure initiale",
        "latest": "Dernière valeur",
        "overall": "Évolution globale",
        "over": "sur",
        "min_max": "Min / Max",
        "points": "mesures",
        "point": "mesure",
        "trajectory": "Trajectoire chronologique",
        "ref_band_label": "Plage de référence laboratoire",
        "page": "Page",
    },
}


@dataclass
class TimeSeriesPoint:
    observed_at: datetime
    value: float
    unit: str
    ref_lower: float | None = None
    ref_upper: float | None = None
    context: str | None = None


def _parse_dt(raw: Any) -> datetime:
    if isinstance(raw, datetime):
        return raw if raw.tzinfo else raw.replace(tzinfo=timezone.utc)
    if isinstance(raw, str):
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def _format_delta(delta: float, prev: float, unit: str, loc: str) -> str:
    sign = "+" if delta > 0 else ""
    u = f" {unit}" if unit else ""
    val_str = f"{sign}{format_num(delta, loc, 2)}{u}"
    if prev != 0:
        pct = (delta / abs(prev)) * 100.0
        pct_sign = "+" if pct > 0 else ""
        return f"{val_str} ({pct_sign}{format_num(pct, loc, 1)} %)"
    return val_str


def _build_time_proportional_chart(
    points: list[TimeSeriesPoint],
    unit: str,
    loc: str,
    width: float = 174 * mm,
    height: float = 42 * mm,
) -> Drawing:
    """Render a crisp time-proportional vector line chart with optional shaded lab reference band."""
    d = Drawing(width, height)

    pad_left = 15 * mm
    pad_right = 8 * mm
    pad_top = 5.5 * mm
    pad_bottom = 8.5 * mm
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    # Card background
    d.add(
        Rect(
            0,
            0,
            width,
            height,
            fillColor=colors.white,
            strokeColor=BORDER,
            strokeWidth=0.5,
            rx=3,
            ry=3,
        )
    )

    # Gather Y domain (include latest reference bounds if available)
    ref_low = next((p.ref_lower for p in reversed(points) if p.ref_lower is not None), None)
    ref_high = next((p.ref_upper for p in reversed(points) if p.ref_upper is not None), None)

    vals = [p.value for p in points]
    y_candidates = list(vals)
    if ref_low is not None:
        y_candidates.append(ref_low)
    if ref_high is not None:
        y_candidates.append(ref_high)

    y_min = min(y_candidates)
    y_max = max(y_candidates)
    y_span = y_max - y_min
    if y_span < 1e-6:
        pad = max(abs(y_min) * 0.15, 1.0)
        y_min -= pad
        y_max += pad
    else:
        y_min -= y_span * 0.15
        y_max += y_span * 0.18
    y_span = max(y_max - y_min, 1e-6)

    def map_y(v: float) -> float:
        return pad_bottom + ((v - y_min) / y_span) * plot_h

    # Time-proportional X domain
    ts = [p.observed_at.timestamp() for p in points]
    t_min = min(ts)
    t_max = max(ts)
    t_span = t_max - t_min

    def map_x(idx: int) -> float:
        if t_span <= 0:
            if len(points) == 1:
                return pad_left + plot_w / 2.0
            return pad_left + (idx / (len(points) - 1)) * plot_w
        return pad_left + ((ts[idx] - t_min) / t_span) * plot_w

    # Shaded reference band (when both bounds or one bound exist)
    if ref_low is not None and ref_high is not None and ref_high > ref_low:
        ry0 = max(pad_bottom, min(pad_bottom + plot_h, map_y(ref_low)))
        ry1 = max(pad_bottom, min(pad_bottom + plot_h, map_y(ref_high)))
        d.add(
            Rect(
                pad_left,
                ry0,
                plot_w,
                max(0.5, ry1 - ry0),
                fillColor=REF_GREEN_BG,
                strokeColor=None,
            )
        )
        d.add(Line(pad_left, ry0, pad_left + plot_w, ry0, strokeColor=REF_GREEN_LINE, strokeWidth=0.4, strokeDashArray=[2, 2]))
        d.add(Line(pad_left, ry1, pad_left + plot_w, ry1, strokeColor=REF_GREEN_LINE, strokeWidth=0.4, strokeDashArray=[2, 2]))
    elif ref_high is not None:
        ry1 = max(pad_bottom, min(pad_bottom + plot_h, map_y(ref_high)))
        d.add(Line(pad_left, ry1, pad_left + plot_w, ry1, strokeColor=REF_GREEN_LINE, strokeWidth=0.5, strokeDashArray=[2, 2]))
    elif ref_low is not None:
        ry0 = max(pad_bottom, min(pad_bottom + plot_h, map_y(ref_low)))
        d.add(Line(pad_left, ry0, pad_left + plot_w, ry0, strokeColor=REF_GREEN_LINE, strokeWidth=0.5, strokeDashArray=[2, 2]))

    # Horizontal grid lines + Y labels (min, mid, max)
    for frac in (0.0, 0.5, 1.0):
        gy = pad_bottom + frac * plot_h
        gv = y_min + frac * y_span
        d.add(Line(pad_left, gy, pad_left + plot_w, gy, strokeColor=colors.HexColor("#E2E8F0"), strokeWidth=0.4))
        d.add(
            String(
                pad_left - 2 * mm,
                gy - 2,
                format_num(gv, loc, 1),
                fontName="Helvetica",
                fontSize=6.5,
                fillColor=SLATE,
                textAnchor="end",
            )
        )

    # Axes
    d.add(Line(pad_left, pad_bottom, pad_left + plot_w, pad_bottom, strokeColor=BORDER, strokeWidth=0.6))
    d.add(Line(pad_left, pad_bottom, pad_left, pad_bottom + plot_h, strokeColor=BORDER, strokeWidth=0.6))

    # PolyLine connecting data points proportionally in time
    coords: list[float] = []
    xy_list: list[tuple[float, float]] = []
    for i, p in enumerate(points):
        x = map_x(i)
        y = map_y(p.value)
        coords.extend([x, y])
        xy_list.append((x, y))

    if len(points) >= 2:
        d.add(PolyLine(coords, strokeColor=TEAL, strokeWidth=1.6))

    # Dots & concise value labels (avoid clutter when many points)
    label_indices = set(range(len(points))) if len(points) <= 6 else {0, len(points) - 1}
    for i, (x, y) in enumerate(xy_list):
        d.add(Circle(x, y, 2.2, fillColor=NAVY, strokeColor=colors.white, strokeWidth=0.6))
        if i in label_indices:
            lbl_y = y + 3.8 if y + 7 < pad_bottom + plot_h else y - 7.5
            d.add(
                String(
                    x,
                    lbl_y,
                    format_num(points[i].value, loc, 2),
                    fontName="Helvetica-Bold",
                    fontSize=6.5,
                    fillColor=NAVY,
                    textAnchor="middle",
                )
            )

    # X-axis start & end dates (and midpoint if >= 3 points spanning time)
    d.add(
        String(
            pad_left,
            2.2 * mm,
            format_date_short(points[0].observed_at, loc),
            fontName="Helvetica",
            fontSize=6.5,
            fillColor=SLATE,
            textAnchor="start",
        )
    )
    if len(points) >= 2:
        d.add(
            String(
                pad_left + plot_w,
                2.2 * mm,
                format_date_short(points[-1].observed_at, loc),
                fontName="Helvetica",
                fontSize=6.5,
                fillColor=SLATE,
                textAnchor="end",
            )
        )
        if t_span > 0:
            span_txt = format_elapsed(points[0].observed_at, points[-1].observed_at, loc, prefix_plus=False)
            d.add(
                String(
                    pad_left + plot_w / 2.0,
                    2.2 * mm,
                    f"({span_txt})",
                    fontName="Helvetica-Oblique",
                    fontSize=6.5,
                    fillColor=TEAL,
                    textAnchor="middle",
                )
            )

    if unit:
        d.add(
            String(
                pad_left + 1.5 * mm,
                height - 3.8 * mm,
                unit,
                fontName="Helvetica-Oblique",
                fontSize=6.2,
                fillColor=SLATE,
                textAnchor="start",
            )
        )

    return d


def _append_variable_evolution_block(
    story: list[Any],
    *,
    title: str,
    points: list[TimeSeriesPoint],
    loc: str,
    t: dict[str, str],
    styles_map: dict[str, ParagraphStyle],
) -> None:
    """Append a structured longitudinal evolution card (summary, narrative, vector chart, chronological table)."""
    if not points:
        return

    ordered = sorted(points, key=lambda p: p.observed_at)
    unit = ordered[-1].unit or ""
    u_sfx = f" {unit}" if unit else ""
    first = ordered[0]
    last = ordered[-1]
    n = len(ordered)
    vals = [p.value for p in ordered]
    v_min, v_max = min(vals), max(vals)

    # Header bar
    pts_word = t["point"] if n == 1 else t["points"]
    if n >= 2:
        total_span = format_elapsed(first.observed_at, last.observed_at, loc, prefix_plus=False)
        overall_delta = _format_delta(last.value - first.value, first.value, unit, loc)
        summary_right = f"{t['latest']}: {format_num(last.value, loc, 2)}{u_sfx}  |  {t['overall']} ({total_span}): {overall_delta}"
    else:
        summary_right = f"{t['latest']}: {format_num(last.value, loc, 2)}{u_sfx} ({format_date_short(last.observed_at, loc)})"

    hdr_tbl = Table(
        [
            [
                Paragraph(f"<b>{xml_escape(title)}</b> <font color='#475569'>({n} {pts_word})</font>", styles_map["var_title"]),
                Paragraph(f"<b>{xml_escape(summary_right)}</b>", styles_map["var_right"]),
            ]
        ],
        colWidths=[76 * mm, 98 * mm],
    )
    hdr_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
                ("LINEABOVE", (0, 0), (-1, 0), 1.2, TEAL),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )

    block_items: list[Any] = [hdr_tbl, Spacer(1, 3)]

    # Chronological trajectory sentence (e.g. 150 (10/01/2026) -> 110 (+2 mois, -40 / -26,7 %) -> 130 (+5 mois, +20 / +18,2 %))
    if n >= 2:
        display_pts = ordered if n <= 8 else [ordered[0]] + ordered[-7:]
        segments: list[str] = []
        for idx, pt in enumerate(display_pts):
            val_txt = f"<b>{format_num(pt.value, loc, 2)}{xml_escape(u_sfx)}</b>"
            date_txt = format_date_short(pt.observed_at, loc)
            if idx == 0:
                segments.append(f"{val_txt} ({date_txt})")
            else:
                prev_pt = display_pts[idx - 1]
                elapsed = format_elapsed(prev_pt.observed_at, pt.observed_at, loc, prefix_plus=True)
                d_txt = _format_delta(pt.value - prev_pt.value, prev_pt.value, "", loc)
                segments.append(f"{val_txt} <font color='#475569'>({elapsed}, {xml_escape(d_txt)})</font>")
        ellipsis_prefix = "… → " if n > 8 else ""
        traj_html = (
            f"<b>{xml_escape(t['trajectory'])} :</b> "
            + segments[0]
            + (" → " + ellipsis_prefix if n > 8 else "")
            + ("" if n <= 1 else (" → " if n <= 8 else "") + " → ".join(segments[1:]))
        )
        block_items.append(Paragraph(traj_html, styles_map["small"]))
        block_items.append(
            Paragraph(
                f"{xml_escape(t['min_max'])}: <b>{format_num(v_min, loc, 2)}{xml_escape(u_sfx)}</b> / "
                f"<b>{format_num(v_max, loc, 2)}{xml_escape(u_sfx)}</b>",
                styles_map["tiny"],
            )
        )
        block_items.append(Spacer(1, 3))
        block_items.append(_build_time_proportional_chart(ordered, unit, loc))
        block_items.append(Spacer(1, 3))

    # Chronological table (show up to 18 most recent entries in detail to keep PDF crisp)
    table_pts = ordered[-18:]
    rows: list[list[Any]] = [
        [t["col_date"], t["col_elapsed"], t["col_value"], t["col_delta"], t["col_context"]]
    ]
    start_offset = len(ordered) - len(table_pts)
    for idx, pt in enumerate(table_pts):
        global_idx = start_offset + idx
        if global_idx == 0:
            elapsed_str = t["baseline"]
            delta_str = "—"
        else:
            prev_pt = ordered[global_idx - 1]
            elapsed_str = format_elapsed(prev_pt.observed_at, pt.observed_at, loc, prefix_plus=True)
            delta_str = _format_delta(pt.value - prev_pt.value, prev_pt.value, pt.unit or unit, loc)

        ctx_parts: list[str] = []
        if pt.ref_lower is not None or pt.ref_upper is not None:
            lo = format_num(pt.ref_lower, loc, 2) if pt.ref_lower is not None else "—"
            hi = format_num(pt.ref_upper, loc, 2) if pt.ref_upper is not None else "—"
            ctx_parts.append(f"Ref: {lo}–{hi}")
        if pt.context:
            ctx_parts.append(pt.context)
        ctx_str = " | ".join(ctx_parts) if ctx_parts else "—"

        rows.append(
            [
                format_date_short(pt.observed_at, loc),
                elapsed_str,
                f"{format_num(pt.value, loc, 2)} {pt.unit or unit}".strip(),
                delta_str,
                Paragraph(xml_escape(ctx_str), styles_map["tiny"]),
            ]
        )

    tbl = Table(rows, colWidths=[24 * mm, 26 * mm, 28 * mm, 42 * mm, 54 * mm], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 3.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
            ]
        )
    )
    block_items.append(tbl)
    block_items.append(Spacer(1, 8))

    # Keep header + narrative + chart together; split long tables gracefully if needed
    if len(table_pts) <= 8:
        story.append(KeepTogether(block_items))
    else:
        story.append(KeepTogether(block_items[:-2]))
        story.append(block_items[-2])
        story.append(block_items[-1])


def generate_clinical_pdf_report(
    *,
    lang: str,
    user_email: str,
    user_name: str | None,
    profile_data: dict[str, Any],
    assessment_snapshot: dict[str, Any] | None,
    active_alerts: list[dict[str, Any]],
    optimization_data: dict[str, Any] | None,
    references: list[dict[str, Any]],
    section: str = "full",
    labs_history: list[dict[str, Any]] | None = None,
    measurements_history: list[dict[str, Any]] | None = None,
    body_comp_history: list[dict[str, Any]] | None = None,
) -> bytes:
    """Render a clean, physician-shareable bilingual PDF report (full or section-specific) with longitudinal evolution."""
    loc = "fr" if lang.lower().startswith("fr") else "en"
    eff_section = section if section in SECTION_TITLES[loc] else "full"
    t = LABELS[loc]
    report_title = SECTION_TITLES[loc][eff_section]

    buf = io.BytesIO()
    now_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC" if loc == "fr" else "%Y-%m-%d %H:%M UTC")
    patient_label = user_name or user_email

    def _draw_chrome(canvas: Any, doc_obj: Any) -> None:
        canvas.saveState()
        w, h = A4
        # Top subtle accent bar
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(1.5)
        canvas.line(16 * mm, h - 11 * mm, w - 16 * mm, h - 11 * mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(NAVY)
        canvas.drawString(16 * mm, h - 9.5 * mm, "PhysioTrack")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(SLATE)
        canvas.drawRightString(w - 16 * mm, h - 9.5 * mm, f"{patient_label}  |  {now_str}")
        # Footer
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(16 * mm, 12 * mm, w - 16 * mm, 12 * mm)
        canvas.setFont("Helvetica", 7.2)
        canvas.setFillColor(SLATE)
        canvas.drawString(16 * mm, 8.5 * mm, "PhysioTrack — Quantitative Physiological Monitoring")
        canvas.drawRightString(w - 16 * mm, 8.5 * mm, f"{t['page']} {doc_obj.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm,
        title=report_title,
    )

    styles = getSampleStyleSheet()
    styles_map: dict[str, ParagraphStyle] = {
        "title": ParagraphStyle("PTTitle", parent=styles["Heading1"], textColor=NAVY, fontSize=14.5, leading=18, spaceAfter=3),
        "h2": ParagraphStyle("PTH2", parent=styles["Heading2"], textColor=NAVY, fontSize=11.5, leading=14, spaceBefore=10, spaceAfter=5),
        "h3": ParagraphStyle("PTH3", parent=styles["Heading3"], textColor=TEAL, fontSize=9.8, leading=12.5, spaceBefore=7, spaceAfter=3),
        "body": ParagraphStyle("PTBody", parent=styles["Normal"], fontSize=8.6, leading=12, textColor=SLATE_DARK),
        "small": ParagraphStyle("PTSmall", parent=styles["Normal"], fontSize=7.8, leading=10.8, textColor=SLATE_DARK),
        "tiny": ParagraphStyle("PTTiny", parent=styles["Normal"], fontSize=7.2, leading=9.5, textColor=SLATE),
        "var_title": ParagraphStyle("PTVarTitle", parent=styles["Normal"], fontSize=8.8, leading=11, textColor=NAVY),
        "var_right": ParagraphStyle("PTVarRight", parent=styles["Normal"], fontSize=7.8, leading=10.5, textColor=NAVY, alignment=2),
        "disclaimer": ParagraphStyle(
            "PTDisclaimer",
            parent=styles["Normal"],
            fontSize=7.6,
            leading=10.5,
            textColor=colors.HexColor("#78350F"),
            backColor=WARN_BG,
            borderPadding=6,
        ),
    }

    story: list[Any] = []
    story.append(Paragraph(xml_escape(report_title), styles_map["title"]))
    story.append(Paragraph(f"{xml_escape(t['generated'])}: {now_str} | {xml_escape(patient_label)}", styles_map["tiny"]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(xml_escape(t["disclaimer"]), styles_map["disclaimer"]))
    story.append(Spacer(1, 7))

    sec_num = 1

    def next_h2(label: str) -> Paragraph:
        nonlocal sec_num
        p = Paragraph(f"{sec_num}. {xml_escape(label)}", styles_map["h2"])
        sec_num += 1
        return p

    # Compact Profile Box (shown on all reports so physicians have patient context)
    story.append(next_h2(t["profile"]))
    prof_rows = [
        [
            "Sexe biologique" if loc == "fr" else "Biological Sex",
            str(profile_data.get("biological_sex", "not_provided")),
            "Taille" if loc == "fr" else "Height",
            f"{profile_data.get('height_cm') or '—'} cm",
        ],
        [
            "Date de naissance" if loc == "fr" else "Date of Birth",
            str(profile_data.get("date_of_birth") or "—"),
            "Tabac" if loc == "fr" else "Smoking",
            str(profile_data.get("smoking_status", "not_provided")),
        ],
        [
            "Région ESC" if loc == "fr" else "ESC Region",
            str(profile_data.get("european_risk_region", "not_provided")),
            "Pop. référence" if loc == "fr" else "Ethnicity Ref",
            str(profile_data.get("ethnicity_reference", "not_provided")),
        ],
    ]
    prof_tbl = Table(prof_rows, colWidths=[34 * mm, 53 * mm, 34 * mm, 53 * mm])
    prof_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), HEADER_BG),
                ("BACKGROUND", (2, 0), (2, -1), HEADER_BG),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(prof_tbl)

    # Helper to render Labs Evolution Section
    def render_labs_section() -> None:
        story.append(next_h2(t["labs_evolution"]))
        items = labs_history or []
        if not items:
            story.append(Paragraph(t["no_data"], styles_map["body"]))
            return
        by_panel: dict[str, dict[str, list[TimeSeriesPoint]]] = defaultdict(lambda: defaultdict(list))
        for row in items:
            cat = str(row.get("category") or "other")
            code = str(row.get("marker_code") or "unknown")
            ctx_parts = []
            if row.get("fasting_status") and row.get("fasting_status") not in ("not_provided", "unknown"):
                ctx_parts.append(
                    ("À jeun" if row["fasting_status"] == "yes" else "Non à jeun")
                    if loc == "fr"
                    else ("Fasting" if row["fasting_status"] == "yes" else "Non-fasting")
                )
            if row.get("laboratory_name"):
                ctx_parts.append(str(row["laboratory_name"]))
            by_panel[cat][code].append(
                TimeSeriesPoint(
                    observed_at=_parse_dt(row.get("collected_at")),
                    value=float(row["value"]),
                    unit=str(row.get("unit") or ""),
                    ref_lower=row.get("ref_lower"),
                    ref_upper=row.get("ref_upper"),
                    context=" · ".join(ctx_parts) if ctx_parts else None,
                )
            )
        ordered_panels = [p for p in PANEL_ORDER if p in by_panel] + [
            p for p in by_panel if p not in PANEL_ORDER
        ]
        for panel in ordered_panels:
            story.append(Paragraph(xml_escape(label_panel(panel, loc)), styles_map["h3"]))
            for code in sorted(by_panel[panel].keys(), key=lambda c: label_marker(c, loc).lower()):
                _append_variable_evolution_block(
                    story,
                    title=label_marker(code, loc),
                    points=by_panel[panel][code],
                    loc=loc,
                    t=t,
                    styles_map=styles_map,
                )

    # Helper to render Measurements Evolution Section
    def render_measurements_section(*, cardio_only: bool = False) -> None:
        cardio_codes = {"systolic_bp", "diastolic_bp", "resting_heart_rate", "vo2max"}
        heading = t["cardio_evolution"] if cardio_only else t["measurements_evolution"]
        story.append(next_h2(heading))
        items = measurements_history or []
        by_type: dict[tuple[str, str | None], list[TimeSeriesPoint]] = defaultdict(list)
        for row in items:
            mtype = str(row.get("measurement_type") or "custom")
            if cardio_only and mtype not in cardio_codes:
                continue
            if not cardio_only and mtype in cardio_codes:
                continue
            clabel = row.get("custom_label")
            ctx_parts = [str(x) for x in (row.get("device_or_lab"), row.get("conditions")) if x]
            by_type[(mtype, clabel)].append(
                TimeSeriesPoint(
                    observed_at=_parse_dt(row.get("measured_at")),
                    value=float(row["value"]),
                    unit=str(row.get("unit") or ""),
                    context=" · ".join(ctx_parts) if ctx_parts else None,
                )
            )
        if not by_type:
            story.append(Paragraph(t["no_data"], styles_map["body"]))
            return
        for (mtype, clabel), pts in sorted(
            by_type.items(), key=lambda kv: label_measurement(kv[0][0], loc, kv[0][1]).lower()
        ):
            _append_variable_evolution_block(
                story,
                title=label_measurement(mtype, loc, clabel),
                points=pts,
                loc=loc,
                t=t,
                styles_map=styles_map,
            )

    # Helper to render Body Composition Evolution Section
    def render_body_comp_section() -> None:
        story.append(next_h2(t["body_comp_evolution"]))
        items = body_comp_history or []
        if not items:
            story.append(Paragraph(t["no_data"], styles_map["body"]))
            return
        any_rendered = False
        for field_key, lbl_en, lbl_fr, default_unit in BODY_COMP_FIELDS:
            pts: list[TimeSeriesPoint] = []
            for row in items:
                val = row.get(field_key)
                if val is None:
                    continue
                unit = (
                    str(row.get("visceral_adipose_unit") or "")
                    if field_key == "visceral_adipose_estimate"
                    else default_unit
                )
                ctx_parts = [str(x) for x in (row.get("method_type"), row.get("device_or_lab")) if x]
                pts.append(
                    TimeSeriesPoint(
                        observed_at=_parse_dt(row.get("measured_at")),
                        value=float(val),
                        unit=unit,
                        context=" · ".join(ctx_parts) if ctx_parts else None,
                    )
                )
            if pts:
                any_rendered = True
                _append_variable_evolution_block(
                    story,
                    title=lbl_fr if loc == "fr" else lbl_en,
                    points=pts,
                    loc=loc,
                    t=t,
                    styles_map=styles_map,
                )
        if not any_rendered:
            story.append(Paragraph(t["no_data"], styles_map["body"]))

    # Helper to render Calculated Scientific Indicators table
    def render_indicators_table(*, filter_ids: set[str] | None = None) -> None:
        story.append(next_h2(t["indicators"]))
        ind_map = (assessment_snapshot or {}).get("indicator_snapshot", {})
        calculable_inds = [
            v
            for k, v in ind_map.items()
            if v.get("calculable") and (filter_ids is None or k in filter_ids)
        ]
        if calculable_inds:
            rows = [[t["col_indicator"], t["col_value"], t["col_status"], t["col_conf"], t["col_ref"]]]
            for item in calculable_inds:
                name = item.get("name_fr") if loc == "fr" else item.get("name")
                label = item.get("status_label_fr") if loc == "fr" else item.get("status_label_en")
                rows.append(
                    [
                        Paragraph(xml_escape(str(name)), styles_map["small"]),
                        f"{format_num(item.get('value'), loc, 2)} {item.get('unit') or ''}".strip(),
                        str(item.get("status")),
                        str(item.get("confidence")),
                        Paragraph(xml_escape(str(label or "—")), styles_map["small"]),
                    ]
                )
            tbl = Table(rows, colWidths=[48 * mm, 26 * mm, 24 * mm, 32 * mm, 44 * mm], repeatRows=1)
            tbl.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("PADDING", (0, 0), (-1, -1), 4),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ]
                )
            )
            story.append(tbl)
        else:
            story.append(Paragraph(t["no_data"], styles_map["body"]))

    # Dispatch according to requested section
    if eff_section == "labs":
        render_labs_section()
        render_indicators_table(
            filter_ids={
                "tyg",
                "homa_ir",
                "quicki",
                "non_hdl_cholesterol",
                "tg_hdl_ratio",
                "tc_hdl_ratio",
                "ldl_hdl_ratio",
                "vai",
                "lap",
            }
        )
    elif eff_section == "measurements":
        render_measurements_section(cardio_only=False)
        render_indicators_table(
            filter_ids={"bmi", "whtr", "whr", "bri", "rfm", "absi", "bai", "conicity_index", "avi", "wwi"}
        )
    elif eff_section == "body_composition":
        render_body_comp_section()
        render_indicators_table(filter_ids={"fmi", "ffmi", "smi_height", "smi_pct", "almi"})
    elif eff_section == "cardiovascular":
        render_measurements_section(cardio_only=True)
        render_indicators_table(filter_ids={"pulse_pressure", "map_estimate", "score2", "score2_op"})
    else:
        # Full Clinical & Longitudinal Report
        render_indicators_table()

        # Active Alerts
        story.append(next_h2(t["alerts"]))
        if active_alerts:
            for al in active_alerts:
                al_title = al.get("title_fr") if loc == "fr" else al.get("title_en")
                msg = al.get("message_fr") if loc == "fr" else al.get("message_en")
                story.append(Paragraph(f"<b>[{xml_escape(str(al.get('severity')))} / {xml_escape(str(al.get('state')))}] {xml_escape(str(al_title))}</b>", styles_map["body"]))
                story.append(Paragraph(xml_escape(str(msg)), styles_map["small"]))
                story.append(Spacer(1, 3))
        else:
            story.append(Paragraph(t["no_alerts"], styles_map["body"]))

        # Longitudinal sections (if user has data)
        if labs_history:
            render_labs_section()
        if measurements_history:
            render_measurements_section(cardio_only=False)
        if body_comp_history:
            render_body_comp_section()

        # Target Optimization
        story.append(next_h2(t["optimization"]))
        if optimization_data:
            msg = optimization_data.get("summary_message_fr") if loc == "fr" else optimization_data.get("summary_message_en")
            story.append(Paragraph(xml_escape(str(msg)), styles_map["body"]))
            wr = optimization_data.get("weight_range")
            if wr:
                story.append(
                    Paragraph(
                        f"Target weight band: {wr.get('target_min_kg')}–{wr.get('target_max_kg')} kg "
                        f"(± {wr.get('uncertainty_margin_kg')} kg) | Confidence: {optimization_data.get('confidence_level')}",
                        styles_map["small"],
                    )
                )
        else:
            story.append(Paragraph(t["no_data"], styles_map["body"]))

        # Data Quality
        story.append(next_h2(t["quality"]))
        dq = (assessment_snapshot or {}).get("data_quality_report", {})
        if dq:
            story.append(
                Paragraph(
                    f"Completeness: {dq.get('completeness_score', 0)}% | Overall Confidence: {dq.get('overall_confidence', 'UNKNOWN')} | "
                    f"Issues: {dq.get('issue_count', 0)} ({dq.get('error_count', 0)} errors, {dq.get('warning_count', 0)} warnings)",
                    styles_map["body"],
                )
            )
            for mp in (assessment_snapshot or {}).get("missing_priority_data", [])[:6]:
                reason = mp.get("reason_fr") if loc == "fr" else mp.get("reason_en")
                story.append(Paragraph(f"• [{xml_escape(str(mp.get('priority', '')).upper())}] {xml_escape(str(mp.get('variable')))}: {xml_escape(str(reason))}", styles_map["small"]))
        else:
            story.append(Paragraph(t["no_data"], styles_map["body"]))

        # References
        story.append(next_h2(t["references"]))
        for ref in references[:10]:
            doi_part = f" DOI: {ref['doi']}" if ref.get("doi") else ""
            story.append(
                Paragraph(
                    f"• <b>{xml_escape(str(ref.get('source_organization')))} ({ref.get('publication_year')})</b>: "
                    f"{xml_escape(str(ref.get('publication_title')))}.{xml_escape(doi_part)}",
                    styles_map["small"],
                )
            )

    doc.build(story, onFirstPage=_draw_chrome, onLaterPages=_draw_chrome)
    return buf.getvalue()

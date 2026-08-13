"""
Generates a realistic, content-heavy synthetic Geotechnical Investigation Report
for testing PDF extraction and summarisation pipeline performance.
All data, names, and locations are entirely fictional.
"""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents

OUT = Path(__file__).parent / "synthetic_geotechnical_report.pdf"

W, H = A4
MARGIN = 20 * mm

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor("#1B3A5C")
MID_BLUE   = colors.HexColor("#2E6DA4")
LIGHT_BLUE = colors.HexColor("#D6E8F7")
AMBER      = colors.HexColor("#C17D11")
LIGHT_GREY = colors.HexColor("#F2F2F2")
MID_GREY   = colors.HexColor("#CCCCCC")

# ── Styles ────────────────────────────────────────────────────────────────────
base = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

styles = {
    "cover_title": S("ct", fontSize=28, textColor=colors.white,
                     fontName="Helvetica-Bold", spaceAfter=6, leading=34),
    "cover_sub":   S("cs", fontSize=14, textColor=colors.HexColor("#D6E8F7"),
                     fontName="Helvetica", spaceAfter=4, leading=18),
    "cover_meta":  S("cm", fontSize=10, textColor=colors.HexColor("#AACCEE"),
                     fontName="Helvetica", spaceAfter=3),
    "h1":  S("h1", fontSize=14, fontName="Helvetica-Bold",
              textColor=DARK_BLUE, spaceBefore=14, spaceAfter=4, leading=18,
              borderPad=2),
    "h2":  S("h2", fontSize=11, fontName="Helvetica-Bold",
              textColor=MID_BLUE, spaceBefore=10, spaceAfter=3, leading=14),
    "h3":  S("h3", fontSize=10, fontName="Helvetica-BoldOblique",
              textColor=DARK_BLUE, spaceBefore=7, spaceAfter=2),
    "body": S("body", fontSize=9, fontName="Helvetica",
               leading=13, spaceAfter=5, alignment=TA_JUSTIFY),
    "body_sm": S("body_sm", fontSize=8, fontName="Helvetica",
                  leading=11, spaceAfter=4, alignment=TA_JUSTIFY),
    "bullet": S("bullet", fontSize=9, fontName="Helvetica",
                 leading=13, spaceAfter=3, leftIndent=12,
                 firstLineIndent=-8, alignment=TA_LEFT),
    "table_hdr": S("th", fontSize=8, fontName="Helvetica-Bold",
                    textColor=colors.white, alignment=TA_CENTER),
    "table_cell": S("tc", fontSize=8, fontName="Helvetica",
                     alignment=TA_CENTER, leading=10),
    "table_cell_l": S("tcl", fontSize=8, fontName="Helvetica",
                       alignment=TA_LEFT, leading=10),
    "caption": S("cap", fontSize=8, fontName="Helvetica-Oblique",
                  textColor=colors.HexColor("#555555"),
                  alignment=TA_CENTER, spaceBefore=2, spaceAfter=8),
    "disclaimer": S("disc", fontSize=8, fontName="Helvetica-Oblique",
                     textColor=colors.HexColor("#666666"),
                     borderColor=AMBER, borderWidth=0.5, borderPad=6,
                     backColor=colors.HexColor("#FFF8EC"),
                     spaceBefore=6, spaceAfter=6, leading=11),
    "footer": S("foot", fontSize=7.5, fontName="Helvetica",
                 textColor=colors.HexColor("#888888"), alignment=TA_CENTER),
    "toc_h1": S("toch1", fontSize=9, fontName="Helvetica-Bold",
                  textColor=DARK_BLUE, leading=14),
    "toc_h2": S("toch2", fontSize=8.5, fontName="Helvetica",
                  textColor=colors.black, leading=13, leftIndent=12),
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def hline(colour=MID_GREY, width=1):
    return HRFlowable(width="100%", thickness=width, color=colour, spaceAfter=4, spaceBefore=2)

def P(text, style="body"):
    return Paragraph(text, styles[style])

def SP(pts=6):
    return Spacer(1, pts)

def section(title, level=1):
    tag = "h1" if level == 1 else ("h2" if level == 2 else "h3")
    items = [SP(8), P(title, tag)]
    if level == 1:
        items.append(hline(MID_BLUE, 1.2))
    return items

def bullet_list(*items):
    return [P(f"• {i}", "bullet") for i in items]

def tbl(data, col_widths, hdr_rows=1):
    """Build a styled table."""
    t = Table(data, colWidths=col_widths, repeatRows=hdr_rows)
    cmd = [
        ("BACKGROUND",  (0, 0), (-1, hdr_rows - 1), DARK_BLUE),
        ("TEXTCOLOR",   (0, 0), (-1, hdr_rows - 1), colors.white),
        ("FONTNAME",    (0, 0), (-1, hdr_rows - 1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, hdr_rows - 1), 8),
        ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE",    (0, hdr_rows), (-1, -1), 8),
        ("FONTNAME",    (0, hdr_rows), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, hdr_rows), (-1, -1), [colors.white, LIGHT_GREY]),
        ("GRID",        (0, 0), (-1, -1), 0.4, MID_GREY),
        ("TOPPADDING",  (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    t.setStyle(TableStyle(cmd))
    return t

# ── Cover page ────────────────────────────────────────────────────────────────

def cover_page():
    # Dark blue banner block using a table
    banner_data = [[
        Paragraph(
            "<b>GEOTECHNICAL INVESTIGATION REPORT</b><br/>"
            "<font size=16>Proposed Mixed-Use Development</font><br/>"
            "<font size=13>Lot 42 DP 987654 — 88–96 Sandgate Road, Clayfield QLD 4011</font>",
            ParagraphStyle("b", fontSize=20, textColor=colors.white,
                           fontName="Helvetica-Bold", leading=28, alignment=TA_LEFT)
        )
    ]]
    banner = Table(banner_data, colWidths=[W - 2 * MARGIN])
    banner.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), DARK_BLUE),
        ("LEFTPADDING",   (0, 0), (-1, -1), 16),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 16),
        ("TOPPADDING",    (0, 0), (-1, -1), 22),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
    ]))

    meta = [
        ["Prepared for:",   "Meridian Developments Pty Ltd"],
        ["Prepared by:",    "GeoStrata Consulting Engineers"],
        ["Report No.:",     "GSC-2024-0317"],
        ["Issue:",          "Final  —  Rev C"],
        ["Date:",           "14 March 2024"],
        ["Classification:", "Commercial in Confidence"],
    ]
    meta_table = Table(
        [[P(r[0], "h3"), P(r[1], "body")] for r in meta],
        colWidths=[55 * mm, 105 * mm],
    )
    meta_table.setStyle(TableStyle([
        ("ALIGN",         (0, 0), (0, -1), "RIGHT"),
        ("ALIGN",         (1, 0), (1, -1), "LEFT"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW",     (0, -1), (-1, -1), 0.5, MID_GREY),
    ]))

    return [
        SP(30),
        banner,
        SP(20),
        meta_table,
        SP(16),
        hline(AMBER, 2),
        SP(6),
        P(
            "This report has been prepared solely for the use of Meridian Developments Pty Ltd "
            "in accordance with the agreed scope of services. GeoStrata Consulting Engineers "
            "accepts no responsibility for use of this report by any third party without prior "
            "written consent. All data, personnel names, lot references, and monetary figures "
            "within this document are entirely fictional and generated for testing purposes only.",
            "disclaimer"
        ),
        PageBreak(),
    ]

# ── Document control ───────────────────────────────────────────────────────────

def document_control():
    story = []
    story += section("Document Control")

    rev_data = [
        ["Rev", "Date", "Author", "Reviewer", "Description"],
        ["A",  "12 Jan 2024",  "T. Nakamura (GE)",   "P. Okafor (PGE)",  "Draft for client review"],
        ["B",  "05 Feb 2024",  "T. Nakamura (GE)",   "P. Okafor (PGE)",  "Revised following client comments"],
        ["C",  "14 Mar 2024",  "T. Nakamura (GE)",   "S. Wijesinghe (DE)","Final issue"],
    ]
    story.append(tbl(rev_data, [15*mm, 28*mm, 50*mm, 50*mm, None]))
    story.append(P("Rev C — Issued for Construction.", "caption"))
    story.append(SP(8))

    dist_data = [
        ["Recipient", "Organisation", "Format", "Copies"],
        ["J. Hartley (PM)",           "Meridian Developments Pty Ltd", "PDF",  "1"],
        ["R. Kowalczyk (Structural)", "FrontLine Engineering Group",   "PDF",  "1"],
        ["File",                      "GeoStrata Consulting Engineers", "PDF + Hard", "2"],
    ]
    story += section("Distribution", 2)
    story.append(tbl(dist_data, [55*mm, 65*mm, 25*mm, 20*mm]))
    story.append(PageBreak())
    return story

# ── Executive summary ─────────────────────────────────────────────────────────

def executive_summary():
    story = []
    story += section("Executive Summary")
    story.append(P(
        "GeoStrata Consulting Engineers (GeoStrata) was engaged by Meridian Developments Pty Ltd "
        "(the Client) to conduct a detailed geotechnical investigation at 88–96 Sandgate Road, "
        "Clayfield, Queensland (the Site). The investigation was undertaken to characterise "
        "subsurface conditions in support of a proposed eight-storey mixed-use development "
        "comprising ground-floor retail, six levels of residential apartments (76 units), "
        "and two basement car park levels."
    ))
    story.append(P(
        "The fieldwork was carried out between 8 and 19 January 2024 and comprised six (6) "
        "rotary mud-flush boreholes (BH01–BH06) to depths of 20–35 m, four (4) dynamic cone "
        "penetrometer (DCP) soundings, and retrieval of disturbed and undisturbed samples for "
        "laboratory testing. In-situ standard penetration tests (SPT) were performed at "
        "1.5 m intervals within each borehole."
    ))

    story += section("Key Findings", 2)
    story += bullet_list(
        "Topsoil and fill materials of variable thickness (0.3–1.8 m) overlie the natural soil profile.",
        "Residual clay soils (Class M/H expansive) extend to approximately 4–7 m depth across the site.",
        "Weathered phyllite (Class CW) is present from approximately 4–7 m to 12–18 m depth, "
        "transitioning to moderately weathered (MW) and fresh rock below.",
        "Groundwater was encountered in all boreholes at depths of 3.2–4.8 m below ground surface (bgs) "
        "during drilling; stabilised levels ranged from 2.1–3.5 m bgs.",
        "No evidence of aggressive ground conditions or contamination was noted during fieldwork; "
        "however, laboratory pH and sulfate testing is recommended prior to concrete mix design.",
        "The site is underlain by competent phyllite at relatively shallow depth, providing "
        "favourable conditions for end-bearing piled foundations.",
    )

    story += section("Foundation Recommendations Summary", 2)
    story.append(P(
        "On the basis of the investigation findings, the following foundation approach is "
        "recommended (refer Section 9 for full discussion):"
    ))
    rec_data = [
        ["Element", "Recommended Type", "Founding Level / Depth", "Design Capacity (indicative)"],
        ["Core / shear walls",    "Bored piers, 600–900 mm dia.",
         "MW rock (min. 3D socket)", "3,500–8,000 kN per pier"],
        ["Column footings",       "Bored piers, 450–600 mm dia.",
         "MW rock (min. 3D socket)", "1,500–4,500 kN per pier"],
        ["Basement slab",         "Raft on engineered fill / rock surface",
         "El. −5.5 m (approx.)",  "UDL ≤ 80 kPa"],
        ["Retaining walls",       "Anchored shotcrete or piled wall",
         "MW rock toe",           "Design earth pressure per AS 4678"],
    ]
    story.append(tbl(rec_data, [38*mm, 40*mm, 48*mm, None]))
    story.append(P(
        "Table 1 — Foundation recommendation summary. Capacities are indicative only; "
        "detailed design must be undertaken by a Registered Professional Engineer of Queensland (RPEQ).",
        "caption"
    ))
    story.append(P(
        "IMPORTANT — SCOPE LIMITATION: This report presents geotechnical data and "
        "engineering observations only. It does not constitute structural or civil design, "
        "a compliance determination, or advice regarding construction cost, programme, or "
        "contractual obligations. All design parameters must be verified by the project "
        "structural engineer and RPEQ before adoption.",
        "disclaimer"
    ))
    story.append(PageBreak())
    return story

# ── Site description ──────────────────────────────────────────────────────────

def site_description():
    story = []
    story += section("1. Site Description and Background")
    story += section("1.1 Location and Setting", 2)
    story.append(P(
        "The site is located at 88–96 Sandgate Road, Clayfield, approximately 6 km north-northeast "
        "of the Brisbane CBD (GDA2020 coordinates: 153.046°E, 27.426°S). The site occupies "
        "four contiguous lots with a combined area of approximately 3,240 m² and frontages "
        "to Sandgate Road (north) and Baringa Street (east)."
    ))
    story.append(P(
        "At the time of the investigation, the site was occupied by three single-storey "
        "brick dwellings (circa 1950s construction) and associated hardstand/landscaping. "
        "The ground surface was broadly level, with a gentle fall of approximately 1.2 m "
        "from north to south. Mature Jacaranda trees were present along the southern boundary."
    ))
    story.append(P(
        "Adjacent land uses include residential dwellings to the south and west, a two-storey "
        "commercial building to the east, and Sandgate Road (arterial) to the north. "
        "No major watercourses were identified within the immediate vicinity; Kedron Brook "
        "lies approximately 380 m to the south."
    ))

    story += section("1.2 Proposed Development", 2)
    story.append(P(
        "The proposed development comprises an eight-storey reinforced concrete structure "
        "(Ground + 7 levels), including:"
    ))
    story += bullet_list(
        "Ground floor: 1,050 m² of retail/commercial tenancies.",
        "Levels 1–6: 76 residential apartments (mix of 1BR, 2BR and 3BR configurations).",
        "Two basement levels (B1 and B2): 98 car parking spaces, services, and storage.",
        "Basement excavation depth: approximately 6.0–6.5 m below existing ground surface.",
        "Maximum column loads: estimated at 8,000–12,000 kN (unfactored, from preliminary structural model).",
        "Estimated total building mass: approximately 28,000 t.",
    )

    story += section("1.3 Relevant History and Previous Works", 2)
    story.append(P(
        "A desktop review of available records was carried out prior to fieldwork. "
        "The following information was sourced and reviewed:"
    ))
    story += bullet_list(
        "Queensland Globe geological mapping: Neranleigh-Fernvale Beds (phyllite, slate, quartzite).",
        "Brisbane City Council flood overlay mapping: site identified outside the DFE 1% AEP flood extent.",
        "DNRME groundwater bore search: no licensed bores identified within 200 m of the site.",
        "Historical aerial photography (1946–2022): no indication of prior industrial land use or filling.",
        "Previous geotechnical investigation by Paci Geotech (Report PG-2018-0041, dated June 2018): "
        "three shallow DP soundings to 3.0 m depth only; insufficient for the current development scope.",
    )
    story.append(PageBreak())
    return story

# ── Fieldwork ─────────────────────────────────────────────────────────────────

def fieldwork():
    story = []
    story += section("2. Field Investigation")
    story += section("2.1 Scope of Works", 2)
    story.append(P(
        "The field investigation was designed to characterise subsurface conditions to depths "
        "suitable for assessing the proposed basement and deep foundation system. "
        "The programme comprised the following:"
    ))

    scope_data = [
        ["Item", "Quantity", "Max Depth (m)", "Purpose"],
        ["Rotary mud-flush boreholes (NQ core)", "6 (BH01–BH06)", "20–35", "Stratigraphy, SPT, sampling, rock coring"],
        ["Dynamic cone penetrometer (DCP)",       "4 (DCP01–DCP04)", "5.0",  "Near-surface soil consistency profiling"],
        ["Standpipe piezometers installed",        "3 (BH02, BH04, BH06)", "12–18", "Groundwater monitoring"],
        ["In-situ permeability (falling head)",    "2 (BH03, BH05)",  "—",   "Basement seepage assessment"],
        ["Bulk / disturbed samples",               "22",             "—",   "Classification and index testing"],
        ["Thin-wall (Shelby) tube samples",        "8",              "—",   "Consolidation, UU triaxial"],
        ["Rock core boxes retained",               "12",             "—",   "Rock quality, point load, UCS"],
    ]
    story.append(tbl(scope_data, [55*mm, 28*mm, 28*mm, None]))
    story.append(P("Table 2 — Field investigation summary.", "caption"))

    story += section("2.2 Borehole Locations", 2)
    story.append(P(
        "Borehole locations were set out by GeoStrata personnel using a handheld GPS referenced "
        "to site survey control provided by the Client's surveyor (Survey Control Sheet "
        "SC-2024-001, MGA2020 Zone 56). Coordinates and collar elevations are tabulated below:"
    ))
    bh_data = [
        ["BH No.", "MGA Easting (m)", "MGA Northing (m)", "AHD Elev. (m)", "Total Depth (m)", "Completion"],
        ["BH01", "498 341.2", "6 959 012.7", "+22.4", "20.0", "Standpipe"],
        ["BH02", "498 368.9", "6 959 008.3", "+22.1", "25.0", "Standpipe piezometer"],
        ["BH03", "498 395.4", "6 959 006.1", "+21.9", "30.0", "Grouted"],
        ["BH04", "498 341.8", "6 958 972.4", "+22.6", "25.0", "Standpipe piezometer"],
        ["BH05", "498 369.3", "6 958 970.2", "+22.3", "35.0", "Grouted"],
        ["BH06", "498 396.1", "6 958 968.8", "+22.0", "30.0", "Standpipe piezometer"],
    ]
    story.append(tbl(bh_data, [15*mm, 30*mm, 30*mm, 22*mm, 22*mm, None]))
    story.append(P("Table 3 — Borehole collar coordinates and depths (GDA2020 MGA Zone 56).", "caption"))

    story += section("2.3 Drilling and Sampling Methods", 2)
    story.append(P(
        "All boreholes were drilled using a CME 75 truck-mounted drill rig contracted to "
        "Queensland Drilling Services Pty Ltd (QDS). Rotary mud-flush methods were employed "
        "throughout, using Bentonite slurry to maintain borehole stability within the soil "
        "profile. NQ wire-line core barrels (47.6 mm core dia.) were used for rock coring "
        "below the soil/rock interface."
    ))
    story.append(P(
        "Standard Penetration Tests (SPT) were performed in accordance with AS 1289.6.3.1 "
        "at 1.5 m intervals using a 140 kg automatic trip hammer. SPT N-values were corrected "
        "for overburden stress (N60) and energy ratio (ER = 64%). Hammer efficiency was "
        "confirmed by calibrated energy measurement at the commencement of drilling."
    ))
    story.append(P(
        "Undisturbed samples were retrieved using 75 mm OD thin-wall Shelby tubes pushed "
        "with hydraulic force at selected depths within cohesive soil horizons. "
        "All samples were sealed with wax, labelled, and transported to the laboratory "
        "in padded sample boxes within 24 hours of retrieval."
    ))
    story.append(PageBreak())
    return story

# ── Stratigraphy ──────────────────────────────────────────────────────────────

def stratigraphy():
    story = []
    story += section("3. Subsurface Conditions")
    story += section("3.1 General Stratigraphy", 2)
    story.append(P(
        "A consistent stratigraphic sequence was encountered across the site, comprising "
        "four principal units. Minor lateral variation in horizon depths was observed, "
        "generally deepening toward the south. The generalised profile is described below "
        "in order of increasing depth:"
    ))

    strat_data = [
        ["Unit", "Description", "Thickness (m)", "Depth Range (m bgs)", "USCS / Class"],
        ["1 — Topsoil / Fill",
         "Dark brown silty clay, rootlets, localised brick rubble and gravel fill. "
         "Variable consistency.",
         "0.3–1.8", "0.0–1.8", "CH / ML"],
        ["2 — Residual Clay",
         "Red-brown to grey mottled clay, medium to high plasticity. Moderately stiff "
         "to stiff (Cu 30–80 kPa). Moderate to high shrink-swell potential (Ipt 1.5–3.8%).",
         "3.0–6.5", "1.8–7.2", "CH"],
        ["3 — Weathered Phyllite (CW–HW)",
         "Greenish-grey to brown, highly to completely weathered phyllite. Weak to very weak "
         "rock strength, foliated, some clay-filled fissures. SPT N>50 (refusal) from ~5 m.",
         "5.0–12.0", "4.5–18.0", "CW/HW rock"],
        ["4 — Fresh to Moderately Weathered Phyllite (FR–MW)",
         "Dark grey to greenish-grey phyllite with sericite, quartz veining. "
         "Moderate to high rock quality (RQD 45–92%). UCS 42–118 MPa.",
         "> 10.0", "12.0–35.0", "MW/FR rock"],
    ]
    story.append(tbl(strat_data, [22*mm, 65*mm, 22*mm, 28*mm, 18*mm]))
    story.append(P("Table 4 — Generalised stratigraphic units.", "caption"))

    story += section("3.2 Fill and Topsoil (Unit 1)", 2)
    story.append(P(
        "Fill materials were identified in all six boreholes to depths ranging from 0.3 m (BH01) "
        "to 1.8 m (BH04, adjacent to an existing garden area). Fill is predominantly "
        "a silty clay matrix with occasional brick fragments, concrete rubble, and decomposed "
        "organic matter consistent with demolition and garden waste. This material is unsuitable "
        "for any structural purpose and should be removed and disposed of off-site prior to construction."
    ))

    story += section("3.3 Residual Clay (Unit 2)", 2)
    story.append(P(
        "The residual clay horizon comprises in-situ weathered products of the underlying phyllite. "
        "Colour ranges from red-brown in the upper oxidised zone to grey-mottled at depth. "
        "Plasticity is moderate to high (LL 48–72%, PI 24–38%). The material classifies as "
        "Class M to H reactive soil under AS 2870:2011, with an estimated design soil movement "
        "(ys) of 22–45 mm depending on final site classification (see Section 4.2)."
    ))
    story.append(P(
        "Consistency increased with depth from firm (Cu ~30 kPa near surface) to stiff "
        "(Cu ~60–80 kPa) at the base of the unit. SPT N-values ranged from 4 to 18 blows/300 mm "
        "in the upper portion, increasing to refusal above the CW rock horizon."
    ))

    story += section("3.4 Weathered Rock (Unit 3)", 2)
    story.append(P(
        "The transition from residual soil to weathered rock was gradational in all boreholes, "
        "typically occurring over a 0.5–1.5 m interval. The highly weathered (HW) zone "
        "retains relict foliation and structure of the parent phyllite but can be penetrated "
        "by hand with significant effort. SPT refusal (N > 50) was consistently achieved "
        "within this unit."
    ))
    story.append(P(
        "The completely weathered (CW) zone is distinguished by the absence of recognisable "
        "rock structure; it behaves as a dense cohesive soil. Laboratory UCS tests on near-intact "
        "CW samples returned values of 0.8–3.2 MPa, consistent with 'weak rock' per AS 1726:2017."
    ))

    story += section("3.5 Fresh to Moderately Weathered Rock (Unit 4)", 2)
    story.append(P(
        "Below approximately 12–18 m depth, the phyllite transitions to moderately weathered "
        "(MW) and fresh (FR) condition. Core recovery was generally excellent (TCR 88–100%), "
        "with RQD values increasing progressively with depth. Foliation dips at 30–55° "
        "to the southeast; joint sets at approximately 120/75° and 045/50° were logged "
        "and may be relevant to basement wall stability."
    ))
    story.append(P(
        "UCS values from point load testing (converted using the correlation Is50 × 24) "
        "ranged from 42 MPa (MW) to 118 MPa (FR), with a site-average of 78 MPa. "
        "This places the intact rock in the 'strong' category (AS 1726:2017)."
    ))
    story.append(PageBreak())
    return story

# ── Laboratory testing ────────────────────────────────────────────────────────

def laboratory():
    story = []
    story += section("4. Laboratory Testing")
    story += section("4.1 Testing Programme", 2)
    story.append(P(
        "Laboratory testing was carried out at GeoStrata's NATA-accredited laboratory "
        "(NATA Lab No. 18742) in accordance with the relevant Australian Standards. "
        "The programme was tailored to characterise soil classification, strength, "
        "compressibility, and swelling behaviour. Results are summarised below and "
        "full certificates are included in Appendix D."
    ))

    lab_summary = [
        ["Test Type", "Standard", "No. Tests", "Units / Output"],
        ["Moisture content",             "AS 1289.2.1.1", "38", "% (gravimetric)"],
        ["Atterberg limits (LL, PL, PI)", "AS 1289.3.1.1 / 3.2.1", "18", "%, Plasticity classification"],
        ["Particle size distribution",   "AS 1289.3.6.1", "12", "Grading curve, USCS"],
        ["Shrink-swell index (Ipt)",     "AS 1289.7.1.1", "8",  "% / pF unit"],
        ["Unconfined compressive strength (UCS)", "AS 4133.4.1.1", "14", "MPa"],
        ["Undrained shear strength (UU triaxial)", "AS 4133.3.2.1", "8", "kPa (Cu, φu = 0)"],
        ["One-dimensional consolidation", "AS 4133.3.3.1", "4", "Cc, Cs, Cv, mv"],
        ["pH and sulfate content",       "APHA 4500-H+ / BaSO4", "10", "pH units, mg/kg"],
        ["Rock point load index (Is50)",  "AS 4133.4.2.1", "22", "MPa"],
        ["Rock petrographic description", "Optical microscopy", "4", "Descriptive"],
    ]
    story.append(tbl(lab_summary, [62*mm, 36*mm, 18*mm, None]))
    story.append(P("Table 5 — Laboratory testing programme summary.", "caption"))

    story += section("4.2 Shrink-Swell and Site Classification", 2)
    story.append(P(
        "Eight Ipt tests were performed on residual clay samples from BH01, BH03, and BH05 "
        "at depths ranging from 0.5 to 5.5 m. Results are presented in Table 6 below. "
        "Ipt values ranged from 1.5% to 3.8%, indicating Class M to H reactivity. "
        "Applying the AS 2870:2011 methodology with an assumed design climate (Brisbane, "
        "arid sub-tropical, hs = 1.8 m) and an Ipt-weighted average of 2.7%, "
        "the estimated design soil movement (ys) is 32 mm (Class H1)."
    ))

    ipt_data = [
        ["BH No.", "Depth (m)", "LL (%)", "PI (%)", "Ipt (%)", "Classification"],
        ["BH01", "0.5", "52",  "27", "1.8", "Class M"],
        ["BH01", "2.0", "61",  "33", "2.4", "Class M"],
        ["BH01", "3.5", "69",  "38", "3.2", "Class H1"],
        ["BH03", "0.5", "49",  "24", "1.5", "Class M"],
        ["BH03", "2.0", "58",  "30", "2.1", "Class M"],
        ["BH03", "4.0", "72",  "37", "3.8", "Class H2"],
        ["BH05", "1.0", "55",  "29", "2.0", "Class M"],
        ["BH05", "3.0", "64",  "34", "2.9", "Class H1"],
    ]
    story.append(tbl(ipt_data, [18*mm, 20*mm, 16*mm, 14*mm, 16*mm, None]))
    story.append(P("Table 6 — Shrink-swell index test results (AS 1289.7.1.1).", "caption"))

    story += section("4.3 Consolidation", 2)
    story.append(P(
        "Four oedometer consolidation tests were performed on Shelby tube samples from "
        "BH02 (2.5 m) and BH04 (3.0 m and 4.5 m) and BH06 (2.0 m). "
        "Key consolidation parameters are summarised in Table 7. "
        "Pre-consolidation pressures (σ'p) ranged from 95 to 142 kPa, "
        "consistent with a lightly overconsolidated profile (OCR ≈ 1.5–2.5)."
    ))

    consol_data = [
        ["Sample", "Depth (m)", "eo", "Cc", "Cs", "Cv (m²/yr)", "σ'p (kPa)", "OCR"],
        ["BH02-S1", "2.5", "0.92", "0.28", "0.052", "3.2", "95",  "1.6"],
        ["BH04-S1", "3.0", "0.88", "0.25", "0.048", "4.7", "108", "1.9"],
        ["BH04-S2", "4.5", "0.79", "0.21", "0.041", "6.1", "142", "2.4"],
        ["BH06-S1", "2.0", "0.96", "0.31", "0.059", "2.8", "88",  "1.5"],
    ]
    story.append(tbl(consol_data, [20*mm, 18*mm, 14*mm, 12*mm, 12*mm, 18*mm, 18*mm, None]))
    story.append(P("Table 7 — One-dimensional consolidation test parameters.", "caption"))

    story += section("4.4 Aggressivity and pH", 2)
    story.append(P(
        "Soil pH ranged from 5.8 to 7.2 (slightly acidic to near-neutral), and total water-soluble "
        "sulfate content was less than 0.3 g/L in all samples. On the basis of these results, "
        "the ground conditions are classified as Exposure Class A2 (mild to moderate) for "
        "sulfate attack in accordance with AS 3600:2018 Table 4.3. "
        "No pyrite or acid-sulfate soils were identified; however, confirmation testing "
        "is recommended following any significant excavation into fresh rock."
    ))
    story.append(PageBreak())
    return story

# ── Groundwater ───────────────────────────────────────────────────────────────

def groundwater():
    story = []
    story += section("5. Groundwater Conditions")
    story += section("5.1 Observed Groundwater Levels", 2)
    story.append(P(
        "Groundwater was encountered during drilling in all six boreholes at depths "
        "ranging from 3.2 m (BH04) to 4.8 m (BH01) below ground surface. "
        "These initial strikes are influenced by drilling fluids and artesian pressure; "
        "stabilised water levels measured in standpipe piezometers are considered more reliable."
    ))

    gw_data = [
        ["BH No.", "Strike Depth (m bgs)", "Standpipe Installed", "Stabilised Level\n(m bgs)", "AHD Elevation (m)", "Date Measured"],
        ["BH01", "4.8", "Yes (perforated)",    "3.2", "+19.2", "28 Jan 2024"],
        ["BH02", "4.1", "Yes (piezometer)",    "2.9", "+19.2", "28 Jan 2024"],
        ["BH03", "3.9", "No (grouted)",         "—",  "—",    "—"],
        ["BH04", "3.2", "Yes (piezometer)",    "2.5", "+20.1", "28 Jan 2024"],
        ["BH05", "4.3", "No (grouted)",         "—",  "—",    "—"],
        ["BH06", "4.0", "Yes (piezometer)",    "2.7", "+19.3", "28 Jan 2024"],
    ]
    story.append(tbl(gw_data, [15*mm, 22*mm, 28*mm, 22*mm, 22*mm, None]))
    story.append(P("Table 8 — Groundwater observations. Stabilised levels measured 9 days after drilling.", "caption"))

    story += section("5.2 Seasonal and Long-Term Variability", 2)
    story.append(P(
        "The investigation was conducted during a dry period following La Niña conditions "
        "in 2022–2023. BOM long-term rainfall records indicate the site may experience "
        "seasonal groundwater fluctuations of 0.5–1.0 m. For basement design purposes, "
        "a design groundwater level of 1.5 m below existing ground surface (AHD +20.9 m) "
        "is recommended, providing a conservative allowance for wet-season and future "
        "climate variability."
    ))

    story += section("5.3 Permeability", 2)
    story.append(P(
        "Two falling-head permeability tests were performed in boreholes BH03 (at 8.0 m depth "
        "in weathered rock) and BH05 (at 5.5 m depth in residual clay). Results were:"
    ))
    story += bullet_list(
        "BH03 at 8.0 m — saturated hydraulic conductivity (ksat): 3.2 × 10⁻⁷ m/s "
        "(slightly permeable, consistent with fractured CW phyllite).",
        "BH05 at 5.5 m — ksat: 4.8 × 10⁻⁹ m/s (low permeability, consistent with residual clay).",
    )
    story.append(P(
        "These values indicate that inflows into the basement excavation will be predominantly "
        "controlled by fracture flow in the weathered rock horizon. A permanent basement "
        "waterproofing and drainage system will be required; indicative dewatering rates "
        "for the construction period are estimated at 5–15 L/min from the excavation base, "
        "subject to seasonal conditions and actual fracture intensity encountered."
    ))
    story.append(PageBreak())
    return story

# ── SPT profile ───────────────────────────────────────────────────────────────

def spt_data_section():
    story = []
    story += section("6. In-Situ Test Results")
    story += section("6.1 Standard Penetration Test (SPT) Summary", 2)
    story.append(P(
        "Corrected SPT N60 values from all boreholes are tabulated in Table 9. "
        "Values of N = 'R' indicate refusal (> 50 blows for < 300 mm penetration). "
        "The SPT profile is consistent with the stratigraphic model described in Section 3."
    ))

    spt = [
        ["Depth (m)", "BH01 N60", "BH02 N60", "BH03 N60", "BH04 N60", "BH05 N60", "BH06 N60"],
        ["0.5",  "5",  "4",  "6",  "4",  "5",  "5"],
        ["1.5",  "8",  "7",  "9",  "6",  "8",  "7"],
        ["3.0",  "12", "10", "13", "9",  "11", "10"],
        ["4.5",  "18", "15", "19", "14", "17", "16"],
        ["6.0",  "R",  "R",  "R",  "R",  "R",  "R"],
        ["7.5",  "R",  "R",  "R",  "R",  "R",  "R"],
        ["9.0",  "R",  "R",  "R",  "R",  "R",  "R"],
        ["10.5", "R",  "R",  "R",  "R",  "R",  "R"],
        ["12.0", "R",  "R",  "R",  "R",  "R",  "R"],
    ]
    story.append(tbl(spt, [22*mm, 22*mm, 22*mm, 22*mm, 22*mm, 22*mm, None]))
    story.append(P(
        "Table 9 — SPT N60 values by borehole and depth. 'R' = refusal (N > 50). "
        "Depths are to base of test interval.",
        "caption"
    ))

    story += section("6.2 DCP Results", 2)
    story.append(P(
        "Dynamic Cone Penetrometer (DCP) soundings were performed at four locations "
        "to characterise near-surface soil consistency. DCP blow counts (N10 — blows per "
        "100 mm penetration) generally increased with depth from 1–3 near the surface "
        "to 8–15 at 2.5–3.0 m depth, transitioning to refusal at approximately 3.0–4.5 m "
        "where weathered rock was encountered. This is consistent with the borehole SPT data."
    ))
    story.append(PageBreak())
    return story

# ── Rock mechanics ────────────────────────────────────────────────────────────

def rock_mechanics():
    story = []
    story += section("7. Rock Quality and Geomechanical Parameters")
    story += section("7.1 Core Recovery and RQD", 2)
    story.append(P(
        "NQ core was retrieved from the rock horizon in all six boreholes. "
        "Core recovery (TCR) and Rock Quality Designation (RQD) were logged for each "
        "core run in accordance with AS 1726:2017. Representative values by depth zone "
        "are presented in Table 10."
    ))

    rqd_data = [
        ["Depth Zone (m)", "Weathering Class", "TCR (%)", "RQD (%)", "No. Joints per m (J/m)"],
        ["5–8",   "HW/CW", "74–88",   "8–22",   "10–18"],
        ["8–12",  "CW/MW", "82–95",   "22–58",  "6–12"],
        ["12–18", "MW",    "91–98",   "52–78",  "3–7"],
        ["18–25", "MW/FR", "95–100",  "72–91",  "2–4"],
        ["25–35", "FR",    "97–100",  "85–92",  "1–3"],
    ]
    story.append(tbl(rqd_data, [30*mm, 25*mm, 22*mm, 22*mm, None]))
    story.append(P("Table 10 — Core recovery and rock quality by depth zone.", "caption"))

    story += section("7.2 Unconfined Compressive Strength (UCS)", 2)
    story.append(P(
        "Point load tests (Is50) were carried out on representative core pieces at "
        "each major weathering zone. UCS was estimated using the correlation "
        "UCS = 24 × Is50 (appropriate for foliated metamorphic rocks, per ISRM 1985). "
        "Selected UCS test results are presented in Table 11."
    ))

    ucs_data = [
        ["BH No.", "Depth (m)", "Weathering", "Is50 (MPa)", "UCS est. (MPa)", "Rock Type"],
        ["BH02", "9.0",  "CW",  "0.14", "3.4",  "Phyllite"],
        ["BH02", "14.0", "MW",  "1.82", "43.7", "Phyllite"],
        ["BH03", "12.0", "MW",  "1.95", "46.8", "Phyllite"],
        ["BH03", "20.0", "FR",  "4.12", "98.9", "Phyllite"],
        ["BH05", "18.0", "MW",  "2.04", "48.9", "Phyllite/Quartzite"],
        ["BH05", "25.0", "FR",  "4.90", "117.6","Quartzite band"],
        ["BH06", "15.0", "MW",  "1.75", "42.0", "Phyllite"],
        ["BH06", "30.0", "FR",  "4.38", "105.1","Phyllite"],
    ]
    story.append(tbl(ucs_data, [16*mm, 20*mm, 18*mm, 20*mm, 22*mm, None]))
    story.append(P("Table 11 — Point load index and estimated UCS results.", "caption"))

    story += section("7.3 Rock Mass Classification", 2)
    story.append(P(
        "Rock Mass Rating (RMR89, Bieniawski 1989) was determined for the MW and FR phyllite "
        "horizon to assist in assessing excavation behaviour and temporary support requirements "
        "for the basement. The following parameters were adopted:"
    ))
    story += bullet_list(
        "UCS rating: 12 (UCS 50–100 MPa).",
        "RQD rating: 13 (RQD 60–80%).",
        "Spacing of discontinuities: 10 (200–600 mm spacing).",
        "Condition of discontinuities: 15 (slightly rough, slightly weathered walls, aperture < 1 mm).",
        "Groundwater condition: 7 (moist/damp).",
        "Adjustment for joint orientation (excavation): −5 (unfavourable for east-facing wall).",
    )
    story.append(P(
        "Total RMR89 = 52 — Class III 'Fair Rock'. This is consistent with a stable "
        "excavation requiring local rock bolt and shotcrete support, particularly on the "
        "southeast wall where the foliation daylights at a potentially adverse angle."
    ))
    story.append(PageBreak())
    return story

# ── Seismicity and hazards ─────────────────────────────────────────────────────

def hazards():
    story = []
    story += section("8. Geohazard Assessment")
    story += section("8.1 Seismicity", 2)
    story.append(P(
        "The site is located within the Queensland seismic zone. In accordance with "
        "AS 1170.4:2007 (AMD 2018), the hazard factor for the Brisbane region is Z = 0.05. "
        "The subsurface profile corresponds to Site Sub-Class De (deep or soft soil) for "
        "the upper 5 m of the profile, transitioning to Site Sub-Class Be (rock or very stiff soil) "
        "at depth. The structural engineer should adopt appropriate spectral shape factors "
        "per AS 1170.4 Table 3.1 for the final building design."
    ))

    story += section("8.2 Liquefaction", 2)
    story.append(P(
        "The residual clay soils (Unit 2) are non-liquefiable due to their plastic fines content "
        "(PI > 15%, LL > 35%; per Boulanger & Idriss 2006 criteria). The underlying weathered "
        "and fresh rock is not susceptible to liquefaction. On this basis, liquefaction-induced "
        "settlement and lateral spreading are considered negligible design hazards for this site."
    ))

    story += section("8.3 Slope Stability and Retaining Walls", 2)
    story.append(P(
        "The proposed basement excavation will require cuts of up to 6.5 m. Given the presence "
        "of residual clay and groundwater within the excavation zone, temporary batter slopes "
        "in soil are not considered practicable. A retained system (anchored shotcrete or "
        "contiguous pile wall) will be required for all sides of the excavation deeper than 2.0 m. "
        "Detailed design should account for the adverse foliation orientation on the southeast wall "
        "(refer Section 7.3)."
    ))
    story.append(P(
        "For permanent below-grade retaining walls, lateral earth pressures should be "
        "calculated using φ'peak = 28° for residual clay and φ'peak = 34° for CW rock. "
        "An at-rest coefficient K0 = 1 − sin φ' is appropriate for non-yielding walls; "
        "active Rankine pressures may be adopted for walls with ≥ 10 mm of horizontal movement."
    ))

    story += section("8.4 Contamination Assessment", 2)
    story.append(P(
        "No evidence of contamination was observed during fieldwork (no odour, staining, "
        "visual anomalies, or PID readings above background). Historical land use is "
        "consistent with residential occupation only. A Phase 1 Environmental Site Assessment "
        "has been separately commissioned by the Client (report by EnviroScan Pty Ltd, "
        "not included in GeoStrata's scope). GeoStrata has not undertaken any formal "
        "environmental site assessment and makes no representation regarding contamination "
        "status beyond the field observations noted above."
    ))
    story.append(PageBreak())
    return story

# ── Foundation recommendations ────────────────────────────────────────────────

def foundations():
    story = []
    story += section("9. Foundation Recommendations")
    story += section("9.1 Geotechnical Model Summary", 2)
    story.append(P(
        "On the basis of the investigation, the following geotechnical model is adopted "
        "for foundation design:"
    ))

    gm_data = [
        ["Parameter", "Unit 2 — Residual Clay", "Unit 3 — CW/HW Rock", "Unit 4 — MW/FR Rock"],
        ["Bulk unit weight (γ, kN/m³)", "18.5", "20.0", "26.0"],
        ["Cohesion — drained (c', kPa)", "5",   "15",   "—"],
        ["Friction angle — drained (φ')", "24°", "30°",  "—"],
        ["Undrained shear strength (Cu, kPa)", "30–80", "> 200 (equiv)", "—"],
        ["Rock friction angle (φr, degrees)", "—", "—", "35–40°"],
        ["Hoek-Brown mi", "—", "—", "7"],
        ["Geological Strength Index (GSI)", "—", "45–55", "60–75"],
        ["Young's modulus (Erm, MPa)", "20–50", "200–500", "5,000–15,000"],
        ["Poisson's ratio (ν)", "0.35", "0.30", "0.25"],
    ]
    story.append(tbl(gm_data, [55*mm, 35*mm, 35*mm, None]))
    story.append(P("Table 12 — Geotechnical design parameters.", "caption"))

    story += section("9.2 Deep Foundation Design (Bored Piers)", 2)
    story.append(P(
        "End-bearing bored piers socketed into MW phyllite are recommended as the primary "
        "foundation system. Pier diameters of 450 mm, 600 mm, and 900 mm are anticipated "
        "to accommodate column loads from 1,500 kN to 12,000 kN."
    ))
    story.append(P(
        "Socket design parameters for MW phyllite (UCS 42–68 MPa, RQD 52–78%): "
        "Unit skin friction (fs) = 0.45 MPa; unit base resistance (qb) = 6.5 MPa. "
        "A minimum socket length of 3 × pier diameter (3D) is required, with a minimum "
        "absolute length of 1.5 m in MW material verified by RPEQ inspection."
    ))
    story.append(P(
        "Settlement under SLS loads is estimated at 3–8 mm (elastic shortening + socket "
        "deformation). Differential settlement between adjacent piers is expected to be "
        "< 5 mm, acceptable for the proposed structural system."
    ))

    story += section("9.3 Basement and Raft Design", 2)
    story.append(P(
        "The two basement levels will be excavated into CW/MW rock. The base slab is "
        "recommended to bear directly on prepared rock surface (all loose material removed, "
        "inspected by RPEQ) using a lean concrete blinding (50 mm, 10 MPa). "
        "An upward groundwater pressure equivalent to a head of 4.5 m above base slab "
        "(design groundwater level AHD +20.9 m, slab underside at AHD +16.4 m) must be "
        "resisted by ballast, piles, or ground anchors — designer to confirm."
    ))

    story += section("9.4 Temporary Works — Excavation Support", 2)
    story.append(P(
        "Temporary retention of the 6.0–6.5 m excavation is required on all boundaries "
        "where adjacent structures or roads exist within one excavation depth (6.5 m) "
        "of the cut face. The following approach is recommended:"
    ))
    story += bullet_list(
        "North boundary (Sandgate Road): Contiguous bored pile wall (450 mm dia., "
        "150 mm pitch) with two rows of temporary ground anchors (strand tendons, "
        "design load 400–600 kN per anchor).",
        "East boundary (Baringa Street): As per north boundary.",
        "South and west boundaries (residential): Shotcrete on rock face with "
        "pattern rock bolts (25 mm dia. Dywidag, 3.0 m length, 1.5 × 1.5 m grid); "
        "monitoring prisms at 5 m spacing throughout excavation.",
    )
    story.append(P(
        "Ground movement monitoring (optical survey + inclinometers at BH02 and BH04 "
        "locations) is required during excavation. Alert thresholds: 10 mm horizontal "
        "movement. Action threshold: 20 mm. Design to comply with AS 4678:2002."
    ))
    story.append(PageBreak())
    return story

# ── Construction notes ────────────────────────────────────────────────────────

def construction_notes():
    story = []
    story += section("10. Construction Recommendations and Specifications")

    story += section("10.1 Filling and Site Preparation", 2)
    story.append(P(
        "All existing fill, topsoil, and deleterious material (Unit 1) must be removed "
        "to natural soil or rock. Any areas of unexpected soft or loose material revealed "
        "during excavation must be reported to the geotechnical engineer for assessment "
        "prior to proceeding. Filling within the building footprint (if required) must use "
        "approved granular material (CBR ≥ 20%, PI ≤ 12%) compacted to ≥ 98% Standard "
        "Proctor (AS 1289.5.1.1), tested at maximum 300 mm lifts."
    ))

    story += section("10.2 Concrete Specifications", 2)
    story += bullet_list(
        "Exposure Class A2 per AS 3600:2018 applies to buried concrete elements in contact "
        "with ground (basement walls, piers, base slab).",
        "Minimum concrete strength: N32 (32 MPa at 28 days) for all below-grade elements.",
        "Maximum water/cement ratio: 0.50.",
        "Minimum cover: 45 mm to reinforcement for buried elements; 75 mm at pier base.",
        "Type GB (general-purpose blended) cement is acceptable given low sulfate levels; "
        "confirm with concrete supplier's mix design.",
    )

    story += section("10.3 Dewatering", 2)
    story.append(P(
        "A dewatering strategy must be prepared by the contractor prior to excavation "
        "below the groundwater table (approximately El. +19.5 m AHD). Based on the "
        "permeability testing, well-point or sump pumping is expected to be adequate "
        "for the soil horizon; vacuum well-points or relief wells may be required "
        "if fracture flows in rock exceed sump capacity. Treated groundwater may be "
        "discharged to stormwater subject to Brisbane City Council permit conditions."
    ))

    story += section("10.4 Rock Excavation", 2)
    story.append(P(
        "MW and FR phyllite is anticipated to require hydraulic rock hammer (pecking) "
        "or controlled blasting for excavation. Given the proximity to adjacent structures, "
        "non-explosive expansive demolition agents (NEDA) or diamond wire sawing should "
        "be considered within 3 m of existing buildings. A pre-construction dilapidation "
        "survey of all adjoining structures is strongly recommended."
    ))
    story.append(P(
        "All rock excavation works must be supervised by an RPEQ geotechnical engineer "
        "who should confirm the founding level and rock quality for each pier socket "
        "before concreting. A field logging program (rock socket inspection records) "
        "must be maintained and submitted to the structural engineer."
    ))
    story.append(PageBreak())
    return story

# ── Limitations ───────────────────────────────────────────────────────────────

def limitations():
    story = []
    story += section("11. Limitations and Qualifications")
    story.append(P(
        "This report has been prepared for the specific purpose described in Section 1.2 "
        "and for the use of Meridian Developments Pty Ltd. GeoStrata Consulting Engineers "
        "accepts no responsibility for use of this report by any other party or for any "
        "purpose other than that for which it was prepared."
    ))
    story.append(P(
        "Subsurface investigations by their nature reveal conditions only at the specific "
        "borehole locations and at the time of drilling. Conditions between boreholes are "
        "interpolated on the basis of engineering judgement and may differ from those "
        "actually encountered during construction. The contractor must report any unexpected "
        "conditions to the geotechnical engineer immediately."
    ))
    story += bullet_list(
        "Design parameters are geotechnical recommendations only. Structural design must "
        "be carried out by a qualified structural engineer registered as an RPEQ in Queensland.",
        "Foundation capacities stated herein are indicative. Final design requires detailed "
        "calculations by an RPEQ incorporating project-specific load combinations.",
        "This report does not address environmental or contamination matters except as "
        "incidentally observed during geotechnical fieldwork.",
        "Groundwater levels should be re-assessed if construction is delayed by more than "
        "12 months from the date of this report.",
        "GeoStrata accepts no liability for reliance on this report by parties other than "
        "the named Client without prior written consent.",
    )
    story.append(SP(10))
    story.append(P(
        "DISCLAIMER — This is a geotechnical data report, not a structural design, "
        "compliance certification, regulatory approval, or a determination of any contractual "
        "obligation. All figures, depths, and capacities stated herein must be independently "
        "verified by the project RPEQ before adoption in design or construction.",
        "disclaimer"
    ))
    story.append(PageBreak())
    return story

# ── References ────────────────────────────────────────────────────────────────

def references():
    story = []
    story += section("12. References")
    refs = [
        "AS 1170.4:2007 (AMD 2, 2018) — Structural design actions, Part 4: Earthquake actions in Australia.",
        "AS 1289 — Methods of testing soils for engineering purposes (various parts).",
        "AS 1726:2017 — Geotechnical site investigations.",
        "AS 2870:2011 — Residential slabs and footings — Construction.",
        "AS 3600:2018 — Concrete structures.",
        "AS 4133 — Methods of testing rocks for engineering purposes (various parts).",
        "AS 4678:2002 — Earth-retaining structures.",
        "Bieniawski, Z.T. (1989). Engineering Rock Mass Classifications. Wiley, New York.",
        "Boulanger, R.W. & Idriss, I.M. (2006). Liquefaction susceptibility criteria for silts and clays. "
        "Journal of Geotechnical and Geoenvironmental Engineering, 132(11), 1413–1426.",
        "Hoek, E. & Brown, E.T. (1997). Practical estimates of rock mass strength. "
        "International Journal of Rock Mechanics and Mining Sciences, 34(8), 1165–1186.",
        "ISRM (1985). Suggested method for determining point load strength. "
        "International Journal of Rock Mechanics and Mining Sciences, 22(2), 51–60.",
        "Paci Geotech (2018). Preliminary Geotechnical Assessment, 88–96 Sandgate Road, Clayfield. "
        "Report PG-2018-0041. [Previous investigation — shallow scope only.]",
        "Standards Australia (2017). HB 105:2017 — Guide to the use of rock testing methods.",
    ]
    for ref in refs:
        story.append(P(f"• {ref}", "bullet"))
    story.append(PageBreak())
    return story

# ── Appendix listing ──────────────────────────────────────────────────────────

def appendices():
    story = []
    story += section("Appendices")
    story.append(P(
        "The following appendices form part of this report. "
        "Appendix documents are bound separately (electronic files).",
        "body"
    ))
    app_data = [
        ["Appendix", "Contents", "No. Pages"],
        ["A", "Site plan and borehole location plan (1:500)",                      "2"],
        ["B", "Borehole logs — BH01 through BH06 (AS 1726 format)",              "24"],
        ["C", "DCP sounding records — DCP01 through DCP04",                       "8"],
        ["D", "Laboratory test certificates (NATA-endorsed)",                      "34"],
        ["E", "Piezometer installation records and groundwater monitoring data",   "6"],
        ["F", "Rock core photography — BH01 through BH06",                        "18"],
        ["G", "Geotechnical section drawings — Sections A-A', B-B', C-C'",        "6"],
        ["H", "Driller's daily field reports",                                    "12"],
        ["I", "Equipment calibration and energy measurement records",              "4"],
    ]
    story.append(tbl(app_data, [20*mm, 115*mm, None]))
    story.append(P("Note: Appendix documents are not included in this synthetic test file.", "caption"))
    return story

# ── Page templates ────────────────────────────────────────────────────────────

def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    # Header rule
    canvas.setStrokeColor(DARK_BLUE)
    canvas.setLineWidth(1.0)
    canvas.line(MARGIN, h - 14*mm, w - MARGIN, h - 14*mm)
    # Header text
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(MARGIN, h - 11*mm, "GeoStrata Consulting Engineers | Report No. GSC-2024-0317 | Rev C — Final")
    canvas.drawRightString(w - MARGIN, h - 11*mm, "COMMERCIAL IN CONFIDENCE")
    # Footer rule
    canvas.setStrokeColor(MID_GREY)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 12*mm, w - MARGIN, 12*mm)
    # Footer text
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#888888"))
    canvas.drawString(MARGIN, 8*mm, "88–96 Sandgate Road, Clayfield QLD 4011 — Geotechnical Investigation")
    canvas.drawCentredString(w / 2, 8*mm, f"Page {doc.page}")
    canvas.drawRightString(w - MARGIN, 8*mm, "GeoStrata Consulting Engineers Pty Ltd  ABN 55 123 456 789")
    canvas.restoreState()

def on_first_page(canvas, doc):
    pass  # Cover page — no header/footer

# ── Build ─────────────────────────────────────────────────────────────────────

def build():
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=22*mm, bottomMargin=18*mm,
        title="Geotechnical Investigation Report — 88-96 Sandgate Road Clayfield",
        author="GeoStrata Consulting Engineers (Synthetic)",
        subject="Geotechnical Investigation — Mixed-Use Development",
        creator="GeoStrata / gen_geotechnical_report.py",
    )

    story = []
    story += cover_page()
    story += document_control()
    story += executive_summary()
    story += site_description()
    story += fieldwork()
    story += stratigraphy()
    story += laboratory()
    story += groundwater()
    story += spt_data_section()
    story += rock_mechanics()
    story += hazards()
    story += foundations()
    story += construction_notes()
    story += limitations()
    story += references()
    story += appendices()

    # First page uses blank template (cover), rest use header/footer
    doc.build(
        story,
        onFirstPage=on_first_page,
        onLaterPages=on_page,
    )
    print(f"Generated: {OUT}  ({OUT.stat().st_size / 1024:.1f} KB)")

if __name__ == "__main__":
    build()

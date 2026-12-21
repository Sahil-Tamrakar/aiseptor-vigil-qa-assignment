from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]

PART_A = [
    ["TC-01", "OK", "2.3.2, 2.3.3, 2.5.3", "", ""],
    ["TC-02", "DUPLICATE", "2.5.3 d", "Same behavior as TC-01; only OS differs.", ""],
    ["TC-03", "WRONG", "2.2.1", "10:15:00 IST is exactly the closed join-window endpoint.", "403 JOIN_WINDOW_CLOSED"],
    ["TC-04", "WRONG", "2.2.2, 2.2.3", "Exam is FIXED_END, not FULL_DURATION.", "201; clock_started_at 2027-01-20T04:42:00Z; ends_at 2027-01-20T05:30:00Z"],
    ["TC-05", "WRONG", "2.5.1", "Retry of identical join returns 200, not 201.", "200; same attempt_id; no duplicate"],
    ["TC-06", "WRONG", "2.3.2, 2.3.3, 2.3.5", "Window starts after 30-second disconnect mark, not at heartbeat.", "200; ACTIVE; count 1; remaining 2"],
    ["TC-07", "WRONG", "2.3.3, 2.3.5", "4.1.3 has a 120-second window; 10:44 is too late.", "409 ATTEMPT_CLOSED; state AUTO_SUBMITTED"],
    ["TC-08", "WRONG", "2.3.4", "Exam clock and ends_at do not move.", "200; ACTIVE; ends_at 2027-01-20T05:30:00Z"],
    ["TC-09", "WRONG", "2.5.3 a", "The original token is invalid after rotation.", "401 REJOIN_TOKEN_INVALID"],
    ["TC-10", "WRONG", "2.5.3 note 2", "Replay within 10 seconds is replay-safe.", "200; same 200 response; count unchanged"],
    ["TC-11", "OK", "2.4, 2.5.3 note 3", "", ""],
    ["TC-12", "OK", "2.5.3 b", "", ""],
    ["TC-13", "WRONG", "2.5.3 d", "Mismatch does not increment count or reduce remaining.", "403 DEVICE_MISMATCH; state/count unchanged"],
    ["TC-14", "WRONG", "2.3.2, 2.3.3", "A 40-second outage exceeds the 30-second threshold.", "409 RESUME_REQUIRED"],
    ["TC-15", "OK", "2.5 note 1", "", ""],
    ["TC-16", "WRONG", "2.3.5", "Rejoin at 11:00:20 is after ends_at.", "409 ATTEMPT_CLOSED; state AUTO_SUBMITTED"],
    ["TC-17", "UNCLEAR", "2.3.6", "\"No data is lost\" has no measurable spec rule.", "Ask for answer-persistence/retry acceptance criteria"],
    ["TC-18", "OK", "2.4, 2.5.3 c", "", ""],
    ["TC-19", "UNCLEAR", "2.3.2, 2.3.3", "Exact threshold behavior and processing order are unspecified.", "Ask for boundary/processing rule"],
    ["TC-20", "OK", "2.4, 2.5.3 d", "", ""],
]

PART_B = [
    ["Successful join/rejoin", "RESET 04:00Z; join 04:25Z; network-down 04:50Z; rejoin 04:52Z", "200; ACTIVE; count 1; remaining 2", "PASS"],
    ["Rejoin window", "Join 04:25Z; network-down 05:00Z; rejoin 05:05:31Z", "409 ATTEMPT_CLOSED; state AUTO_SUBMITTED", "PASS"],
    ["Rotation/replay", "Network-down 04:50Z; rejoin 04:50:20Z; replay 04:50:25Z", "Both 200; count unchanged", "PASS"],
    ["Device mismatch", "Rejoin from laptop-B at 04:50:20Z", "403 DEVICE_MISMATCH", "PASS"],
    ["Rejoin limit", "Three rejoins 04:50:31Z/04:51:31Z/04:52:31Z; fourth 04:54:01Z", "First three 200; fourth 423 ATTEMPT_LOCKED", "PASS"],
    ["Terminal attempt", "Terminate 04:50Z; rejoin 04:50:10Z", "409 ATTEMPT_CLOSED; state TERMINATED", "PASS"],
]

MISSING = [
    ["MISSING-01", "Replay-safe rejoin does not increment or rotate again", "200 replay; count unchanged", "2.5.3 note 2"],
    ["MISSING-02", "Rejoin limit changes attempt to LOCKED", "423 ATTEMPT_LOCKED", "2.5.3 c"],
    ["MISSING-03", "Rejoin terminal attempt", "409 ATTEMPT_CLOSED; terminal state in details", "2.5.3 e"],
]


def read_md(name):
    return (ROOT / "report" / name).read_text(encoding="utf-8")


def build_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.7)
    sec.bottom_margin = Inches(0.7)
    title = doc.add_heading("Aiseptor Vigil QA Assignment", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Senior QA Engineer - Final Report")
    doc.add_paragraph("Execution date: 21 December 2026")

    doc.add_heading("Part A - Test Case Review", 1)
    table = doc.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Case", "Verdict", "Spec", "What's Wrong", "Corrected Expected Result"]
    for i, text in enumerate(headers):
        table.rows[0].cells[i].text = text
    for row in PART_A:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text
    table.style = "Table Grid"

    doc.add_heading("Additional Missing Cases", 2)
    mt = doc.add_table(rows=1, cols=4)
    mt.style = "Table Grid"
    for i, text in enumerate(["ID", "Title", "Expected", "Spec"]):
        mt.rows[0].cells[i].text = text
    for row in MISSING:
        cells = mt.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text

    doc.add_heading("Part B - Sandbox Execution", 1)
    bt = doc.add_table(rows=1, cols=4)
    bt.style = "Table Grid"
    for i, text in enumerate(["Case", "Requests", "Actual", "Result"]):
        bt.rows[0].cells[i].text = text
    for row in PART_B:
        cells = bt.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text
    doc.add_paragraph("Six sandbox tests passed. No genuine bug was found.")

    doc.add_heading("Part C - Bug Reports", 1)
    doc.add_paragraph(read_md("part_c_bug_reports.md"))

    doc.add_heading("Part D - AI Usage", 1)
    doc.add_paragraph(read_md("part_d_ai_usage.md"))
    doc.save(ROOT / "report" / "Aiseptor_QA_Final_Report.docx")


def build_pdf():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CenterTitle", parent=styles["Title"], alignment=TA_CENTER))
    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=6.5,
        leading=8,
        spaceAfter=0,
    )
    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=table_cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
    light_table_header_style = ParagraphStyle(
        "LightTableHeader",
        parent=table_cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#173A56"),
    )

    def paragraph_table(rows, header_style=table_header_style):
        return [
            [
                Paragraph(escape(str(value)), header_style if row_index == 0 else table_cell_style)
                for value in row
            ]
            for row_index, row in enumerate(rows)
        ]

    doc = SimpleDocTemplate(
        str(ROOT / "report" / "Aiseptor_QA_Final_Report.pdf"),
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    story = [
        Paragraph("Aiseptor Vigil QA Assignment", styles["CenterTitle"]),
        Paragraph("Senior QA Engineer - Final Report", styles["Heading2"]),
        Spacer(1, 10),
        Paragraph("Part A - Test Case Review", styles["Heading1"]),
    ]
    data = [["Case", "Verdict", "Spec", "What's Wrong", "Correction"]]
    data += PART_A
    table = Table(paragraph_table(data), repeatRows=1, colWidths=[34, 58, 68, 174, 188])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([table, Spacer(1, 12), Paragraph("Additional Missing Cases", styles["Heading2"])])
    story.append(Table(paragraph_table([["ID", "Title", "Expected", "Spec"]] + MISSING,
                                       header_style=light_table_header_style),
                       repeatRows=1,
                       colWidths=[55, 200, 190, 75],
                       style=TableStyle([
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                           ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                       ])))

    story.extend([PageBreak(), Paragraph("Part B - Sandbox Execution", styles["Heading1"])])
    bdata = [["Case", "Requests", "Actual", "Result"]] + PART_B
    btable = Table(paragraph_table(bdata), repeatRows=1, colWidths=[90, 210, 165, 55])
    btable.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([btable, Spacer(1, 8),
                  Paragraph("Six sandbox tests passed. No genuine bug was found.", styles["Normal"]),
                  PageBreak(), Paragraph("Part C - Bug Reports", styles["Heading1"])])

    c_text = read_md("part_c_bug_reports.md")
    for block in c_text.split("\n\n"):
        if block.startswith("#"):
            continue
        story.append(Paragraph(block.replace("\n", "<br/>"), styles["Normal"]))
        story.append(Spacer(1, 6))

    story.extend([PageBreak(), Paragraph("Part D - AI Usage", styles["Heading1"])])
    d_text = read_md("part_d_ai_usage.md")
    for block in d_text.split("\n\n"):
        if block.startswith("#"):
            continue
        story.append(Paragraph(block.replace("\n", "<br/>"), styles["Normal"]))
        story.append(Spacer(1, 6))

    doc.build(story)


if __name__ == "__main__":
    build_docx()
    build_pdf()

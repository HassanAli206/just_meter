"""Build editable FYP documents from the current module scorecard.

Run: python docs/fyp/build_submission_docs.py
"""
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
STATUS = ROOT / "docs" / "modules" / "implementation-status.md"


def module_rows():
    rows = []
    for line in STATUS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| 9."):
            continue
        fields = [part.strip() for part in line.strip("|").split("|")]
        if len(fields) != 6 or not fields[0][2:].isdigit():
            continue
        number, name, state, percent, implemented, remaining = fields
        rows.append((f"{number} {name}",
                     f"Current: {implemented}. Remaining: {remaining}."))
    if len(rows) != 18:
        raise RuntimeError(f"Expected 18 modules; found {len(rows)}")
    return rows


def style(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.left_margin = section.right_margin = Inches(.7)
    section.top_margin = section.bottom_margin = Inches(.7)
    doc.styles["Normal"].font.name = "Aptos"
    doc.styles["Normal"].font.size = Pt(9)
    for key in ("Title", "Heading 1", "Heading 2"):
        doc.styles[key].font.color.rgb = RGBColor(30, 58, 95)


def table(doc, headings, records):
    grid = doc.add_table(rows=1, cols=len(headings))
    grid.style = "Light Shading Accent 1"
    for cell, heading in zip(grid.rows[0].cells, headings):
        cell.text = heading
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for record in records:
        for cell, value in zip(grid.add_row().cells, record):
            cell.text = value
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(2)
                for run in para.runs:
                    run.font.size = Pt(8)
    doc.add_paragraph()


def build_module_doc(rows):
    doc = Document(); style(doc)
    doc.add_heading("FYP Module Document", 0)
    table(doc, ["Project Title", "GovTrack: Government Vehicle Monitoring and Compliance"], [])
    table(doc, ["Supervisor Name", "____________________________"], [])
    table(doc, ["Co-Supervisor Name", "____________________________"], [])
    doc.add_heading("Group Information", 1)
    table(doc, ["Roll Number", "Student Name"], [
        ("232471", "Ayesha (confirm official full name)"),
        ("____________", "____________________________"),
        ("____________", "____________________________"),
    ])
    doc.add_heading("Modules and Deliverables", 1)
    doc.add_paragraph("Original 18-module scope. Current prototype behavior and remaining work are shown separately as of 10 December 2026.")
    table(doc, ["Module's Name", "Module Description with Deliverables"], rows)
    doc.add_paragraph("Respected Evaluator, please record any recommended improvement or suggested new module below.")
    table(doc, ["Evaluator's Name", "Suggestions"], [
        ("________________", "____________________________________________________________\n____________________________________________________________")
    ])
    doc.add_paragraph("Supervisor Signature: ____________________    FYP Committee Member Signature: ____________________")
    path = OUT / "GovTrack_FYP_Module_Document.docx"
    doc.save(path)
    return path


def build_report(rows):
    doc = Document(); style(doc)
    doc.add_heading("GovTrack: Previous Demo Remarks and Actions Taken", 0)
    doc.add_paragraph("FYP progress report | 10 December 2026")
    doc.add_heading("1. Project Introduction", 1)
    doc.add_paragraph("GovTrack is an academic prototype for government vehicle monitoring and compliance review. A registered camera or recorded upload provides frames; YOLO11 detects vehicles, FastALPR produces plate candidates, and uncertain identity goes to human review. Accepted registry matches can feed compliance, risk, evidence and case workflows. A sighting does not establish misuse or personal liability.")
    doc.add_paragraph("The system uses a React/Vite interface, FastAPI backend, PostgreSQL database and Docker Compose services. This report follows the original 18-module scope; the revised Scope v2 remains a separate proposal.")
    doc.add_heading("2. Modules", 1)
    table(doc, ["Module", "Current deliverable and remaining gap"], rows)
    doc.add_heading("3. Previous Demo Remarks and Response", 1)
    doc.add_paragraph("The supplied cropped screenshot clearly shows Dr. Arifullah's numbered remarks. The team clarified the last remark and evaluator name. The earlier 20% was a previous panel remark, not a current measured result.")
    remarks = [
        ("Dr. Arifullah", "Detection system needs improvement.", "Improved camera admission, live/mobile/video ingestion, detector/ANPR handoff and manual review. Labelled field accuracy for detection and OCR is still not measured.", "Partly addressed"),
        ("Dr. Arifullah", "Implementation just 20 percent.", "Integrated the original-scope modules and recorded an internal requirement-coverage estimate of 66.5/90 (73.9%). This is not an official panel score or production-readiness measure.", "Progress documented"),
        ("Dr. Arifullah", "Predictive Analytics Engine is main contribution; focus on an AI algorithm.", "Built an explainable, read-only misuse watch from confirmed incidents, recurrence and trends. It is rule-based; a trained model and evaluation remain open.", "Partial"),
        ("Dr. Arifullah", "No dataset defined.", "Documented the collection and evaluation plan. No permissioned labelled corpus, manifest, train/test split or measured model result has been produced.", "Open"),
        ("Mustabshera Fatima", "Repeated modules and weak database.", "Mapped distinct responsibilities across all 18 modules. PostgreSQL now provides relational records, constraints, migrations, source history and isolated database tests. Incident-count overlap and a database-plus-images restore drill remain open.", "Partly addressed"),
        ("Teacher not visible", "Partially visible: ‘… it more user-friendly.’", "Cleaned the responsive camera/scanner and evidence views. Full wording and evaluator are not visible in the supplied crop; no formal usability study is recorded.", "Partly addressed"),
    ]
    table(doc, ["Teacher", "Remark", "Action taken and remaining work", "Status"], remarks)
    doc.add_heading("4. Dataset and AI Evaluation Plan", 1)
    for item in [
        "Secure permissioned, representative local-road footage with documented access and retention.",
        "Label vehicle boxes, physical passages, plate boxes and exact plate text; include day/night, distance, glare and unreadable cases.",
        "Use camera/time/vehicle-separated train and test splits. Record uncertainty and reviewer agreement.",
        "Report vehicle precision/recall, passage recall, exact OCR read rate, false reads, latency, and predictive false-alert/calibration measures against the rule-based baseline.",
    ]:
        doc.add_paragraph(item, style="List Bullet")
    doc.add_paragraph("This plan is pending; no trained predictive model or measured local-plate accuracy is claimed.")
    doc.add_heading("5. Verification and Remaining Work", 1)
    doc.add_paragraph("The latest recorded isolated PostgreSQL regression passed 195/195 backend tests, and the frontend production build passed. These validate software behavior on test fixtures, not field-camera accuracy. Before the panel demo, rehearse the browser flow, evaluate permissioned labelled footage, verify policy assumptions and perform a database-plus-image recovery check.")
    doc.add_heading("6. Sources and Unverified Details", 1)
    doc.add_paragraph("The module-sheet format follows the supplied three-page sample PDF. Remarks come from the cropped screenshot and the team's clarification naming Mustabshera Fatima. Implementation descriptions come from the repository status and module guides. Confirm official names, supervisors and signatures before submission.")
    path = OUT / "GovTrack_Previous_Demo_Remarks_Action_Report.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    data = module_rows()
    print(build_module_doc(data))
    print(build_report(data))

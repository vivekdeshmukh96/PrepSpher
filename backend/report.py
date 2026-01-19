import os
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet

# 📁 Directory for reports
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(BASE_DIR, "reports")
os.makedirs(REPORT_DIR, exist_ok=True)


def build_report(session):
    evaluations = session.get("evaluations", [])

    def avg(key):
        if not evaluations:
            return 0.0
        return round(sum(e.get(key, 0) for e in evaluations) / len(evaluations), 2)

    return {
        "scores": {
            "technical": avg("technical"),
            "fluency": avg("fluency"),
            "confidence": avg("confidence")
        },
        "conversation": evaluations  # 🔥 FULL CONVERSATION
    }


def generate_pdf(report, filename="interview_report.pdf"):
    file_path = os.path.join(REPORT_DIR, filename)

    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(file_path)

    content = []

    # ---------- TITLE ----------
    content.append(Paragraph("<b>AI Interview Evaluation Report</b>", styles["Title"]))
    content.append(Spacer(1, 20))

    # ---------- OVERALL SCORES ----------
    content.append(Paragraph("<b>Overall Scores</b>", styles["Heading2"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph(
        f"Technical Knowledge: <b>{report['scores']['technical']}</b>", styles["Normal"]
    ))
    content.append(Paragraph(
        f"Fluency: <b>{report['scores']['fluency']}</b>", styles["Normal"]
    ))
    content.append(Paragraph(
        f"Confidence: <b>{report['scores']['confidence']}</b>", styles["Normal"]
    ))

    content.append(PageBreak())

    # ---------- DETAILED CONVERSATION ----------
    content.append(Paragraph("<b>Interview Conversation & Evaluation</b>", styles["Heading2"]))
    content.append(Spacer(1, 15))

    for idx, entry in enumerate(report["conversation"], start=1):
        content.append(Paragraph(
            f"<b>Q{idx}. {entry['question']}</b>",
            styles["Normal"]
        ))
        content.append(Spacer(1, 6))

        content.append(Paragraph(
            f"<i>Student Answer:</i> {entry['transcript']}",
            styles["Normal"]
        ))
        content.append(Spacer(1, 6))

        content.append(Paragraph(
            f"Technical Score: <b>{entry['technical']}</b>",
            styles["Normal"]
        ))
        content.append(Paragraph(
            f"Fluency Score: <b>{entry['fluency']}</b>",
            styles["Normal"]
        ))
        content.append(Paragraph(
            f"Confidence Score: <b>{entry['confidence']}</b>",
            styles["Normal"]
        ))
        content.append(Spacer(1, 6))

        feedback_text = entry.get("feedback", {}).get("summary", "No feedback available.")
        content.append(Paragraph(
            f"<b>AI Feedback:</b> {feedback_text}",
            styles["Normal"]
        ))

        content.append(Spacer(1, 20))

    doc.build(content)
    return file_path

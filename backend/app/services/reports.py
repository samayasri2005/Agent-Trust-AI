from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.schemas.analysis import AnalysisResponse


def build_pdf_report(analysis: AnalysisResponse) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title=f"{analysis.architecture.name} Security Report")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("AgentTrust AI Security Report", styles["Title"]),
        Paragraph(analysis.architecture.name, styles["Heading2"]),
        Spacer(1, 12),
    ]

    risk_rows = [["Agent", "Score", "Severity", "Tool", "Guardrail", "Red Team", "Comm"]]
    for score in analysis.agent_risk_scores:
        risk_rows.append(
            [
                score.agent_name,
                f"{score.composite_score:.1f}",
                score.severity,
                f"{score.tool_risk:.1f}",
                f"{score.guardrail_risk:.1f}",
                f"{score.red_team_risk:.1f}",
                f"{score.communication_risk:.1f}",
            ]
        )

    table = Table(risk_rows, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111827")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([Paragraph("Agent Risk Rankings", styles["Heading2"]), table, Spacer(1, 12)])

    story.append(Paragraph("Findings", styles["Heading2"]))
    for finding in analysis.findings:
        story.append(Paragraph(f"{finding.severity.upper()}: {finding.title}", styles["Heading3"]))
        story.append(Paragraph(finding.explanation, styles["BodyText"]))
        story.append(Paragraph(f"Mitigation: {finding.mitigation}", styles["BodyText"]))
        story.append(Spacer(1, 8))

    story.append(Paragraph("Security Recommendations", styles["Heading2"]))
    for recommendation in analysis.recommendations:
        story.append(Paragraph(f"- {recommendation}", styles["BodyText"]))

    doc.build(story)
    return buffer.getvalue()


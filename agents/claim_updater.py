from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def update_document(original_text: str,claim_statement,updated_claim, evaluated_claims, output_path: str):
    doc = SimpleDocTemplate(output_path)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Original Document", styles['h1']))
    story.append(Paragraph(original_text, styles['Normal']))
    story.append(Spacer(1, 24))

    story.append(Paragraph("Claim Verification Results", styles['h1']))
    story.append(Paragraph(f"Final credibility score: {evaluated_claims['final_credibility_score']}", styles['h3']))
    story.append(Paragraph(f"Claim Statement: {claim_statement}", styles['h3']))

    story.append(Paragraph("Evaluated Sources", styles['h3']))
    for claim in evaluated_claims['analyzed_evidence']:


        story.append(Paragraph(f"<b>Source:</b> {claim['source']}", styles['Normal']))
        story.append(Paragraph(f"<b>Stance:</b> {claim['stance']}",styles['Normal']))

        content = getattr(claim['reasoning'], "content", "")

        story.append(Paragraph(f"<b>Reasoning:</b> {claim['reasoning']}", styles['Normal']))
        story.append(Paragraph(f"<b>Credibility:</b> {claim['credibility']:.2f}", styles['Normal']))
        story.append(Paragraph(f"<b>source_weight:</b> {claim['source_weight']}", styles['Normal']))
        story.append(Paragraph(f"<b>similarity:</b> {claim['similarity']}", styles['Normal']))

        story.append(Spacer(1, 18))

    story.append(Paragraph("Updated claim", styles['h1']))
    story.append(Paragraph(updated_claim, styles['Normal']))

    doc.build(story)



"""Generate synthetic Queensland construction document PDFs for testing.
All data is entirely fictional. Never use real client documents.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

OUT = Path(__file__).parent


def _canvas(filename: str) -> canvas.Canvas:
    return canvas.Canvas(str(OUT / filename), pagesize=A4)


def make_progress_claim() -> None:
    c = _canvas("synthetic_progress_claim.pdf")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "PROGRESS CLAIM No. 5")
    c.setFont("Helvetica", 11)
    c.drawString(
        50, 762, "QBCC Form 3 — Building Industry Fairness Act 2017 (Qld)")
    c.drawString(50, 740, "From:  BuildRight Pty Ltd   ABN: 12 345 678 901")
    c.drawString(
        50, 725, "To:    Apex Constructions Pty Ltd   ABN: 98 765 432 100")
    c.drawString(
        50, 705, "Project:  Riverside Apartments, 42 River St, Brisbane QLD 4000")
    c.drawString(50, 690, "Contract No:  APC-2024-017")
    c.drawString(50, 672, "Claim Date:  30 May 2026")
    c.drawString(50, 657, "Claim Period: 1 May 2026 to 31 May 2026")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 635, "Payment Claim Summary")
    c.setFont("Helvetica", 11)
    c.drawString(50, 618, "Work Completed to Date:           $320,000.00")
    c.drawString(50, 603, "Previously Claimed:               $270,000.00")
    c.drawString(50, 588, "This Claim (ex GST):              $50,000.00")
    c.drawString(50, 573, "Retention (5% of this claim):     $2,500.00")
    c.drawString(50, 558, "GST (10%):                        $4,750.00")
    c.drawString(50, 543, "Total Amount Claimed (inc GST):   $52,250.00")
    c.drawString(
        50, 523, "Supporting documentation: Schedule of values, site photos.")
    c.drawString(
        50, 508, "The subcontractor declares all workers and sub-subcontractors have been paid.")
    c.save()
    print("Written: synthetic_progress_claim.pdf")


def make_tax_invoice() -> None:
    c = _canvas("synthetic_tax_invoice.pdf")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "TAX INVOICE")
    c.setFont("Helvetica", 11)
    c.drawString(50, 762, "Invoice No:  INV-2026-0042")
    c.drawString(50, 747, "Date:  15 June 2026")
    c.drawString(
        50, 727, "From:  Steelwork Solutions Pty Ltd   ABN: 55 111 222 333")
    c.drawString(50, 712, "To:    BuildRight Pty Ltd   ABN: 12 345 678 901")
    c.drawString(
        50, 692, "Description: Supply and install structural steel, Level 3")
    c.drawString(
        50, 677, "Project:  Riverside Apartments, 42 River St, Brisbane")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 657, "Line Items")
    c.setFont("Helvetica", 11)
    c.drawString(50, 640, "Structural steel supply:    $28,000.00")
    c.drawString(50, 625, "Installation labour:        $12,000.00")
    c.drawString(50, 605, "Subtotal (ex GST):          $40,000.00")
    c.drawString(50, 590, "GST (10%):                   $4,000.00")
    c.drawString(50, 575, "Total Amount Due:           $44,000.00")
    c.drawString(50, 555, "Payment Terms: 30 days from invoice date")
    c.drawString(50, 540, "BSB: 062-000   Account: 12345678")
    c.save()
    print("Written: synthetic_tax_invoice.pdf")


def make_subcontract() -> None:
    c = _canvas("synthetic_subcontract.pdf")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "SUBCONTRACT AGREEMENT")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 762, "QBCC Commercial Subcontract (Simplified)")
    c.setFont("Helvetica", 11)
    c.drawString(
        50, 742, "Head Contractor: Apex Constructions Pty Ltd   ABN: 98 765 432 100")
    c.drawString(
        50, 727, "Subcontractor:   BuildRight Pty Ltd   ABN: 12 345 678 901")
    c.drawString(
        50, 707, "Project:  Riverside Apartments, 42 River St, Brisbane QLD 4000")
    c.drawString(50, 692, "Contract No:  APC-2024-017")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 672, "Scope of Works")
    c.setFont("Helvetica", 11)
    c.drawString(
        50, 655, "Supply, fabricate, and install all reinforced concrete works, Levels 1-5.")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 635, "Contract Sum and Payment")
    c.setFont("Helvetica", 11)
    c.drawString(50, 618, "Contract Sum (ex GST): $850,000.00")
    c.drawString(
        50, 603, "Payment: Progress claims submitted monthly per schedule of values.")
    c.drawString(
        50, 588, "Retention: 5% of each payment claim, released at Practical Completion.")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 568, "Key Dates")
    c.setFont("Helvetica", 11)
    c.drawString(50, 551, "Commencement Date: 1 March 2026")
    c.drawString(50, 536, "Date for Practical Completion: 28 February 2027")
    c.drawString(
        50, 521, "Defects Liability Period: 12 months after Practical Completion")
    c.drawString(
        50, 501, "Signed: [Authorised Representative, Apex Constructions Pty Ltd]")
    c.drawString(
        50, 486, "Signed: [Authorised Representative, BuildRight Pty Ltd]")
    c.save()
    print("Written: synthetic_subcontract.pdf")


if __name__ == "__main__":
    make_progress_claim()
    make_tax_invoice()
    make_subcontract()
    print("All synthetic samples generated.")

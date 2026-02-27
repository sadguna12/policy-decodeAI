"""
Script to generate a realistic sample health insurance policy PDF for testing.
Run: python create_sample_pdf.py
"""
from pathlib import Path

def create_sample_policy():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib import colors
        print("Using reportlab...")
        _create_with_reportlab()
    except ImportError:
        print("reportlab not found, using fpdf2...")
        try:
            from fpdf import FPDF
            _create_with_fpdf()
        except ImportError:
            print("fpdf2 not found, using PyMuPDF...")
            _create_with_pymupdf()

def _create_with_pymupdf():
    import fitz
    
    out_path = Path("data/raw/sample_policy.pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    doc = fitz.open()
    
    pages_content = [
        {
            "title": "HEALTHGUARD COMPREHENSIVE INSURANCE POLICY",
            "content": """POLICY DOCUMENT
Policy Number: HG-2024-001
Insurer: HealthGuard Insurance Corporation
Version: January 2024

PREAMBLE
This policy document sets forth the terms and conditions of health insurance coverage 
provided by HealthGuard Insurance Corporation to the insured member. Please read this 
document carefully to understand your benefits and obligations.

SECTION 1 — DEFINITIONS
1.1 "Insured" means the policyholder and any listed dependents.
1.2 "Network Hospital" means any hospital empaneled with HealthGuard Insurance.
1.3 "Pre-existing Condition" means any illness, injury or condition that existed prior 
    to the commencement of this policy.
1.4 "Sum Insured" means the maximum amount payable under this policy per policy year.
1.5 "Day Care Procedure" means a medical procedure completed within 24 hours.
1.6 "ICU" means Intensive Care Unit of an empaneled hospital.
1.7 "Waiting Period" means the time after policy commencement before a benefit applies.
"""
        },
        {
            "title": "SECTION 2 — ELIGIBILITY AND COVERAGE",
            "content": """SECTION 2 — ELIGIBILITY AND COVERAGE

2.1 ELIGIBLE MEMBERS
    Coverage under this policy is available to individuals aged 18 to 65 years.
    Dependent children are covered up to age 25 if full-time students.

2.2 SUM INSURED
    The Sum Insured for this policy is INR 10,00,000 (Ten Lakh Rupees) per annum.
    Family floater policy allows sharing of Sum Insured among all members.

2.3 POLICY PERIOD
    This policy is valid for 12 months from the date of commencement.
    Renewal is subject to continued eligibility and premium payment.

2.4 WAITING PERIOD
    2.4.1 General waiting period: 30 days from policy inception for all claims.
    2.4.2 Pre-existing diseases: 48 months waiting period applies.
    2.4.3 Specific diseases (including cardiac procedures): 24 months waiting period
          applies for first-time policyholders. This includes heart surgery, 
          cardiac bypass, angioplasty, and related procedures.
    2.4.4 Day care procedures: 30-day waiting period.
"""
        },
        {
            "title": "SECTION 3 — HOSPITALIZATION BENEFITS",
            "content": """SECTION 3 — HOSPITALIZATION BENEFITS

3.1 IN-PATIENT HOSPITALIZATION
    The Company shall reimburse or pay directly to the hospital, costs incurred by 
    the Insured for in-patient hospitalization of more than 24 consecutive hours, 
    for medically necessary treatment at a Network Hospital.

    Covered expenses include:
    a) Room and boarding charges up to Single Standard AC Room
    b) Nursing charges
    c) Surgeon, Anesthetist, Medical Practitioner fees
    d) Operation Theatre charges
    e) Medicines, drugs, and consumables used during hospitalization
    f) Diagnostic tests conducted during hospitalization
    g) ICU charges, if required

3.2 PRE- AND POST-HOSPITALIZATION
    3.2.1 Pre-hospitalization expenses: 30 days prior to admission are covered.
    3.2.2 Post-hospitalization expenses: 60 days after discharge are covered.
    3.2.3 These benefits apply to expenses directly related to the hospitalized illness.

3.3 DAY CARE PROCEDURES
    Medical procedures performed within 24 hours shall be covered if:
    a) The procedure requires anesthesia or advanced equipment
    b) The procedure is listed in the approved Day Care Procedure List
    Examples: Cataract surgery, chemotherapy, dialysis, lithotripsy.
"""
        },
        {
            "title": "SECTION 4 — SURGICAL BENEFITS",
            "content": """SECTION 4 — SURGICAL BENEFITS

4.1 GENERAL SURGICAL COVERAGE
    The Company shall pay for costs of surgery performed by a qualified surgeon at 
    an empaneled hospital, including:
    a) Surgeon's fees
    b) Assistant surgeon's fees
    c) Anesthetist's fees
    d) Operation Theatre charges
    e) Post-operative care during hospitalization

4.2 CARDIAC AND CARDIOVASCULAR SURGERY
    Cardiac surgery is covered under this policy subject to the following conditions:

    4.2.1 COVERED CARDIAC PROCEDURES
    The following cardiac surgical procedures are covered after the 24-month 
    waiting period has been completed:
    - Open heart surgery (including coronary artery bypass grafting / CABG)
    - Heart valve replacement or repair surgery
    - Minimally invasive cardiac surgery
    - Cardiac pacemaker implantation
    - Angioplasty with or without stenting
    - Treatment of congenital heart defects requiring surgical intervention
    
    4.2.2 COVERAGE LIMIT FOR CARDIAC PROCEDURES
    Cardiac surgical benefits are payable up to the full Sum Insured of INR 10,00,000.
    ICU charges for cardiac surgery: Up to INR 5,000 per day, maximum 15 days.

    4.2.3 NETWORK HOSPITAL REQUIREMENT
    All cardiac procedures must be performed at a HealthGuard empaneled cardiac 
    center. Emergency cardiac surgery at non-network hospitals is covered up to 
    80% of actual costs.

4.3 ORTHOPEDIC SURGERY
    Orthopedic procedures including knee arthroplasty (knee replacement) and hip 
    replacement shall be reimbursed up to the Sum Insured, subject to medical 
    necessity certification from an orthopedic specialist.

4.4 ORGAN TRANSPLANT
    Costs for organ transplantation surgery are covered, including:
    - Kidney transplant
    - Liver transplant
    - Bone marrow transplant
    Subject to a maximum of INR 8,00,000 per transplant event.
"""
        },
        {
            "title": "SECTION 5 — EXCLUSIONS",
            "content": """SECTION 5 — EXCLUSIONS

This policy does NOT cover the following:

5.1 PRE-EXISTING CONDITIONS
    Any illness, disease, injury, or condition that existed before the policy 
    commencement date is excluded during the waiting period specified in Clause 2.4.

5.2 COSMETIC AND PLASTIC SURGERY
    5.2.1 Cosmetic or aesthetic surgery not necessitated by accident or illness.
    5.2.2 Liposuction, rhinoplasty, breast augmentation unless medically required.

5.3 DENTAL AND VISION
    5.3.1 Routine dental treatment, dental surgery unless due to accidental injury.
    5.3.2 Spectacles, contact lenses, hearing aids.

5.4 MATERNITY (STANDARD PLAN)
    Maternity expenses, childbirth, and newborn care are excluded under the 
    standard plan. A Maternity Rider must be purchased separately.

5.5 MENTAL HEALTH
    Psychiatric treatment, psychological counseling, and substance abuse treatment 
    are excluded from standard coverage. A Mental Health Rider is available.

5.6 SELF-INFLICTED INJURIES
    Injuries or illnesses resulting from intentional self-harm are excluded.

5.7 WAR AND NUCLEAR HAZARD
    Claims arising from war, civil unrest, or nuclear radiation are excluded.

COVERAGE SUMMARY TABLE
| Benefit                    | Coverage     | Limit              | Waiting Period |
|----------------------------|--------------|--------------------|----------------|
| Hospitalization            | YES          | Up to Sum Insured  | 30 days        |
| Cardiac / Heart Surgery    | YES          | Up to Sum Insured  | 24 months      |
| Orthopedic Surgery         | YES          | Up to Sum Insured  | 24 months      |
| Organ Transplant           | YES          | INR 8,00,000       | 24 months      |
| Day Care Procedures        | YES          | Up to Sum Insured  | 30 days        |
| Pre-existing Conditions    | AFTER WAIT   | Up to Sum Insured  | 48 months      |
| Cosmetic Surgery           | NO           | —                  | —              |
| Dental (routine)           | NO           | —                  | —              |
| Maternity (standard)       | NO           | —                  | Rider needed   |
"""
        }
    ]

    for i, page_data in enumerate(pages_content):
        page = doc.new_page(width=612, height=792)  # Letter size
        
        # Title
        page.insert_text(
            (72, 50),
            page_data["title"],
            fontsize=13,
            fontname="helv",
            color=(0.1, 0.1, 0.5),
        )
        
        # Separator line
        page.draw_line((72, 65), (540, 65), color=(0.3, 0.3, 0.8), width=1.5)
        
        # Body content
        content_lines = page_data["content"].strip().split("\n")
        y = 85
        for line in content_lines:
            if y > 740:
                break
            if line.strip().startswith("SECTION") or line.strip().startswith("CLAUSE"):
                fontsize = 11
                color = (0.1, 0.1, 0.5)
            elif line.strip().startswith("|"):
                fontsize = 7
                color = (0, 0, 0)
            else:
                fontsize = 9
                color = (0, 0, 0)
            
            page.insert_text(
                (72, y),
                line,
                fontsize=fontsize,
                fontname="helv",
                color=color,
            )
            y += fontsize + 3
        
        # Page number
        page.insert_text(
            (290, 770),
            f"Page {i + 1} of {len(pages_content)}",
            fontsize=8,
            fontname="helv",
            color=(0.5, 0.5, 0.5),
        )
    
    doc.save(str(out_path))
    doc.close()
    print(f"✓ Created sample PDF: {out_path} ({len(pages_content)} pages)")

def _create_with_fpdf():
    from fpdf import FPDF
    
    out_path = Path("data/raw/sample_policy.pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Fall through to PyMuPDF if fpdf fails
    _create_with_pymupdf()

if __name__ == "__main__":
    create_sample_policy()

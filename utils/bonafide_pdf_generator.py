from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color
from reportlab.pdfbase import ttfonts, pdfmetrics
from datetime import datetime
import os
import qrcode


# -------- TEXT WRAP FUNCTION --------
def draw_wrapped_text(c, text, x, y, max_width, line_height=18):
    """Draw text with word wrapping"""
    words = text.split()
    line = ""

    for word in words:
        test_line = line + word + " "
        if c.stringWidth(test_line, "Helvetica", 12) < max_width:
            line = test_line
        else:
            c.drawString(x, y, line)
            y -= line_height
            line = word + " "

    if line:
        c.drawString(x, y, line)
        y -= line_height

    return y


def get_department_full_name(dept_code):
    """Expand department codes to full names"""
    dept_names = {
        'CSE': 'Computer Science and Engineering',
        'ECE': 'Electronics and Communication Engineering',
        'ME': 'Mechanical Engineering',
        'CE': 'Civil Engineering',
        'EEE': 'Electrical and Electronics Engineering',
        'ISE': 'Information Science and Engineering',
    }
    return dept_names.get(dept_code, dept_code)


def calculate_academic_years(batch):
    """Calculate academic years from batch (handles both single year and range)"""
    try:
        # If batch is already a range like "2022-2026", return it as is
        if batch and '-' in str(batch):
            return str(batch)
        # If batch is a single year, calculate the range
        start_year = int(batch) if batch else datetime.now().year - 1
        end_year = start_year + 4
        return f"{start_year}-{end_year}"
    except:
        current_year = datetime.now().year
        return f"{current_year}-{current_year + 4}"


def generate_ref_number(department, certificate_id):
    """Generate reference number: MSRUAS/FET-B. TECH-CSE/Bon-06/25-26"""
    year = datetime.now().year
    academic_year = f"{year % 100:02d}-{(year + 1) % 100:02d}"
    # Extract last 2 digits from certificate ID
    try:
        serial = str(certificate_id).split('-')[1][-2:]
    except:
        serial = "01"
    return f"MSRUAS/FET-B. TECH-{department}/Bon-{serial}/{academic_year}"


def generate_certificate_text(name, roll, department_full, academic_years, purpose, reason):
    """
    Generate dynamic certificate text based on request type and reason
    
    Returns a list of paragraphs to be displayed
    """
    paragraphs = []
    
    # Opening statement
    paragraphs.append(
        f"This is to certify that Mr./Ms. {name} [Roll No: {roll}] is a bonafide student of "
        f"Ramaiah University of Applied Sciences (RUAS)."
    )
    
    # Academic details
    paragraphs.append(
        f"The student is admitted to the Bachelor of Technology in {department_full} "
        f"for the academic years {academic_years}. The duration of the programme is four years."
    )
    
    # Purpose-specific content
    purpose_lower = purpose.lower()
    
    if 'passport' in purpose_lower or 'visa' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose} application. "
            f"The student requires this document as part of visa documentation to confirm "
            f"their current enrollment status at the university."
        )
        paragraphs.append(
            "The student is in good academic standing and is expected to complete the programme "
            "as per the university's academic calendar."
        )
    
    elif 'scholarship' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose} application. "
            f"The student is pursuing their studies with satisfactory academic performance "
            f"and maintains regular attendance."
        )
        paragraphs.append(
            "The student has no pending fee dues and is eligible to apply for scholarships "
            "and financial aid programmes as per university norms."
        )
    
    elif 'bank' in purpose_lower or 'loan' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose} application. "
            f"The student is currently enrolled and pursuing their degree programme "
            f"at this university."
        )
        paragraphs.append(
            "The student's academic records and fee payment status are maintained "
            "as per university regulations."
        )
    
    elif 'higher' in purpose_lower or 'education' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose}. "
            f"The student is currently enrolled in the final year of their programme "
            f"and is expected to graduate upon successful completion of all academic requirements."
        )
        paragraphs.append(
            "The student has maintained satisfactory academic performance throughout "
            "their course of study at this university."
        )
    
    elif 'employment' in purpose_lower or 'job' in purpose_lower or 'placement' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose}. "
            f"The student is currently pursuing their degree and is permitted to undertake "
            f"employment opportunities as per university guidelines."
        )
        paragraphs.append(
            "The student's academic performance and conduct have been satisfactory "
            "during their tenure at this university."
        )
    
    elif 'internship' in purpose_lower or 'training' in purpose_lower:
        paragraphs.append(
            f"This certificate is issued for the purpose of {purpose}. "
            f"The student is currently enrolled and is permitted to undertake internships "
            f"and industrial training as part of their academic curriculum."
        )
        paragraphs.append(
            "The student is in good academic standing and such practical training "
            "is encouraged as part of their overall learning experience."
        )
    
    else:
        # Generic purpose
        paragraphs.append(
            f"This bonafide certificate is issued to the student for the purpose of {purpose}, "
            f"as declared in the request letter."
        )
        paragraphs.append(
            "The student is in good academic standing and maintains regular attendance "
            "as per university norms."
        )
    
    # Closing statement
    paragraphs.append(
        "This certificate is issued based on the records available with the university "
        "and is valid for official purposes."
    )
    
    return paragraphs


def create_bonafide_certificate(pdf_path, student_data, request_data, hod_name, certificate_id, qr_path):
    """
    Generate bonafide certificate with EXACT design from digital sign sample
    
    Args:
        pdf_path: Path to save the PDF
        student_data: Dictionary with student details (name, usn, department, etc.)
        request_data: Dictionary with request details (request_type, batch, etc.)
        hod_name: Name of HOD for signature
        certificate_id: Unique certificate identifier
        qr_path: Path to QR code image
    """
    
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4

    # -------- BORDER --------
    margin = 50
    c.setLineWidth(1.2)
    c.rect(margin, margin, width - 2*margin, height - 2*margin)

    # -------- WATERMARK --------
    c.saveState()
    c.setFont("Helvetica-Bold", 90)
    c.setFillColor(Color(0.8, 0.5, 0.5, alpha=0.07))
    c.translate(width / 2, height / 2)
    c.rotate(30)
    c.drawCentredString(0, 0, "MSRUAS")
    c.restoreState()

    # -------- LOAD SIGNATURE FONT --------
    font_path = os.path.join('certificates', 'digital sign', 'digital-signature-sample', 'Great_Vibes', 'GreatVibes-Regular.ttf')
    if os.path.exists(font_path):
        pdfmetrics.registerFont(ttfonts.TTFont('SignatureFont', font_path))
    else:
        # Fallback if font not found
        print(f"Warning: Font not found at {font_path}, using Helvetica-Oblique")

    # -------- CONTENT AREA --------
    content_x = margin + 40
    content_width = width - 2 * (margin + 40)

    # -------- HEADER --------
    today = datetime.now().strftime("%d %B %Y")
    
    # Generate reference number
    ref_number = generate_ref_number(student_data.get('department', 'CSE'), certificate_id)

    # Reference number on left (smaller font, moved up to prevent overlap)
    c.setFont("Helvetica", 8)
    c.drawString(content_x, height - margin - 30, ref_number)
    
    # Date on right
    c.setFont("Helvetica", 11)
    c.drawRightString(width - margin - 40, height - margin - 40, f"Date: {today}")

    # -------- TITLE --------
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, height - margin - 90, "Bonafide Certificate")

    # -------- BODY --------
    c.setFont("Helvetica", 12)

    y = height - margin - 140

    # Get student details
    name = student_data.get('name', 'N/A')
    roll = student_data.get('usn', 'N/A')
    department = student_data.get('department', 'CSE')
    department_full = get_department_full_name(department)
    
    # Get request details
    batch = request_data.get('batch', str(datetime.now().year - 1))
    academic_years = calculate_academic_years(batch)
    purpose = request_data.get('request_type', 'Study Certificate')
    reason = request_data.get('reason', '')

    # Generate dynamic certificate text based on purpose
    certificate_text = generate_certificate_text(name, roll, department_full, academic_years, purpose, reason)
    
    # Draw the certificate text
    for paragraph in certificate_text:
        y = draw_wrapped_text(c, paragraph, content_x, y, content_width)
        y -= 10

    # -------- SIGNATURE BLOCK (BOTTOM RIGHT - EXACT POSITION) --------
    sig_x = width - margin - 260
    sig_y = margin + 160

    # SIGNATURE (using Great Vibes font)
    if os.path.exists(font_path):
        c.setFont("SignatureFont", 32)
    else:
        c.setFont("Helvetica-Oblique", 24)
    c.drawString(sig_x, sig_y, hod_name)

    # DIGITAL SIGNATURE TEXT
    c.setFont("Helvetica", 10)

    date = datetime.now().strftime("%Y-%m-%d")
    time = datetime.now().strftime("%H:%M:%S") + "+05:30"

    c.drawString(sig_x, sig_y - 18, f"Digitally signed by {hod_name}")
    c.drawString(sig_x, sig_y - 35, f"Date: {date}")
    c.drawString(sig_x, sig_y - 50, time)

    # LINE
    c.setLineWidth(0.8)
    c.line(sig_x - 5, sig_y - 65, sig_x + 210, sig_y - 65)

    # NAME + DESIGNATION
    c.setFont("Helvetica", 12)
    c.drawString(sig_x, sig_y - 90, hod_name)

    c.setFont("Helvetica", 11)
    c.drawString(sig_x, sig_y - 110, "Head of the Department")

    # -------- QR CODE (BOTTOM LEFT) --------
    if qr_path and os.path.exists(qr_path):
        qr_x = margin + 60
        qr_y = margin + 80
        c.drawImage(qr_path, qr_x, qr_y, width=100, height=100)
        
        # QR Code label
        c.setFont("Helvetica", 9)
        c.drawString(qr_x, qr_y - 15, "Scan to Verify")
        
        # Certificate ID
        c.setFont("Helvetica", 8)
        c.drawString(qr_x, qr_y - 30, f"Certificate ID: {certificate_id}")

    c.save()

    return pdf_path

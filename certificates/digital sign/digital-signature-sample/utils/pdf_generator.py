from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color
from reportlab.pdfbase import ttfonts, pdfmetrics
from datetime import datetime
import os


# -------- TEXT WRAP FUNCTION --------
def draw_wrapped_text(c, text, x, y, max_width, line_height=18):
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


def generate_pdf(data):

    name = data["name"]
    roll = data["roll_no"]
    programme = data["programme"]
    years = data["academic_years"]
    purpose = data["purpose"]
    hod_name = data["hod_name"]

    os.makedirs("output", exist_ok=True)
    file_path = "output/bonafide.pdf"

    c = canvas.Canvas(file_path, pagesize=A4)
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
    pdfmetrics.registerFont(
        ttfonts.TTFont('SignatureFont', 'Great_Vibes/GreatVibes-Regular.ttf')
    )

    # -------- CONTENT AREA --------
    content_x = margin + 40
    content_width = width - 2 * (margin + 40)

    # -------- HEADER --------
    c.setFont("Helvetica", 11)

    today = datetime.now().strftime("%d %B %Y")

    c.drawString(content_x, height - margin - 40,
                 "MSRUAS/FET-B.TECH – CSE/ Bon/25-26")

    c.drawRightString(width - margin - 40,
                      height - margin - 40,
                      f"Date: {today}")

    # -------- TITLE --------
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, height - margin - 90,
                        "Bonafide Certificate")

    # -------- BODY --------
    c.setFont("Helvetica", 12)

    y = height - margin - 140

    y = draw_wrapped_text(
        c,
        f"This is to certify that Mr. {name} [Roll No: {roll}] is a bonafide student of Ramaiah University of Applied Sciences (RUAS).",
        content_x, y, content_width
    )

    y -= 10

    y = draw_wrapped_text(
        c,
        f"He is admitted to the {programme} Programme of the University for the academic years {years}.",
        content_x, y, content_width
    )

    y -= 10

    y = draw_wrapped_text(
        c,
        f"This bonafide certificate is issued to the student for the purpose of {purpose}.",
        content_x, y, content_width
    )

    y -= 10

    y = draw_wrapped_text(
        c,
        "The duration of the Programme is four years.",
        content_x, y, content_width
    )

    # -------- SIGNATURE BLOCK (BOTTOM RIGHT CLEAN) --------
    sig_x = width - margin - 260
    sig_y = margin + 160

    # SIGNATURE
    c.setFont("SignatureFont", 32)
    c.drawString(sig_x, sig_y, hod_name)

    # DIGITAL TEXT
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

    c.save()

    return file_path
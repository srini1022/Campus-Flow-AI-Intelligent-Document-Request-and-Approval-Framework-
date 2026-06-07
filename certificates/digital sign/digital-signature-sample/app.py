from flask import Flask, render_template, request, send_file
from utils.pdf_generator import generate_pdf

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():

    data = {
        "name": request.form.get("name"),
        "roll_no": request.form.get("roll_no"),
        "programme": request.form.get("programme"),
        "academic_years": request.form.get("academic_years"),
        "purpose": request.form.get("purpose"),
        "hod_name": request.form.get("hod_name")   # ✅ HOD input
    }

    if not data["name"] or not data["hod_name"]:
        return "Required fields missing", 400

    file_path = generate_pdf(data)

    return send_file(file_path, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
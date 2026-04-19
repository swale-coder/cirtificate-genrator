from flask import Flask, render_template, request, send_file
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)

# ✅ Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ✅ FUNCTION: MULTI-LINE CENTER TEXT
def draw_centered_multiline_text(c, text, x, y, max_width, font_name, font_size):
    words = text.split()
    lines = []
    current_line = ""

    c.setFont(font_name, font_size)

    for word in words:
        test_line = current_line + " " + word if current_line else word

        if c.stringWidth(test_line, font_name, font_size) <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    # Center vertically
    line_height = font_size + 6
    total_height = len(lines) * line_height
    start_y = y + (total_height / 2)

    for i, line in enumerate(lines):
        c.drawCentredString(x, start_y - i * line_height, line)


def generate_certificate(name):
    safe_name = name.replace(" ", "_")
    file_path = os.path.join(BASE_DIR, f"{safe_name}_certificate.pdf")

    # ✅ Instagram Size
    width, height = 1080, 1080
    c = canvas.Canvas(file_path, pagesize=(width, height))

    # ✅ Background image
    image_path = os.path.join(BASE_DIR, "static", "certificate.png")

    if os.path.exists(image_path):
        c.drawImage(image_path, 0, 0, width=width, height=height)
    else:
        print("❌ Image not found:", image_path)

    # ✅ NAME (AUTO MULTI-LINE)
    draw_centered_multiline_text(
        c,
        name,
        width / 2,
        height / 2 + 40,
        max_width=800,  # controls wrapping
        font_name="Helvetica-Bold",
        font_size=42
    )

    # ✅ Tagline
    c.setFont("Helvetica", 22)
    c.drawCentredString(width/2, height/2 - 80, "Proud Voter of Ahmedabad")

    # ✅ Hashtag
    c.setFont("Helvetica-Oblique", 18)
    c.drawCentredString(width/2, height/2 - 130, "#MyVoteMyAhmedabad")

    c.save()
    return file_path


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    name = request.form['name']
    file_path = generate_certificate(name)

    response = send_file(file_path, as_attachment=True, download_name="certificate.pdf")

    # ✅ Delete after download
    try:
        os.remove(file_path)
    except Exception as e:
        print("Delete error:", e)

    return response


if __name__ == "__main__":
    app.run(debug=True)
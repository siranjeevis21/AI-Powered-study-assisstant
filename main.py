import os

from flask import Flask, render_template, request, send_file
from dotenv import load_dotenv
from google import genai

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape


# Load environment variables
load_dotenv()

# Gemini API
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Flask application
app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    # Get notes from HTML form
    notes = request.form["notes"]

    # Generate study guide
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=f"""
Turn these notes into a study guide.

Include:
- 5 key points
- 3 important questions
- 3 short answers

Notes:
{notes}
"""
    )

    study_guide = response.text

    # Create PDF
    pdf_file = "study_guide.pdf"

    document = SimpleDocTemplate(
        pdf_file,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        fontSize=11,
        leading=17,
        spaceAfter=8
    )

    story = []

    story.append(
        Paragraph("AI Study Guide", title_style)
    )

    story.append(Spacer(1, 10))

    for line in study_guide.split("\n"):

        line = line.strip()

        if line:
            story.append(
                Paragraph(
                    escape(line),
                    body_style
                )
            )

    document.build(story)

    # Display generated guide on webpage
    return render_template(
        "index.html",
        study_guide=study_guide,
        pdf_available=True
    )


@app.route("/download")
def download():

    return send_file(
        "study_guide.pdf",
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)
"""
TES Automated Certificate Generator
Reads registrations.csv and creates individual PNG certificates plus one PDF.
"""

import csv
import re
from pathlib import Path
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "registrations.csv"
OUTPUT_DIR = BASE_DIR / "output"
PNG_DIR = OUTPUT_DIR / "certificates"
PDF_FILE = OUTPUT_DIR / "TES_Certificates.pdf"

# Event details: edit these before generating certificates.
CLUB_NAME = "TES  |  TECHNICAL SOCIETY"
EVENT_NAME = "TECHNOVATION 2026"
CERTIFICATE_DATE = "December 2026"
CERTIFICATE_TEXT = (
    "This certificate is proudly presented to"
)
ACHIEVEMENT_TEXT = (
    "for participating in TECHNOVATION 2026 and demonstrating "
    "curiosity, creativity and a passion for technology."
)

WIDTH, HEIGHT = 1600, 1131  # A4 landscape proportions at high resolution

def load_font(size, bold=False):
    """Load a common system font, with a Pillow default fallback."""
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "C:/Windows/Fonts/arialbd.ttf",
         "/Library/Fonts/Arial Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "C:/Windows/Fonts/arial.ttf",
         "/Library/Fonts/Arial.ttf"]
    )
    for font_path in candidates:
        if Path(font_path).exists():
            return ImageFont.truetype(font_path, size)
    return ImageFont.load_default()

def clean_text(value):
    return (value or "").strip()

def load_registrations(path):
    """Skip blank rows and duplicate emails (case- and space-insensitive)."""
    if not path.exists():
        raise FileNotFoundError(
            f"Could not find {path.name}. Keep it beside this Python script."
        )

    accepted = []
    seen_emails = set()
    blank_count = 0
    duplicate_count = 0

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required = {"name", "email", "year", "branch"}
        headers = {h.strip().lower() for h in (reader.fieldnames or [])}
        if not required.issubset(headers):
            raise ValueError(
                "CSV headers must be: name,email,year,branch"
            )

        # Map headers without depending on their capitalization or spaces.
        for raw in reader:
            row = {str(k).strip().lower(): clean_text(v)
                   for k, v in raw.items() if k is not None}
            name = row.get("name", "")
            email = row.get("email", "")
            year = row.get("year", "")
            branch = row.get("branch", "")

            if not any([name, email, year, branch]):
                blank_count += 1
                continue

            if not name or not email:
                blank_count += 1
                continue

            normalized_email = re.sub(r"\s+", "", email).casefold()
            if normalized_email in seen_emails:
                duplicate_count += 1
                continue

            seen_emails.add(normalized_email)
            accepted.append({
                "name": name,
                "email": email,
                "year": year,
                "branch": branch
            })

    return accepted, blank_count, duplicate_count

def draw_centered(draw, y, text, font, fill, center_x=WIDTH / 2):
    """Draw text centred around a chosen horizontal coordinate."""
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    x = center_x - text_width / 2
    draw.text((x, y), text, font=font, fill=fill)

def fit_font(text, max_width, starting_size=82, minimum_size=36, bold=True):
    """Shrink long names until they fit inside the available width."""
    for size in range(starting_size, minimum_size - 1, -2):
        font = load_font(size, bold=bold)
        if font.getlength(text) <= max_width:
            return font
    return load_font(minimum_size, bold=bold)

def make_certificate(person, serial_number):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#F7F8FC")
    draw = ImageDraw.Draw(image)

    navy = "#10213B"
    gold = "#C69A45"
    ink = "#26364A"
    muted = "#68778B"

    # Elegant double border and corner accents.
    draw.rectangle((28, 28, WIDTH-28, HEIGHT-28), outline=navy, width=12)
    draw.rectangle((48, 48, WIDTH-48, HEIGHT-48), outline=gold, width=3)
    draw.rectangle((70, 70, WIDTH-70, HEIGHT-70), outline="#D8DEE8", width=2)

    # Top banner.
    draw.rectangle((70, 70, WIDTH-70, 245), fill=navy)
    draw_centered(draw, 103, CLUB_NAME, load_font(34, True), "#FFFFFF")
    draw_centered(draw, 165, "CERTIFICATE OF PARTICIPATION",
                  load_font(48, True), "#F0D69A")

    draw_centered(draw, 305, CERTIFICATE_TEXT,
                  load_font(32), muted)

    # Participant name, dynamically sized and centred.
    name_font = fit_font(person["name"], max_width=1260)
    draw_centered(draw, 390, person["name"], name_font, navy)

    # Gold underline.
    draw.rounded_rectangle((490, 505, 1110, 513), radius=4, fill=gold)

    draw_centered(draw, 565, "has successfully participated in",
                  load_font(30), muted)
    draw_centered(draw, 620, EVENT_NAME, load_font(52, True), ink)

    # Wrap description into balanced lines.
    lines = [
        "and demonstrated curiosity, creativity and a",
        "passion for learning and technology."
    ]
    draw_centered(draw, 715, lines[0], load_font(27), muted)
    draw_centered(draw, 758, lines[1], load_font(27), muted)

    # Footer details and signature area.
    draw.line((250, 925, 560, 925), fill="#9AA6B5", width=2)
    draw_centered(draw, 940, CERTIFICATE_DATE, load_font(23), ink,
                  center_x=405)
    draw.text((250, 980), "DATE", font=load_font(18, True), fill=muted)

    draw.line((1040, 925, 1350, 925), fill="#9AA6B5", width=2)
    draw_centered(draw, 940, "TES Technical Team",
                  load_font(23), ink, center_x=1195)
    draw.text((1040, 980), "AUTHORISED SIGNATORY",
              font=load_font(18, True), fill=muted)

    draw.text((WIDTH-330, HEIGHT-112),
              f"CERTIFICATE NO. TES-{serial_number:04d}",
              font=load_font(17, True), fill=muted)

    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", person["name"]).strip("_")
    if not safe_name:
        safe_name = f"participant_{serial_number}"
    output_path = PNG_DIR / f"{serial_number:03d}_{safe_name}.png"
    image.save(output_path, dpi=(200, 200))
    return output_path

def create_pdf(image_paths, pdf_path):
    """Place each landscape certificate on its own A4 PDF page."""
    page_width, page_height = 841.89, 595.28
    pdf = canvas.Canvas(str(pdf_path), pagesize=(page_width, page_height))
    for image_path in image_paths:
        pdf.drawImage(ImageReader(str(image_path)), 0, 0,
                      width=page_width, height=page_height)
        pdf.showPage()
    pdf.save()

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    people, blank_count, duplicate_count = load_registrations(CSV_FILE)
    if not people:
        print("No valid registrations found. Check your CSV file.")
        return

    # Remove previous generated certificates to avoid stale files.
    for old_file in PNG_DIR.glob("*.png"):
        old_file.unlink()

    generated = []
    for number, person in enumerate(people, start=1):
        generated.append(make_certificate(person, number))

    create_pdf(generated, PDF_FILE)

    summary = (
        "TES CERTIFICATE GENERATOR - RUN SUMMARY\n"
        f"Valid participants: {len(people)}\n"
        f"Blank/incomplete rows skipped: {blank_count}\n"
        f"Duplicate email rows skipped: {duplicate_count}\n"
        f"PNG certificates created: {len(generated)}\n"
        f"Combined PDF: {PDF_FILE.name}\n"
    )
    (OUTPUT_DIR / "summary.txt").write_text(summary, encoding="utf-8")
    print(summary)
    print(f"Individual certificates: {PNG_DIR}")
    print(f"Combined PDF: {PDF_FILE}")

if __name__ == "__main__":
    main()

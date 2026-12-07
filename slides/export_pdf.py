"""Render the generated PPTX slides as a PDF using the same slide objects."""
from pathlib import Path
from io import BytesIO
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EMU = 914400


def main():
    source = ROOT / "slides/defence_slides.pptx"
    output = ROOT / "slides/defence_slides.pdf"
    prs = Presentation(source)
    width, height = prs.slide_width / EMU * 72, prs.slide_height / EMU * 72
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    bold_path = Path("C:/Windows/Fonts/arialbd.ttf")
    if font_path.exists():
        pdfmetrics.registerFont(TTFont("DeckArial", str(font_path)))
        pdfmetrics.registerFont(TTFont("DeckArialBold", str(bold_path if bold_path.exists() else font_path)))
        regular, bold = "DeckArial", "DeckArialBold"
    else:
        regular, bold = "Helvetica", "Helvetica-Bold"
    c = canvas.Canvas(str(output), pagesize=(width, height))

    def xy(shape):
        return shape.left / EMU * 72, height - (shape.top + shape.height) / EMU * 72, shape.width / EMU * 72, shape.height / EMU * 72

    for slide in prs.slides:
        c.setFillColorRGB(.98, .99, 1)
        c.rect(0, 0, width, height, fill=1, stroke=0)
        for shp in slide.shapes:
            x, y, w, h = xy(shp)
            if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
                img = Image.open(BytesIO(shp.image.blob)).convert("RGB")
                c.drawImage(ImageReader(img), x, y, w, h, preserveAspectRatio=False, mask="auto")
            elif shp.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                try:
                    fill = shp.fill.fore_color.rgb
                    c.setFillColor(HexColor(f"#{fill}"))
                    c.rect(x, y, w, h, fill=1, stroke=0)
                except (ValueError, AttributeError, TypeError):
                    pass
            if getattr(shp, "has_text_frame", False) and shp.text.strip():
                tf = shp.text_frame
                size = 16
                color = Color(.09, .20, .31)
                is_bold = False
                for para in tf.paragraphs:
                    if para.runs:
                        run = para.runs[0]
                        if run.font.size:
                            size = run.font.size.pt
                        is_bold = bool(run.font.bold)
                        try:
                            if run.font.color.type:
                                rgb = run.font.color.rgb
                                color = HexColor(f"#{rgb}")
                        except (AttributeError, TypeError, ValueError):
                            pass
                        break
                c.setFillColor(color)
                c.setFont(bold if is_bold else regular, size)
                leading = size * 1.18
                lines = []
                for raw in shp.text.splitlines():
                    if not raw:
                        lines.append(""); continue
                    words, line = raw.split(), ""
                    for word in words:
                        candidate = (line + " " + word).strip()
                        if pdfmetrics.stringWidth(candidate, bold if is_bold else regular, size) > max(w - 10, 10) and line:
                            lines.append(line); line = word
                        else:
                            line = candidate
                    lines.append(line)
                ty = y + h - size - 1
                for line in lines:
                    if ty < y:
                        break
                    c.drawString(x + 4, ty, line)
                    ty -= leading
        c.showPage()
    c.save()
    print(output)


if __name__ == "__main__":
    main()

"""Draft PDF + checklist. Looks for Noto fonts so Kannada/Hindi/Telugu render; otherwise falls back to
Helvetica and ASCII-safe values. Always stamped DRAFT - NOT SUBMITTED."""
import os, glob, io
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from .i18n import FIELDS, t

_FONT_PATTERNS = {
    "hi": ["NotoSansDevanagari-Regular.ttf", "NotoSansDevanagari*.ttf", "Mukta-Regular.ttf"],
    "kn": ["NotoSansKannada-Regular.ttf", "NotoSansKannada*.ttf"],
    "te": ["NotoSansTelugu-Regular.ttf", "NotoSansTelugu*.ttf"],
}
_SEARCH_DIRS = [os.environ.get("FONT_DIR", ""), "assets/fonts", "/usr/share/fonts", "/Library/Fonts", "C:/Windows/Fonts"]

def _find_font(lang):
    for d in _SEARCH_DIRS:
        if not d: continue
        for pat in _FONT_PATTERNS.get(lang, []):
            hits = glob.glob(os.path.join(d, "**", pat), recursive=True)
            if hits: return hits[0]
    return None

def _font_for(lang):
    path = _find_font(lang)
    if path:
        name = f"F_{lang}"
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))
        return name, True
    return "Helvetica", False

def _safe(text, ok):
    return text if ok else text.encode("ascii", "replace").decode()

def build_draft_pdf(form, answers, result, lang="en") -> bytes:
    """Official-style fields are shown in English labels (office staff read English) plus the user's language when a font exists."""
    font, indic_ok = _font_for(lang) if lang != "en" else ("Helvetica", True)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    c.setFont("Helvetica-Bold", 16); c.drawString(20*mm, h-25*mm, form["title"]["en"])
    c.setFont("Helvetica", 9); c.setFillGray(0.4)
    c.drawString(20*mm, h-31*mm, f"Prepared {date.today().isoformat()} by Paperwork Companion - DRAFT, NOT SUBMITTED")
    c.setFillGray(0)
    y = h - 45*mm
    def _check_page(y_pos, need=10*mm):
        if y_pos < need + 15*mm:
            c.showPage(); return h - 25*mm
        return y_pos
    for key in form["fields"]:
        y = _check_page(y)
        c.setFont("Helvetica-Bold", 10); c.drawString(20*mm, y, FIELDS[key]["label"]["en"])
        v = answers.get(key)
        v = ("Yes" if v else "No") if isinstance(v, bool) else str(v)
        c.setFont(font if indic_ok else "Helvetica", 11); c.drawString(85*mm, y, _safe(v, indic_ok))
        c.line(20*mm, y-2*mm, w-20*mm, y-2*mm); y -= 10*mm
    y -= 4*mm
    y = _check_page(y)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20*mm, y, "Eligibility (indicative): " + ("appears eligible" if result["eligible"] else "may not be eligible")); y -= 8*mm
    c.setFont("Helvetica", 9)
    for r in result["failed"]:
        y = _check_page(y)
        c.drawString(22*mm, y, "- " + r[:110]); y -= 5*mm
    y -= 4*mm; y = _check_page(y); c.setFont("Helvetica-Bold", 11); c.drawString(20*mm, y, "Documents to bring"); y -= 7*mm
    cl_en = form["checklist"]["en"]; cl_loc = form["checklist"].get(lang, cl_en)
    for i, item in enumerate(cl_en):
        y = _check_page(y)
        c.setFont("Helvetica", 10); c.rect(21*mm, y-0.5*mm, 3*mm, 3*mm); c.drawString(27*mm, y, item)
        if lang != "en" and indic_ok:
            y -= 5*mm; c.setFont(font, 9); c.drawString(27*mm, y, cl_loc[i])
        y -= 7*mm
    c.setFont("Helvetica-Oblique", 8); c.setFillGray(0.3)
    c.drawString(20*mm, 15*mm, "Verify all details and eligibility at the office or with a volunteer. No Aadhaar number is stored by this tool.")
    c.showPage(); c.save()
    return buf.getvalue()

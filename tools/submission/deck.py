"""Slide helpers (python-pptx) in the same visual language as the Week 3-4 decks:
navy title slide, Cambria titles, Calibri body, light grey cards."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

NAVY, TEXT, CARD, MUTED = RGBColor(0x14, 0x32, 0x4A), RGBColor(0x1F, 0x29, 0x33), RGBColor(0xEE, 0xF3, 0xF7), RGBColor(0x5B, 0x6B, 0x7A)
ORANGE, BLUE, GREEN, RED, WHITE = (RGBColor(0xF4, 0x72, 0x30), RGBColor(0x25, 0x7D, 0xE0), RGBColor(0x00, 0xB8, 0x94),
                                   RGBColor(0xD6, 0x45, 0x45), RGBColor(0xFF, 0xFF, 0xFF))
GREY = RGBColor(0x9C, 0x9C, 0x9C)
HEAD, BODY = "Cambria", "Calibri"
L, W = 0.6, 12.13


class Deck:
    def __init__(self, footer):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Emu(12192000), Emu(6858000)
        self.blank = self.prs.slide_layouts[6]
        self.footer = footer
        self.n = 0

    def text(self, sl, x, y, w, h, runs, size=14, color=TEXT, bold=False, font=BODY, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, spacing=1.1):
        tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = anchor
        for i, p_ in enumerate(runs if isinstance(runs, list) else [runs]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = spacing
            for seg in (p_ if isinstance(p_, tuple) and isinstance(p_[0], tuple) else [p_]):
                t, b = (seg, bold) if isinstance(seg, str) else seg
                r = p.add_run()
                r.text = t
                r.font.size, r.font.name, r.font.bold, r.font.color.rgb = Pt(size), font, b, color
        return tb

    def card(self, sl, x, y, w, h, fill=CARD, line=None):
        s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        s.adjustments[0] = 0.05
        s.fill.solid()
        s.fill.fore_color.rgb = fill
        if line:
            s.line.color.rgb = line
            s.line.width = Pt(1.5)
        else:
            s.line.fill.background()
        s.shadow.inherit = False
        return s

    def dot(self, sl, x, y, color, d=0.2):
        s = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
        s.fill.solid()
        s.fill.fore_color.rgb = color
        s.line.fill.background()

    def title_slide(self, title, sub1, sub2, notes):
        self.n += 1
        sl = self.prs.slides.add_slide(self.blank)
        bg = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = NAVY
        bg.line.fill.background()
        self.text(sl, 0.8, 2.6, 11.5, 1.0, title, size=44, color=WHITE, font=HEAD)
        self.text(sl, 0.8, 3.7, 11, 0.4, sub1, size=18, color=WHITE, bold=True)
        self.text(sl, 0.8, 4.1, 11, 0.4, sub2, size=16, color=RGBColor(0xC9, 0xD6, 0xE2))
        sl.notes_slide.notes_text_frame.text = notes
        return sl

    def slide(self, title, notes):
        self.n += 1
        sl = self.prs.slides.add_slide(self.blank)
        self.text(sl, L, 0.35, W, 0.8, title, size=30, color=NAVY, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
        self.text(sl, L, 7.0, 8, 0.3, self.footer, size=9, color=MUTED)
        self.text(sl, 12.13, 7.0, 0.6, 0.3, str(self.n), size=9, color=MUTED, align=PP_ALIGN.RIGHT)
        sl.notes_slide.notes_text_frame.text = notes
        return sl

    def picture(self, sl, path, x, y, w=None, h=None):
        return sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None,
                                     Inches(h) if h else None)

    def table(self, sl, x, y, w, header, rows, col_w, size=12, highlight=None):
        shape = sl.shapes.add_table(len(rows) + 1, len(header), Inches(x), Inches(y), Inches(w),
                                    Inches(0.42 * (len(rows) + 1)))
        t = shape.table
        for c, cw in enumerate(col_w):
            t.columns[c].width = Inches(cw)
        for r, vals in enumerate([header] + rows):
            for c, v in enumerate(vals):
                cell = t.cell(r, c)
                cell.text = str(v)
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY if r == 0 else (RGBColor(0xFD, 0xEB, 0xE1) if highlight == r else
                                                               (WHITE if r % 2 else CARD))
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(size)
                        run.font.name = BODY
                        run.font.bold = r == 0 or (highlight == r and c == 0)
                        run.font.color.rgb = WHITE if r == 0 else TEXT
                cell.margin_left = cell.margin_right = Inches(0.08)
        return shape

    def save(self, path, title):
        self.prs.core_properties.author = "Muhamed Iseni"
        self.prs.core_properties.title = title
        self.prs.save(str(path))

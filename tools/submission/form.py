"""Weekly Progress Form builder (python-docx).

Reuses ONLY the course form's page layout, styles, footer and rubric table from an earlier
report in the same form (default: my own Week 4 report, docs/weekly/week4/; override with
FORM_TEMPLATE). Its text, images and metadata are removed before anything is added."""
import copy
import os
from datetime import datetime
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
_DEFAULT = ROOT / "docs/weekly/week4/MuhamedIseni_Week4_Report.docx"
TEMPLATE = os.environ.get("FORM_TEMPLATE") or (str(_DEFAULT) if _DEFAULT.exists() else "")
GREY, NAVY, WHITE = RGBColor(0x43, 0x43, 0x43), RGBColor(0x10, 0x2A, 0x43), RGBColor(0xFF, 0xFF, 0xFF)
C = WD_ALIGN_PARAGRAPH.CENTER
FONT = "Times New Roman"


class Form:
    def __init__(self, title, created):
        if not TEMPLATE:
            raise SystemExit("No course-form reference found: set FORM_TEMPLATE to a .docx of the form")
        d = self.d = docx.Document(TEMPLATE)
        body = self.body = d.element.body
        self.rubric = copy.deepcopy(d.tables[0]._tbl)
        self.rubric_heading = next(copy.deepcopy(p._p) for p in d.paragraphs if p.text.strip() == "Checkpoint rubric")
        self.sect = body.find(qn("w:sectPr"))
        for el in list(body):
            if el is not self.sect:
                body.remove(el)
        for rid, rel in list(d.part.rels.items()):
            if "image" in rel.reltype:
                d.part.drop_rel(rid)
        cp = d.core_properties
        cp.author = cp.last_modified_by = "Muhamed Iseni"
        cp.title = title
        cp.subject = cp.keywords = cp.comments = cp.category = ""
        cp.created = cp.modified = created
        cp.revision = 1

    def para(self, parts, color=GREY, align=None, before=None, after=Pt(4), size=12):
        p = self.d.add_paragraph()
        if align is not None:
            p.alignment = align
        p.paragraph_format.space_after = after
        if before is not None:
            p.paragraph_format.space_before = before
        if isinstance(parts, str):
            parts = [(parts, False)]
        for text, bold in parts:
            r = p.add_run(text)
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold or None
            r.font.color.rgb = color
        return p

    def header(self):
        self.para([("ECS-609  ·  INTRODUCTION TO ARTIFICIAL INTELLIGENCE", True)], align=C, after=None)
        self.para([("Weekly Progress Form", True)], align=C, before=Pt(18), after=None)
        self.para("One submission for every project week", align=C, after=None)
        self.para("Undergraduate · Semester VII · Academic Year 2026/2027", align=C, after=Pt(6))

    def label(self, text, before=None, size=12):
        p = self.para([(text, True)], before=before, size=size)
        p.paragraph_format.keep_with_next = True
        return p

    def field(self, label, answer, hint=None):
        self.label(label)
        for a in ([answer] if isinstance(answer, str) else answer):
            if a:
                self.para(a if isinstance(a, list) else [(a, False)], color=NAVY)
        if hint:
            self.para(hint)

    def items(self, label, rows):
        if label:
            self.label(label)
        for head, text in rows:
            self.para(([(head + " ", True)] if head else []) + [(text, False)], color=NAVY)

    def table(self, header, rows, widths=None, size=10.5):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        if widths:
            for c, w in enumerate(widths):
                t.columns[c].width = Inches(w)
        for r, vals in enumerate([header] + rows):
            for c, v in enumerate(vals):
                cell = t.cell(r, c)
                cell.text = ""
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.keep_with_next = r < len(rows) and len(rows) < 8
                run = p.add_run(str(v))
                run.font.name, run.font.size = FONT, Pt(size)
                run.font.bold = (r == 0) or None
                run.font.color.rgb = WHITE if r == 0 else NAVY
                if r == 0:
                    sh = OxmlElement("w:shd")
                    sh.set(qn("w:val"), "clear")
                    sh.set(qn("w:color"), "auto")
                    sh.set(qn("w:fill"), "102A43")
                    cell._tc.get_or_add_tcPr().append(sh)
                if widths:
                    cell.width = Inches(widths[c])
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), "9AA5B1")
            borders.append(e)
        t._tbl.tblPr.append(borders)
        self.para("", after=Pt(2))
        return t

    def figure(self, path, caption, width):
        p = self.d.add_paragraph()
        p.alignment = C
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(width))
        self.para(caption, align=C, after=Pt(10), size=11)

    def page_break(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def save(self, out, rubric=True):
        self.body.remove(self.sect)
        if rubric:
            self.body.append(self.rubric_heading)
            self.body.append(self.rubric)
        self.body.append(self.sect)
        self.d.save(str(out))


def when(y, m, d):
    return datetime(y, m, d, 9, 0, 0)

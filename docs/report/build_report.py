"""
Builds the final Project Report (Word + PDF) for ESD use case 7.1.

    python docs/report/build_report.py

Output:  docs/report/Project_Report_MT2026118.docx and .pdf

Formatting: Times New Roman, headings 14 pt bold, sub-headings 12 pt bold, body text 12 pt,
1.5 line spacing, A4, 1-inch margins, page numbers bottom-centre (the cover page is unnumbered).

Diagrams are rendered from SVG to PNG with headless Chrome/Edge (reusing the diagrams of the
database design document). App screenshots are taken by hand and saved in docs/report/screenshots/
under the file names in SCREENSHOTS; a missing screenshot is shown as a labelled placeholder box.
The PDF is exported by Microsoft Word, which also fills in the table of contents.
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FIG_DIR = HERE / "figures"
SHOT_DIR = HERE / "screenshots"
DOCX_OUT = HERE / "Project_Report_MT2026118.docx"
PDF_OUT = HERE / "Project_Report_MT2026118.pdf"

sys.path.insert(0, str(HERE.parent / "database-design"))
import build_pdf as dbdesign  # noqa: E402  (class / schema SVG diagrams)

FONT = "Times New Roman"
MONO = "Consolas"
GITHUB = "https://github.com/yug-sahni/esd-final"

# ----------------------------------------------------------------------------- screenshots
# file name -> caption.  Saved by hand into docs/report/screenshots/.
SCREENSHOTS = {
    "01_admin_rooms.png": "Estate Admin: all rooms with the occupant or 'Available', summary cards and filters",
    "02_allocate_dialog.png": "Allocate dialog: searching and selecting a student without a room",
    "03_student_home.png": "Normal User (student) view: own profile, allocated room and available rooms",
    "04_forbidden.png": "A student opening /admin/rooms is redirected to the 403 page: 'You do not have permission to view this page'",
    "05_conflict_409.png": "Exception flow: room already allocated from another tab (HTTP 409 shown in the dialog)",
    "06_api_400.png": "Exception flow: an invalid filter value returns a JSON 400 error, not a 500",
}


# ============================================================================= diagrams
def architecture_svg():
    def b(x, y, w, h, title, lines=(), fill="#f7f9fc"):
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="#1f3a5f" stroke-width="1.5"/>',
               f'<text x="{x + w / 2}" y="{y + 24}" text-anchor="middle" font-size="15" font-weight="700" fill="#1f3a5f">{html.escape(title)}</text>']
        for i, t in enumerate(lines):
            out.append(f'<text x="{x + w / 2}" y="{y + 46 + i * 18}" text-anchor="middle" font-size="12.5" fill="#333">{html.escape(t)}</text>')
        return "\n".join(out)

    def arrow(x1, y1, x2, y2, text="", dx=8, dy=-6):
        t = f'<text x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy}" font-size="12" fill="#444">{html.escape(text)}</text>' if text else ""
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#222" stroke-width="1.5" marker-end="url(#arrow)"/>{t}'

    parts = [
        b(20, 20, 250, 120, "Browser (React SPA)", ["Vite dev server :5173", "Pages, dialogs, filters", "fetch + CSRF header"]),
        b(630, 20, 250, 120, "Google OAuth 2.0", ["OpenID Connect", "verifies the e-mail", "(accounts.google.com)"], "#fffbea"),
        # Spring Boot container
        '<rect x="20" y="190" width="860" height="330" rx="8" fill="#ffffff" stroke="#1f3a5f" stroke-width="2" stroke-dasharray="6 4"/>',
        '<text x="40" y="214" font-size="15" font-weight="700" fill="#1f3a5f">Spring Boot backend :8080</text>',
        b(40, 230, 250, 110, "Spring Security", ["SecurityConfig: URL -> role", "RoleBasedOidcUserService", "session + CSRF, JSON 401/403"], "#eef3fa"),
        b(330, 230, 240, 110, "Controllers", ["RoomController, StudentController", "StudentPortal, Auth", "@Valid request validation"]),
        b(610, 230, 250, 110, "GlobalExceptionHandler", ["exceptions -> JSON ErrorResponse", "400 / 404 / 409 ...", "never a stack trace"], "#fdeeee"),
        b(330, 390, 240, 110, "Services", ["HostelRoomService", "StudentService", "@Transactional, row locks"]),
        b(40, 390, 250, 110, "Mapper + DTOs", ["HostelMapper", "RoomResponse, ErrorResponse", "entities never exposed"]),
        b(610, 390, 250, 110, "Repositories (JPA)", ["Specifications (filters)", "SELECT ... FOR UPDATE", "Entities <-> tables"]),
        b(610, 570, 250, 90, "MySQL", ["database hostel_erp", "create / alter / insert scripts"], "#eef7ee"),
        arrow(145, 140, 145, 230, "/api/** (JSON)"),
        arrow(270, 70, 630, 70, "Login with Google (redirect)", -110, -8),
        arrow(755, 140, 200, 230, "", 0, 0),
        '<text x="470" y="182" font-size="12" fill="#444">verified e-mail -> role from DB</text>',
        arrow(290, 285, 330, 285),
        arrow(450, 340, 450, 390),
        arrow(570, 445, 610, 445),
        arrow(735, 500, 735, 570, "JDBC"),
        arrow(570, 285, 610, 285),
        arrow(330, 445, 290, 445),
    ]
    return dbdesign.svg(900, 680, "\n".join(parts))


def find_browser():
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              shutil.which("chrome"), shutil.which("msedge")):
        if c and pathlib.Path(c).exists():
            return c
    sys.exit("Chrome/Edge not found: needed to render the diagrams.")


def render_svg(svg_text, name):
    """SVG string -> PNG (2x scale) using a headless browser screenshot."""
    FIG_DIR.mkdir(exist_ok=True)
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg_text).groups())
    page = FIG_DIR / f"{name}.html"
    page.write_text(f'<!doctype html><html><body style="margin:0;background:#fff">'
                    + svg_text.replace('width="100%"', f'width="{int(w)}"') +
                    f'</body></html>', encoding="utf-8")
    png = FIG_DIR / f"{name}.png"
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={int(w)},{int(h)}",
                    f"--screenshot={png}", page.as_uri()],
                   check=True, timeout=120, capture_output=True)
    page.unlink()
    return png


# ============================================================================= docx helpers
def set_font(run_or_style, name=FONT, size=None, bold=None, italic=None, color=None):
    f = run_or_style.font
    f.name = name
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = RGBColor.from_string(color)
    el = run_or_style.element
    rpr = el.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rfonts.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def shade(element_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element_pr.append(shd)


def add_field(paragraph, instr):
    run = paragraph.add_run()
    for kind, text in (("begin", None), ("instr", instr), ("separate", None), ("end", None)):
        if kind == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        run._r.append(el)
    return run


def add_hyperlink(paragraph, url, text):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                          is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    for tag, val in (("w:rFonts", None), ("w:color", "1F4E99"), ("w:u", "single")):
        e = OxmlElement(tag)
        if tag == "w:rFonts":
            for a in ("w:ascii", "w:hAnsi", "w:cs"):
                e.set(qn(a), FONT)
        else:
            e.set(qn("w:val"), val)
        rpr.append(e)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`)")


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig = 0
        self.tab = 0
        self._setup_styles()
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Inches(11.69), Inches(8.27)
        for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, side, Inches(1))

    # ------------------------------------------------------------------ styles
    def _setup_styles(self):
        st = self.doc.styles
        normal = st["Normal"]
        set_font(normal, size=12)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for name, size, before in (("Heading 1", 14, 18), ("Heading 2", 12, 12), ("Heading 3", 12, 8)):
            s = st[name]
            set_font(s, size=size, bold=True, italic=(name == "Heading 3"), color="000000")
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(6)
            s.paragraph_format.line_spacing = 1.5
            s.paragraph_format.keep_with_next = True
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for name in ("List Bullet", "Caption"):
            set_font(st[name], size=12)
        for name in ("TOC 1", "TOC 2"):
            try:
                ts = st[name]
            except KeyError:
                from docx.enum.style import WD_STYLE_TYPE
                ts = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
                ts.base_style = normal
            ts.paragraph_format.line_spacing = 1.15
            ts.paragraph_format.space_after = Pt(2)
            if name == "TOC 2":
                ts.paragraph_format.left_indent = Inches(0.3)
        cap = st["Caption"]
        set_font(cap, size=12, bold=False, italic=True, color="000000")
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)

    # ------------------------------------------------------------------ text
    def _runs(self, par, text, size=None, bold=None):
        for piece in INLINE.split(text):
            if not piece:
                continue
            if piece.startswith("**"):
                r = par.add_run(piece[2:-2])
                set_font(r, size=size, bold=True)
            elif piece.startswith("`"):
                r = par.add_run(piece[1:-1])
                set_font(r, name=MONO, size=(size or 12) - 1.5)
            else:
                r = par.add_run(piece)
                set_font(r, size=size, bold=bold)
        return par

    def h1(self, text, page_break=False):
        h = self.doc.add_heading(text, level=1)
        h.paragraph_format.page_break_before = page_break
        return h

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text, align=None, **kw):
        par = self.doc.add_paragraph()
        if align is not None:
            par.alignment = align
        return self._runs(par, text, **kw)

    def bullets(self, items):
        for it in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(2)
            self._runs(par, it)

    def steps(self, items):
        for i, it in enumerate(items, 1):
            par = self.doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.35)
            par.paragraph_format.first_line_indent = Inches(-0.3)
            par.paragraph_format.space_after = Pt(2)
            self._runs(par, f"{i}.\t" + it)
            par.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))

    def quote(self, text):
        par = self.p(text)
        par.paragraph_format.left_indent = Inches(0.4)
        par.paragraph_format.right_indent = Inches(0.4)
        for r in par.runs:
            r.font.italic = True
        return par

    def code(self, text, size=8.5):
        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.line_spacing = 1.0
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.space_before = Pt(2)
        pf.space_after = Pt(8)
        pf.left_indent = Inches(0.1)
        ppr = par._p.get_or_add_pPr()
        shade(ppr, "F3F5F8")
        bdr = OxmlElement("w:pBdr")
        for side in ("top", "left", "bottom", "right"):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "4")
            e.set(qn("w:color"), "C8D1DC")
            bdr.append(e)
        ppr.append(bdr)
        lines = text.rstrip("\n").split("\n")
        for i, line in enumerate(lines):
            r = par.add_run(line)
            set_font(r, name=MONO, size=size)
            if i < len(lines) - 1:
                r.add_break()
        return par

    def caption(self, kind, text):
        if kind == "Figure":
            self.fig += 1
            n = self.fig
        else:
            self.tab += 1
            n = self.tab
        par = self.doc.add_paragraph(style="Caption")
        par.paragraph_format.keep_with_next = kind == "Table"
        r = par.add_run(f"{kind} {n}: {text}")
        set_font(r, size=12, italic=True)
        return par

    def table(self, header, rows, widths=None, caption=None):
        if caption:
            self.caption("Table", caption)
        t = self.doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            cell = t.rows[0].cells[i]
            shade(cell._tc.get_or_add_tcPr(), "DCE4EF")
            par = cell.paragraphs[0]
            self._cell_fmt(par)
            self._runs(par, h, bold=True)
        # repeat header row on every page
        trpr = t.rows[0]._tr.get_or_add_trPr()
        e = OxmlElement("w:tblHeader")
        e.set(qn("w:val"), "true")
        trpr.append(e)
        for row in rows:
            cells = t.add_row().cells
            for i, val in enumerate(row):
                par = cells[i].paragraphs[0]
                self._cell_fmt(par)
                self._runs(par, str(val))
        # keep short tables on one page (with their caption): every row keeps with the next
        if len(t.rows) <= 12:
            for row in t.rows[:-1]:
                for c in row.cells:
                    for par in c.paragraphs:
                        par.paragraph_format.keep_with_next = True
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Inches(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)
        return t

    @staticmethod
    def _cell_fmt(par):
        pf = par.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(2)
        pf.space_before = Pt(2)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def image(self, path, caption, width=6.2):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.paragraph_format.line_spacing = 1.0
        par.add_run().add_picture(str(path), width=Inches(width))
        self.caption("Figure", caption)

    def screenshot(self, name, width=6.2, ratio=0.55):
        caption = SCREENSHOTS[name]
        path = SHOT_DIR / name
        if path.exists():
            return self.image(path, caption, width)
        # placeholder: a bordered box naming the file to capture
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = t.rows[0].cells[0]
        cell.width = Inches(width)
        trpr = t.rows[0]._tr.get_or_add_trPr()
        hgt = OxmlElement("w:trHeight")
        hgt.set(qn("w:val"), str(int(width * ratio * 1440)))
        trpr.append(hgt)
        shade(cell._tc.get_or_add_tcPr(), "F7F7F7")
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = par.add_run(f"\n[ Screenshot: docs/report/screenshots/{name} ]")
        set_font(r, size=12, italic=True, color="777777")
        par.paragraph_format.keep_with_next = True
        self.caption("Figure", caption)

    # ------------------------------------------------------------------ page setup
    def start_numbered_section(self):
        """Cover page is section 1 (no number); the rest restarts numbering at 1, bottom-centre."""
        new = self.doc.add_section(WD_SECTION.NEW_PAGE)
        new.footer.is_linked_to_previous = False
        new.header.is_linked_to_previous = False
        fpar = new.footer.paragraphs[0]
        fpar.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(add_field(fpar, "PAGE"), size=12)
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:start"), "1")
        new._sectPr.append(pg)

    def toc(self):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = par.add_run("Table of Contents")
        set_font(r, size=14, bold=True)
        add_field(self.doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')

    def save(self):
        self.doc.save(DOCX_OUT)


# ============================================================================= content
def git_history():
    out = subprocess.run(["git", "log", "--reverse", "--date=short", "--format=%h|%ad|%s"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [line.split("|", 2) for line in out.strip().splitlines()]


def find_logo():
    """University logo (kept locally, git-ignored): docs/report/screenshots/*logo*.png"""
    return next(iter(sorted(SHOT_DIR.glob("*[Ll]ogo*.png"))), None)


def cover(r):
    d = r.doc
    logo = find_logo()

    def line(text, size=12, bold=False, before=0, after=4, italic=False):
        q = d.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_before = Pt(before)
        q.paragraph_format.space_after = Pt(after)
        rn = q.add_run(text)
        set_font(rn, size=size, bold=bold, italic=italic)
        return q

    if logo:
        # the logo already carries the institute name
        q = d.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_before = Pt(24)
        q.paragraph_format.space_after = Pt(18)
        q.add_run().add_picture(str(logo), width=Inches(4.2))
        line("CSE513B Enterprise Software Development", 12, before=4)
    else:
        cover_placeholder(r)
        line("International Institute of Information Technology Bangalore", 14, True, before=18)
        line("CSE513B Enterprise Software Development", 12, before=4)
    cover_rest(r, line)


def cover_placeholder(r):
    d = r.doc
    t = d.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Inches(2.2)
    trpr = t.rows[0]._tr.get_or_add_trPr()
    hgt = OxmlElement("w:trHeight")
    hgt.set(qn("w:val"), str(int(1.6 * 1440)))
    hgt.set(qn("w:hRule"), "exact")
    trpr.append(hgt)
    par = cell.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(36)
    rr = par.add_run("[ University Logo ]")
    set_font(rr, size=12, italic=True, color="999999")


def cover_rest(r, line):
    d = r.doc
    line("Mini Project Report", 14, True, before=40)
    line("Academic ERP", 14, True, before=18, after=0)
    line("Use Case 7.1: Student Hostel Room Allocation", 14, True, after=40)
    line("Submitted by", 12, italic=True, before=30, after=0)
    line("Yug Sahni (MT2026118)", 12, True)
    line("Submitted to", 12, italic=True, before=18, after=0)
    line("Prof. Sumanth S", 12, True)
    q = line("GitHub Repository", 12, italic=True, before=30, after=0)
    q = d.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_hyperlink(q, GITHUB, GITHUB)
    line("December 2026", 12, True, before=30)


def acknowledgement(r):
    """Unnumbered page after the cover (same section as the cover, so it has no page number)."""
    title = r.doc.add_paragraph()
    title.paragraph_format.page_break_before = True
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(18)
    set_font(title.add_run("Acknowledgement"), size=14, bold=True)
    r.p("I would like to express my sincere gratitude to **Prof. Sumanth S** for the guidance provided throughout the "
        "course CSE513B Enterprise Software Development. The concepts covered in class, from layered "
        "enterprise architecture and object-relational mapping to database design best practices, formed the "
        "foundation of this project.")
    r.p("I am also thankful to the teaching assistants for their support and feedback during the course, and to "
        "the International Institute of Information Technology Bangalore for providing the environment and "
        "resources that made this work possible.")
    r.p("Finally, I thank my family and friends for their constant encouragement.")
    for text, before in (("Yug Sahni", 48), ("MT2026118", 0), ("December 2026", 0)):
        q = r.doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        q.paragraph_format.space_before = Pt(before)
        q.paragraph_format.space_after = Pt(0)
        set_font(q.add_run(text), size=12, bold=(text == "Yug Sahni"))


def build(r, figs):
    cover(r)
    acknowledgement(r)
    r.start_numbered_section()
    r.toc()

    # ------------------------------------------------------------------ 1
    r.h1("1. Introduction", page_break=True)
    r.h2("1.1 Problem Statement")
    r.p("The Academic ERP of the institute manages students, employees, courses and hostels. This project "
        "implements use case **7.1, Student Hostel Room Allocation**:")
    r.quote("\u201cAllow the employee of estate to login and view all rooms. The list of rooms should display to "
            "whom the room is allocated or if it\u2019s available. The available rooms can be allocated to a "
            "particular student, or a present allocation may be modified. Allow the filtration of rooms by "
            "various criteria such as availability, floor etc.\u201d")
    r.h2("1.2 Objectives")
    r.bullets([
        "Let an employee of the Estate department log in with Google and see every hostel room, with the "
        "student it is allocated to or the label Available.",
        "Allocate an available room to a student who has no room, and modify a present allocation (give the "
        "room to another student, move the occupant to another room, or vacate it).",
        "Filter rooms by availability, floor and hostel, and search by room number, roll number or name.",
        "Provide Google OAuth login with role-based access control: **Admin** (Estate employee) and "
        "**Normal User** (student), using separate Google accounts.",
        "Validate every input and handle every expected error with a clear message, so that no expected "
        "error produces an HTTP 500.",
    ])
    r.h2("1.3 Scope")
    r.p("Only the classes of the Academic-ERP reference design that this use case needs are implemented: "
        "Department, Employee, Domain, Student and HostelRoom. Courses, grades, bills, placements and the "
        "room-swap application (use case 7.2) are outside the scope. A student can also log in to see their own "
        "allocation and the rooms that are still available, which gives the Normal User role a meaningful screen.")
    r.h2("1.4 Source Code and Commit History")
    r.p("The complete source code, database scripts and documentation are in the GitHub repository:")
    q = r.doc.add_paragraph()
    add_hyperlink(q, GITHUB, GITHUB)
    r.p("The project was built in small, self-contained commits so that the progress is visible step by step. "
        "Table 1 lists them in order.")
    r.table(["#", "Commit", "Description"],
            [(i, h, s) for i, (h, _, s) in enumerate(git_history(), 1)],
            widths=[0.4, 0.9, 5.0], caption="Commit history of the repository (oldest first)")

    # ------------------------------------------------------------------ 2
    r.h1("2. System Overview")
    r.h2("2.1 Technology Stack")
    r.table(["Layer", "Technology"], [
        ("Frontend", "React 19, Vite, React Router; plain CSS"),
        ("Backend", "Java 17, Spring Boot 3.5 (Web, Data JPA, Validation, Security, OAuth2 Client), Lombok, Maven"),
        ("Database", "MySQL 8 (InnoDB, utf8mb4), database `hostel_erp`"),
        ("Authentication", "Google OAuth 2.0 / OpenID Connect, session cookie with CSRF protection"),
        ("Testing", "JUnit 5, Spring Boot Test, MockMvc, H2 in-memory database (42 tests)"),
    ], widths=[1.4, 4.9], caption="Technology stack")
    r.h2("2.2 Architecture")
    r.p("The application follows the layered architecture covered in class. The React single-page application "
        "talks to the backend only through a JSON REST API under `/api`. In the backend every request passes "
        "through Spring Security (authentication and role check), then a controller (input validation), a "
        "service (business rules and transactions) and a repository (database access). Entities are converted "
        "to DTOs by a mapper, so database entities are never sent to the browser. Any exception is turned into a "
        "uniform JSON error by a single global exception handler.")
    r.image(figs["architecture"], "Architecture of the system", width=4.2)
    # ------------------------------------------------------------------ 3
    r.h1("3. Authentication and Role-Based Access Control")
    r.h2("3.1 Roles")
    r.table(["Role", "Who", "What the role can do"], [
        ("Admin", "An employee of the **Estate** department (table `employees`)",
         "View and filter all rooms, allocate, change the student, move, vacate"),
        ("Normal User", "A student (table `students`)", "View own profile and room, and the list of available rooms"),
    ], widths=[1.1, 2.4, 2.8], caption="Roles of the application")
    r.p("Two separate Google accounts are used for the demo: one is registered as the Estate Officer in "
        "`employees` (Admin) and the other as student MT2026118 in `students` (Normal User).")
    r.h2("3.2 Login Flow")
    r.steps([
        "The user clicks **Sign in with Google** and is redirected to Google by Spring Security "
        "(`/oauth2/authorization/google`).",
        "Google authenticates the user and returns to `/login/oauth2/code/google` with an ID token.",
        "`RoleBasedOidcUserService` reads the verified e-mail and looks it up in the ERP database. Google "
        "only proves who the user is; the role always comes from our own data.",
        "On success a session is created and the user is redirected to `/admin/rooms` (Admin) or `/student` "
        "(Normal User). On failure the user returns to the login page with the reason.",
    ])
    r.code("""Role resolveRole(String email) {
    Optional<Employee> employee =
            employeeRepository.findByEmailIgnoreCase(email);
    if (employee.isPresent()) {
        if (employee.get().isEstateEmployee()) return Role.ADMIN;
        throw reject("not_estate_employee",
                "Only employees of the Estate department can manage hostel rooms.");
    }
    if (studentRepository.findByEmailIgnoreCase(email).isPresent()) return Role.STUDENT;
    throw reject("unregistered",
            "The account " + email + " is not registered in the Academic ERP.");
}""")
    r.caption("Figure", "Role resolution in RoleBasedOidcUserService")
    r.h2("3.3 Authorisation Rules")
    r.p("`SecurityConfig` maps URLs to roles on the server: `/api/rooms/**` and `/api/students/**` need ADMIN, "
        "`/api/student/**` needs STUDENT, and every other `/api/**` URL needs a login. The frontend repeats the "
        "check only for navigation.")
    r.bullets([
        "A request without a session receives JSON **401** \u201cPlease log in to continue\u201d; a request with the "
        "wrong role receives JSON **403**. Both come from `JsonSecurityHandlers` instead of an HTML login page.",
        "The session is a cookie, so state-changing requests are protected against CSRF: the backend issues an "
        "`XSRF-TOKEN` cookie and the frontend sends it back in the `X-XSRF-TOKEN` header.",
        "In React, `ProtectedRoute` sends a user without the required role to the 403 page, and "
        "`AuthContext` holds the current user returned by `/api/auth/me`.",
    ])

    # ------------------------------------------------------------------ 4
    r.h1("4. Database Design")
    r.p("The complete database design is also submitted as a separate document "
        "(`docs/database-design/Database_Design_MT2026118.pdf`). This chapter summarises it.")
    r.h2("4.1 Conceptual Design: Class Diagram")
    r.p("Starting from the Academic-ERP reference diagram, only the classes needed for the use case are kept.")
    r.image(figs["class"], "UML class diagram of the relevant classes", width=4.3)
    r.table(["Association", "Multiplicity", "Meaning"], [
        ("Employee \u2013 Department", "0..* to 1", "Every employee works in one department; Estate employees are Admins."),
        ("Student \u2013 Domain", "0..* to 1", "Every student is enrolled in one programme and batch."),
        ("HostelRoom \u2013 Student", "0..1 to 0..1", "A room is available or allocated to exactly one student; a student holds at most one room."),
    ], widths=[1.8, 1.2, 3.3], caption="Associations of the class diagram")
    r.h2("4.2 Logical Design: OR Mapping")
    r.table(["Object concept", "Relational mapping", "Applied to"], [
        ("Class", "One table per class", "departments, employees, domains, students, hostel"),
        ("Object identity", "Surrogate primary key, BIGINT AUTO_INCREMENT", "every table"),
        ("Natural key", "UNIQUE constraint", "roll_number, email, (name, room_number), (program, batch)"),
        ("Many-to-one", "NOT NULL foreign key on the \u2018many\u2019 side", "employees.department, students.domain"),
        ("Optional one-to-one", "Nullable foreign key + UNIQUE", "hostel.student_id"),
        ("Derived attribute", "Not stored, computed in Java", "isAvailable(), getFullName(), isEstateEmployee()"),
    ], widths=[1.5, 2.4, 2.4], caption="Object-relational mapping rules")
    r.p("The allocation is stored as `hostel.student_id`. Allocating, changing or vacating is then a single update "
        "of the room, \u201cavailable\u201d simply means `student_id IS NULL`, and the UNIQUE constraint on the column "
        "guarantees that a student never holds two rooms. `ON DELETE SET NULL` frees the room if a student record "
        "is deleted. All relations are in BCNF.")
    r.image(figs["schema"], "Relational schema with foreign keys", width=4.3)
    r.h2("4.3 Implementation Design: SQL Scripts")
    r.p("The schema is implemented by scripts that follow the practice taught in class. Their full text is in "
        "the `database/` folder of the repository and in the database design document.")
    r.p("`create_hostel_erp.sql` creates the database, tables, primary keys, NOT NULL and UNIQUE constraints; "
        "`alter_hostel_erp.sql` adds the foreign keys with their referential actions, CHECK constraints and the "
        "indexes used by the filters; `insert_hostel_erp.sql` loads the seed data (4 departments, 4 employees, "
        "5 domains, 20 students and 30 rooms, 12 of them allocated); `drop_hostel_erp.sql` resets the demo.")
    r.bullets([
        "Every constraint is named (`pk_`, `uk_`, `fk_`, `chk_`, `idx_`), so it can be altered later and the "
        "application can recognise it (for example `uk_hostel_student` becomes a friendly 409 message).",
        "Photographs are stored as file paths, never as BLOBs.",
        "The application runs with `ddl-auto=validate`: the scripts own the schema and Hibernate only checks "
        "that the entities match it.",
    ])

    # ------------------------------------------------------------------ 5
    r.h1("5. Backend Implementation")
    r.h2("5.1 Layers")
    r.table(["Layer", "Classes", "Responsibility"], [
        ("Controller", "RoomController, StudentController, StudentPortalController, AuthController",
         "HTTP mapping and input validation (`@Valid`, `@Min`, `@Size`)"),
        ("Service", "HostelRoomService, StudentService", "Business rules, transactions, row locking"),
        ("Repository", "HostelRoomRepository, HostelRoomSpecifications, StudentRepository, EmployeeRepository",
         "JPA queries, dynamic filters, SELECT ... FOR UPDATE"),
        ("Entity", "Department, Employee, Domain, Student, HostelRoom", "Mapped one-to-one to the tables"),
        ("DTO / Mapper", "RoomResponse, AllocationRequest, ErrorResponse, ...; HostelMapper", "Shapes of the API"),
        ("Exception", "ResourceNotFound, AllocationConflict, BadRequest; GlobalExceptionHandler", "Errors to JSON"),
    ], widths=[1.1, 2.9, 2.3], caption="Backend layers")
    r.h2("5.2 Allocation Rules")
    r.table(["Operation", "Rule"], [
        ("Allocate", "Only an available room; only a student who has no room yet."),
        ("Change student", "Only an allocated room; the new student must have no room and differ from the current one."),
        ("Move (transfer)", "The occupant moves to another available room; the old room becomes available."),
        ("Vacate", "Only an allocated room; the room becomes available."),
    ], widths=[1.5, 4.8], caption="Business rules enforced by HostelRoomService")
    r.code("""@Transactional
public RoomResponse allocate(Long roomId, Long studentId) {
    HostelRoom room = lockRoom(roomId);          // SELECT ... FOR UPDATE, 404 if missing
    if (!room.isAvailable()) {
        throw new AllocationConflictException("Room " + label(room)
                + " is already allocated to " + room.getStudent().getRollNumber());
    }
    Student student = findStudentWithoutRoom(studentId);  // 404 / 409
    room.setStudent(student);
    return mapper.toRoomResponse(roomRepository.saveAndFlush(room));
}""")
    r.caption("Figure", "Allocating a room in HostelRoomService")
    r.h2("5.3 Concurrency")
    r.p("Two estate employees may work at the same time. Every change first locks the room row with a pessimistic "
        "write lock (`findByIdForUpdate`), so the second request waits and then sees the new state, returning a "
        "409 instead of a double allocation. A move locks both rooms in id order to avoid deadlocks, and the "
        "unique constraint on `hostel.student_id` is a final safety net at the database level. Filters are JPA "
        "`Specification`s combined with `Specification.allOf`, and an entity graph loads each room's student in "
        "the same query (no N+1 problem).")
    r.h2("5.4 REST API")
    r.table(["Method", "URL", "Role", "Purpose"], [
        ("GET", "/api/auth/me", "any", "Current user and role"),
        ("GET", "/api/rooms?status=&floor=&hostel=&search=", "Admin", "List and filter rooms, with counts"),
        ("GET", "/api/rooms/filters", "Admin", "Hostel names and floors for the filters"),
        ("POST", "/api/rooms/{id}/allocation", "Admin", "Allocate an available room"),
        ("PUT", "/api/rooms/{id}/allocation", "Admin", "Give the room to another student"),
        ("DELETE", "/api/rooms/{id}/allocation", "Admin", "Vacate the room"),
        ("POST", "/api/rooms/{id}/transfer", "Admin", "Move the occupant to another room"),
        ("GET", "/api/students/without-room", "Admin", "Students that can be allocated"),
        ("GET", "/api/student/room", "Student", "Own allocation"),
        ("GET", "/api/student/available-rooms", "Student", "Rooms still available"),
    ], widths=[0.8, 2.9, 0.8, 1.8], caption="REST API")

    # ------------------------------------------------------------------ 6
    r.h1("6. Validation and Exception Handling")
    r.p("Validation is done in three places, and every expected error is answered with a clear message and the "
        "correct HTTP status. A 500 is returned only for a truly unexpected fault, and even then without a stack trace "
        "(`server.error.include-stacktrace=never`).")
    r.bullets([
        "**Frontend:** required fields are checked before sending (for example \u201cPlease select a student\u201d), "
        "and only valid choices are offered (only students without a room, only available target rooms).",
        "**Request validation:** Bean Validation on DTOs and parameters, for example `@NotNull @Positive studentId`, "
        "`floor` between 0 and 50, `search` at most 50 characters, `status` limited to AVAILABLE or ALLOCATED.",
        "**Business rules:** checked in the service with the row locked; a violation throws a custom exception.",
    ])
    r.table(["Situation", "Exception", "HTTP"], [
        ("Missing or invalid field, bad JSON, wrong parameter type", "MethodArgumentNotValid, TypeMismatch, NotReadable", "400"),
        ("Not logged in", "AuthenticationException (JsonSecurityHandlers)", "401"),
        ("Wrong role or missing CSRF token", "AccessDeniedException", "403"),
        ("Room, student or URL does not exist", "ResourceNotFoundException, NoResourceFound", "404"),
        ("Wrong HTTP method / content type", "MethodNotSupported, MediaTypeNotSupported", "405 / 415"),
        ("Room already allocated, student already has a room", "AllocationConflictException", "409"),
        ("Concurrent change caught by the database or a lock", "DataIntegrityViolation, PessimisticLockingFailure", "409"),
    ], widths=[2.6, 2.9, 0.8], caption="Exceptions handled by GlobalExceptionHandler")
    r.p("Every error is returned in one JSON shape, `{timestamp, status, error, message, path, fieldErrors}`, "
        "which the frontend shows inside the dialog or page.")

    # ------------------------------------------------------------------ 7
    r.h1("7. Frontend Implementation")
    r.p("The React application is split into an API layer (`api/client.js` adds the CSRF header and turns error "
        "JSON into an `ApiError`), authentication state (`AuthContext`, `ProtectedRoute`), pages (`LoginPage`, "
        "`AdminRoomsPage`, `StudentHomePage`, `ForbiddenPage`, `NotFoundPage`) and components (`RoomFilters`, "
        "`RoomTable`, `AllocationDialog`, `TransferDialog`, `VacateDialog`, `Toast`, `ErrorAlert`).")

    # ------------------------------------------------------------------ 8
    r.h1("8. Demonstration")
    r.h2("8.1 Google Login with Both Roles")
    f = r.fig  # screenshots follow in this order: admin rooms, allocate, student, forbidden
    r.p(f"Signing in with the Admin Google account opens the room list (Figure {f + 1}); signing in with the "
        f"student account opens the student page (Figure {f + 3}). A Google account that is in neither table is "
        "sent back to the login page with \u201cnot registered in the Academic ERP\u201d, and a student who opens "
        f"an admin URL gets the 403 page (Figure {f + 4}).")
    r.h2("8.2 Normal Flow")
    r.steps([
        "**View all rooms** with hostel, floor, room number, status and the student or Available.",
        "**Filter** by availability, floor and hostel, and search by room number, roll number or name.",
        "**Allocate** an available room to a student without a room.",
        "**Modify** an allocation: change the student, move the occupant, or vacate the room.",
        "**Student view:** the student sees the allocated room after logging in.",
    ])
    r.screenshot("01_admin_rooms.png", 6.2)
    r.screenshot("02_allocate_dialog.png", 6.2)
    r.screenshot("03_student_home.png", 6.2)
    r.h2("8.3 Exception Flow")
    r.table(["Action", "Result"], [
        ("Click Allocate without selecting a student", "Inline message \u201cPlease select a student\u201d"),
        ("Allocate the same room in two tabs", "Second tab: 409 \u201cRoom ... is already allocated to ...\u201d"),
        ("Vacate the same room twice", "409 \u201cRoom ... is already available\u201d"),
        ("`/api/rooms?status=FREE` or `?floor=-1`", "400 with a clear message / field error"),
        ("`/api/rooms/999`", "404 \u201cRoom with id 999 was not found\u201d"),
        ("Student calls `/api/rooms`; not logged in", "403 / 401 as JSON"),
        ("Backend stopped, click Refresh", "\u201cCannot reach the server. Is the backend running?\u201d"),
    ], widths=[3.0, 3.3], caption="Exception flow scenarios")
    r.screenshot("04_forbidden.png", 5.4)
    r.screenshot("05_conflict_409.png", 6.2)
    r.screenshot("06_api_400.png", 4.6, 0.44)

    # ------------------------------------------------------------------ 9
    r.h1("9. Testing")
    r.p("The backend has 42 automated tests (`mvn test`) that run against an H2 database in MySQL mode with a "
        "small data set. They call the real REST API through MockMvc with an Admin, a Student or no user, so "
        "they test security, validation and business rules together.")
    r.p("They cover listing and every filter, allocate, change student, move and vacate with all their rule "
        "violations (400, 404, 409), the security rules (401, 403, missing CSRF token) and role resolution for "
        "Estate employees, other employees, students and unknown accounts. All 42 tests pass.")

    # ------------------------------------------------------------------ 10
    r.h1("10. Where to Change the Software")
    r.p("A request always follows the same path, so each kind of change has a fixed place:")
    r.code("React page/component -> src/api/*.js -> SecurityConfig (role) -> Controller (validation)\n"
           "  -> Service (rules, @Transactional) -> Repository / Specification -> Entity <-> MySQL table\n"
           "  <- Mapper (Entity -> DTO) <- JSON;  errors: GlobalExceptionHandler -> ErrorResponse")
    r.table(["Change", "Places to modify"], [
        ("New filter (e.g. by domain)", "HostelRoomSpecifications (new spec), HostelRoomService.listRooms, RoomController "
         "parameter, RoomFilters.jsx and AdminRoomsPage.jsx, a test"),
        ("New column on rooms (e.g. room type)", "New alter_*.sql script and insert data, HostelRoom entity, RoomResponse "
         "and HostelMapper, RoomTable.jsx"),
        ("Shared rooms (capacity > 1)", "Design change: new table room_allocation(room_id, student_id UNIQUE), capacity "
         "column, HostelRoom @OneToMany, availability rule in the service and specification"),
        ("New business rule", "HostelRoomService only; throw AllocationConflictException and it becomes a 409 automatically"),
        ("New role / other department", "Role enum, RoleBasedOidcUserService.resolveRole, SecurityConfig rules and "
         "login redirect, App.jsx routes with ProtectedRoute"),
        ("Change the login accounts", "Data only: employees.email (Estate) and students.email"),
        ("New error type / message", "Custom exception in the service, or a new @ExceptionHandler; field messages on DTO annotations"),
        ("Configuration", "application.properties (DB, Google client, frontend URL), vite.config.js (proxy)"),
    ], widths=[2.0, 4.3], caption="Where to change the software")

    # ------------------------------------------------------------------ 11
    r.h1("11. Conclusion")
    r.p("The project delivers the complete use case 7.1. An Estate employee logs in with Google, sees every room "
        "with its occupant or availability, filters the list, allocates rooms and modifies allocations, while a "
        "student logs in with a separate account to see their own room. The design follows the layered "
        "architecture and the Academic-ERP database reference, the schema is created by named, ordered SQL scripts, "
        "and every expected error, including concurrent changes by two employees, produces a clear message instead "
        "of a server error.")
    r.p("Possible extensions are shared rooms with a capacity, an allocation history table, room-swap requests by "
        "students (use case 7.2) and e-mail notification of an allocation.")


# ============================================================================= Word -> PDF
def export_pdf():
    ps = f"""
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false
try {{
  $d = $w.Documents.Open('{DOCX_OUT}')
  foreach ($i in -20, -21) {{
    $pf = $d.Styles.Item($i).ParagraphFormat
    $pf.LineSpacingRule = 0; $pf.SpaceAfter = 2; $pf.SpaceBefore = 0
  }}
  foreach ($t in $d.TablesOfContents) {{ $t.Update() }}
  $d.Fields.Update() | Out-Null
  $d.Save()
  $d.ExportAsFixedFormat('{PDF_OUT}', 17)
  Write-Output ("pages=" + $d.ComputeStatistics(2))
  $d.Close()
}} finally {{ $w.Quit() }}
"""
    res = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                         capture_output=True, text=True, timeout=300)
    print(res.stdout.strip(), res.stderr.strip())


def main():
    figs = {
        "architecture": render_svg(architecture_svg(), "architecture"),
        "class": render_svg(dbdesign.class_diagram(), "class_diagram"),
        "schema": render_svg(dbdesign.schema_diagram(), "schema_diagram"),
    }
    SHOT_DIR.mkdir(exist_ok=True)
    r = Report()
    build(r, figs)
    r.save()
    print("wrote", DOCX_OUT)
    missing = [n for n in SCREENSHOTS if not (SHOT_DIR / n).exists()]
    if missing:
        print("screenshots still missing:", ", ".join(missing))
    if "--no-pdf" not in sys.argv:
        export_pdf()
        print("wrote", PDF_OUT)


if __name__ == "__main__":
    main()

"""
Builds docs/database-design/Database_Design_MT2026118.pdf  (Deliverable #2).

  1. Conceptual design  - UML class diagram (SVG)
  2. Logical design     - object-relational mapping + relational schema diagram (SVG)
  3. Implementation     - the SQL scripts from database/ embedded verbatim

Usage:  python docs/database-design/build_pdf.py
Needs Microsoft Edge or Google Chrome (headless print-to-pdf).
"""
import html
import re
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DB_DIR = ROOT / "database"
HTML_OUT = HERE / "Database_Design_MT2026118.html"
PDF_OUT = HERE / "Database_Design_MT2026118.pdf"

SCRIPTS = ["create_hostel_erp.sql", "alter_hostel_erp.sql", "insert_hostel_erp.sql", "drop_hostel_erp.sql"]

# --------------------------------------------------------------------------- SVG helpers
HEADER_H, LINE_H, PAD = 32, 19, 8
NAVY = "#1f3a5f"


def box(x, y, w, title, sections, stereotype=None, highlight=False):
    """A UML-style box: title + one or more compartments of text lines. Returns (svg, height)."""
    parts = []
    h_title = HEADER_H + (14 if stereotype else 0)
    heights = [PAD + max(len(lines), 0) * LINE_H + (PAD if lines else 6) for lines in sections]
    total = h_title + sum(heights)
    fill = "#eef3fa" if highlight else "#f7f9fc"
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{total}" fill="#fff" stroke="{NAVY}" stroke-width="1.4"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h_title}" fill="{fill}" stroke="{NAVY}" stroke-width="1.4"/>')
    ty = y + 21
    if stereotype:
        parts.append(f'<text x="{x + w / 2}" y="{ty - 2}" text-anchor="middle" font-size="11" fill="#555">&#171;{stereotype}&#187;</text>')
        ty += 14
    parts.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="14" font-weight="700" fill="{NAVY}">{html.escape(title)}</text>')
    cy = y + h_title
    for lines, sh in zip(sections, heights):
        parts.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="{NAVY}" stroke-width="1"/>')
        ly = cy + PAD + 13
        for line in lines:
            weight = ' font-weight="600"' if line.startswith(("PK", "+ id", "PK,")) else ""
            deco = ' text-decoration="underline"' if line.startswith("PK") else ""
            parts.append(f'<text x="{x + 10}" y="{ly}" font-size="12.5" font-family="Consolas, monospace"{weight}{deco}>{html.escape(line)}</text>')
            ly += LINE_H
        cy += sh
    return "\n".join(parts), total


def label(x, y, text, anchor="start", size=12, italic=False, color="#222"):
    style = ' font-style="italic"' if italic else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{style}>{html.escape(text)}</text>'


def vline(x, y1, y2, arrow=False):
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#222" stroke-width="1.4"{marker}/>'


def svg(width, height, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" font-family="Segoe UI, Arial, sans-serif">
<defs><marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10" fill="none" stroke="#222" stroke-width="1.4"/></marker></defs>
{body}
</svg>'''


# --------------------------------------------------------------------------- 1. class diagram
def class_diagram():
    parts = []
    dep, dep_h = box(40, 30, 270, "Department", [
        ["- departmentId : Long", "- name : String", "- capacity : Integer"], []])
    emp, emp_h = box(40, 250, 270, "Employee", [
        ["- employeeId : Long", "- firstName : String", "- lastName : String", "- email : String",
         "- title : String", "- photographPath : String"],
        ["+ isEstateEmployee() : boolean"]])
    dom, dom_h = box(590, 30, 270, "Domain", [
        ["- domainId : Long", "- program : String", "- batch : Integer", "- capacity : Integer",
         "- qualification : String"], []])
    stu, stu_h = box(590, 250, 270, "Student", [
        ["- studentId : Long", "- rollNumber : String", "- firstName : String", "- lastName : String",
         "- email : String", "- photographPath : String", "- cgpa : BigDecimal", "- totalCredits : Integer",
         "- graduationYear : Integer"],
        ["+ getFullName() : String"]])
    room_y = 250 + stu_h + 90
    room, room_h = box(590, room_y, 270, "HostelRoom", [
        ["- id : Long", "- name : String", "- floor : Integer", "- roomNumber : String"],
        ["+ isAvailable() : boolean"]], highlight=True)
    parts += [dep, emp, dom, stu, room]

    # Department 1 ---- 0..* Employee
    parts.append(vline(175, 30 + dep_h, 250))
    parts.append(label(183, 30 + dep_h + 16, "1"))
    parts.append(label(183, 244, "0..*"))
    parts.append(label(165, (30 + dep_h + 250) / 2 + 4, "works in", "end", italic=True))
    # Domain 1 ---- 0..* Student
    parts.append(vline(725, 30 + dom_h, 250))
    parts.append(label(733, 30 + dom_h + 16, "1"))
    parts.append(label(733, 244, "0..*"))
    parts.append(label(715, (30 + dom_h + 250) / 2 + 4, "enrolled in", "end", italic=True))
    # Student 0..1 ---- 0..1 HostelRoom
    s_bottom = 250 + stu_h
    parts.append(vline(725, s_bottom, room_y))
    parts.append(label(733, s_bottom + 16, "0..1"))
    parts.append(label(733, room_y - 6, "0..1"))
    parts.append(label(715, (s_bottom + room_y) / 2 + 4, "allocated to", "end", italic=True))

    # Role note
    ny = 250 + emp_h + 50
    parts.append(f'<path d="M40,{ny} h250 l20,20 v120 h-270 z" fill="#fffbea" stroke="#b08900"/>')
    parts.append(f'<path d="M290,{ny} v20 h20" fill="none" stroke="#b08900"/>')
    note = ["RBAC (derived from the data):",
            "Employee whose Department is",
            "'Estate'  ->  ADMIN",
            "(view / filter / allocate / modify)",
            "Student   ->  NORMAL USER",
            "(view own room, available rooms)"]
    for i, t in enumerate(note):
        parts.append(label(52, ny + 22 + i * 19, t, size=12.5, color="#5c4700"))
    height = max(room_y + room_h, ny + 140) + 20
    return svg(900, height, "\n".join(parts))


# --------------------------------------------------------------------------- 2. relational schema diagram
def schema_diagram():
    parts = []
    dep, dep_h = box(40, 30, 300, "departments", [
        ["PK department_id  BIGINT", "   name           VARCHAR(50)  UQ", "   capacity       INT"]], stereotype="table")
    emp, emp_h = box(40, 250, 300, "employees", [
        ["PK employee_id    BIGINT", "   first_name     VARCHAR(50)", "   last_name      VARCHAR(50)",
         "   email          VARCHAR(100) UQ", "   title          VARCHAR(50)", "   photograph_path VARCHAR(255)",
         "FK department     BIGINT"]], stereotype="table")
    dom, dom_h = box(560, 30, 300, "domains", [
        ["PK domain_id      BIGINT", "   program        VARCHAR(50)", "   batch          INT",
         "   capacity       INT", "   qualification  VARCHAR(100)"]], stereotype="table")
    stu, stu_h = box(560, 250, 300, "students", [
        ["PK student_id     BIGINT", "   roll_number    VARCHAR(20)  UQ", "   first_name     VARCHAR(50)",
         "   last_name      VARCHAR(50)", "   email          VARCHAR(100) UQ", "   photograph_path VARCHAR(255)",
         "   cgpa           DECIMAL(4,2)", "   total_credits  INT", "   graduation_year INT",
         "FK domain         BIGINT"]], stereotype="table")
    room_y = 250 + stu_h + 80
    room, room_h = box(560, room_y, 300, "hostel", [
        ["PK id             BIGINT", "   name           VARCHAR(50)", "   floor          INT",
         "   room_number    VARCHAR(10)", "FK student_id     BIGINT  NULL UQ"]], stereotype="table", highlight=True)
    parts += [dep, emp, dom, stu, room]

    # FK arrows point from the child (FK) to the parent (PK)
    parts.append(vline(190, 250, 30 + dep_h, arrow=True))
    parts.append(label(200, (30 + dep_h + 250) / 2 + 4, "employees.department → departments", size=11.5))
    parts.append(vline(710, 250, 30 + dom_h, arrow=True))
    parts.append(label(720, (30 + dom_h + 250) / 2 + 4, "students.domain → domains", size=11.5))
    parts.append(vline(710, room_y, 250 + stu_h, arrow=True))
    parts.append(label(720, (250 + stu_h + room_y) / 2 + 4, "hostel.student_id → students", size=11.5))

    ky = 250 + emp_h + 40
    legend = ["PK  primary key (surrogate, AUTO_INCREMENT)", "FK  foreign key   UQ  unique",
              "Arrow: child FK  →  parent PK"]
    for i, t in enumerate(legend):
        parts.append(label(40, ky + i * 20, t, size=12, color="#444"))
    height = max(room_y + room_h, ky + 60) + 20
    return svg(900, height, "\n".join(parts))


# --------------------------------------------------------------------------- HTML
def mask_login_emails(text):
    """The demo login accounts are real Gmail addresses; the document shows placeholders instead."""
    def line_mask(line):
        if "@gmail.com" not in line:
            return line
        placeholder = ("estate.admin@example.com" if "(Admin)" in line
                       else "student.user@example.com" if "(Normal User)" in line
                       else "user@example.com")
        return re.sub(r"[\w.+-]+@gmail\.com", placeholder, line)
    return "\n".join(line_mask(l) for l in text.split("\n"))


def sql_block(number, name):
    text = mask_login_emails((DB_DIR / name).read_text(encoding="utf-8"))
    return f'<h3>4.{number} <code>{name}</code></h3>\n<pre>{html.escape(text)}</pre>'


def cover_logo():
    """Institute logo for the cover, kept locally with the report screenshots (git-ignored).
    Without it the cover shows the institute name as text, like the report."""
    logo = next(iter(sorted((HERE.parent / "report" / "screenshots").glob("*[Ll]ogo*.png"))), None)
    if logo:
        return f'  <p class="logo"><img src="../report/screenshots/{logo.name}" alt="Institute logo"></p>'
    return '  <p class="inst">International Institute of Information Technology Bangalore</p>'


def build_html():
    template = (HERE / "template.html").read_text(encoding="utf-8")
    return (template
            .replace("{{CLASS_DIAGRAM}}", class_diagram())
            .replace("{{SCHEMA_DIAGRAM}}", schema_diagram())
            .replace("{{LOGO}}", cover_logo())
            .replace("{{SCRIPTS}}", "\n".join(sql_block(i, s) for i, s in enumerate(SCRIPTS, 1))))


def find_browser():
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"), shutil.which("google-chrome"), shutil.which("chromium"),
    ]
    return next((c for c in candidates if c and pathlib.Path(c).exists()), None)


def main():
    HTML_OUT.write_text(build_html(), encoding="utf-8")
    print("wrote", HTML_OUT)
    browser = find_browser()
    if not browser:
        sys.exit("Edge/Chrome not found - open the HTML file and print it to PDF manually.")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF_OUT}", HTML_OUT.as_uri()], check=True, timeout=120)
    print("wrote", PDF_OUT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Resume tools for the job-search-autopilot skill.

  resume.py check master_resume.md tailored.md    find anything the master resume doesn't back up
  resume.py build tailored.md out.docx            make a clean one column Word file
"""
import re, sys

# Words that claim more than the person may have done
BIG = set("led lead owned managed directed headed founded architected spearheaded pioneered launched expert advanced fluent "
          "certified senior principal chief supervised hired drove transformed mastered".split())
SMALL = set("a an and are as at be been by for from has have in into is it its of on or per than that the their them they this to up was were "
            "which who will with while across over under after before each every all both more most new using through within where when "
            "helping help helped work worked working role team teams strong skilled experienced experience years year".split())


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def stem(w):
    w = w.lower().strip(".'’")
    w = re.sub(r"['’]s$", "", w)
    for end in ("ings", "ing", "ied", "ies", "ed", "es", "s", "e"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[:-len(end)]
            break
    return w[:-1] if len(w) > 4 and w[-1] == w[-2] else w


def words(t):
    return re.findall(r"[A-Za-z][A-Za-z0-9+#.'’/]*[A-Za-z0-9+#]|[A-Za-z]", t)


def numbers(t):
    return re.findall(r"\$?\d[\d,]*(?:\.\d+)?\s?(?:%|percent|[kKmM]\b|\+)?", t)


def nkey(n):
    return re.sub(r"[,\s]", "", n.lower()).replace("percent", "%")


def heads(t):
    return [re.sub(r"\s+", " ", l[4:]).strip() for l in t.splitlines() if l.startswith("### ")]


def check(master, new):
    m, n = read(master), read(new)
    have = {stem(x) for w in words(m) for x in [w, *re.split(r"[/.]", w)] if x}
    nums = {nkey(x) for x in numbers(m)}
    must, look = [], []
    for h in heads(n):
        if h not in heads(m):
            must.append(f'Job or school line changed: "{h}"')
    for x in dict.fromkeys(numbers(n)):
        if nkey(x) not in nums:
            must.append(f"Number not in the master resume: {x.strip()}")
    body = [l for l in n.splitlines() if not l.startswith("### ")]
    top = n.split("\n## ")[0].splitlines()
    line = next((l.strip("* ") for l in top if l.startswith("**")), "")
    if line and line not in m:
        look.append(f'headline "{line}" (only if they have done this kind of work)')
        body = [l for l in body if l.strip("* ") != line]
    seen = set()
    for l in body:
        text = re.sub(r"^[#\-*\s]+", "", l)
        for i, w in enumerate(words(text)):
            k = stem(w)
            parts = [stem(p) for p in re.split(r"[/.]", w) if p]
            if k in seen or k in have or w.lower() in SMALL or (len(parts) > 1 and all(p in have for p in parts)):
                continue
            seen.add(k)
            if w.lower() in BIG:
                must.append(f'Bigger claim than the master resume makes: "{w}"')
            elif (i > 0 and w[0].isupper() and not l.startswith("#")) or re.search(r"[A-Z].*[A-Z]|[0-9+#]", w):
                must.append(f'Name, tool or skill not in the master resume: "{w}"')
            else:
                look.append(w)
    print("MUST FIX" if must else "MUST FIX: nothing")
    for x in must:
        print("  - " + x)
    print("LOOK AT (new wording, make sure it's true): " + (", ".join(look) or "nothing"))
    print("This only catches what it can see. Read both files side by side too.")
    sys.exit(1 if must else 0)


def build(src, out):
    try:
        from docx import Document
        from docx.enum.text import WD_TAB_ALIGNMENT
        from docx.shared import Inches, Pt, RGBColor
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
    except ImportError:
        print("python-docx is missing. Run: pip install python-docx")
        sys.exit(1)
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    s.left_margin = s.right_margin = Inches(.8)
    s.top_margin = s.bottom_margin = Inches(.65)
    base = d.styles["Normal"]
    base.font.name, base.font.size = "Calibri", Pt(11)
    base.paragraph_format.space_after, base.paragraph_format.space_before = Pt(2), Pt(0)
    for name, size, before in (("Title", 22, 0), ("Heading 1", 12.5, 10), ("Heading 2", 11.5, 6)):
        st = d.styles[name]
        st.font.name, st.font.size, st.font.bold = "Calibri", Pt(size), True
        st.font.color.rgb = RGBColor(0x10, 0x26, 0x1E)
        fonts = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(fonts.attrib):
            if a.endswith("Theme"):
                del fonts.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(a), "Calibri")
        st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(before), Pt(2)
        st.paragraph_format.keep_with_next = True
        for b in st.element.pPr.findall(qn("w:pBdr")):
            st.element.pPr.remove(b)

    def rich(p, t):
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", t)
        for part in re.split(r"(\*\*[^*]+\*\*)", t):
            if part:
                p.add_run(part.strip("*") if part.startswith("**") else part).bold = part.startswith("**") or None
        return p

    for l in read(src).splitlines():
        l = l.rstrip()
        if not l:
            continue
        if l.startswith("# "):
            d.add_paragraph(l[2:], style="Title")
        elif l.startswith("## "):
            p = d.add_paragraph(l[3:].upper(), style="Heading 1")
            b = OxmlElement("w:pBdr")
            e = OxmlElement("w:bottom")
            for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "0C8A60")):
                e.set(qn("w:" + k), v)
            b.append(e)
            p._p.get_or_add_pPr().append(b)
        elif l.startswith("### "):
            bits = [x.strip() for x in l[4:].split("|")]
            p = d.add_paragraph(style="Heading 2")
            p.paragraph_format.tab_stops.add_tab_stop(Inches(6.9), WD_TAB_ALIGNMENT.RIGHT)
            p.add_run(", ".join(bits[:-1]) if len(bits) > 1 else bits[0])
            if len(bits) > 1:
                p.add_run("\t" + bits[-1]).bold = False
        elif re.match(r"[-*] ", l):
            rich(d.add_paragraph(style="List Bullet"), l[2:])
        else:
            rich(d.add_paragraph(), l)
    d.core_properties.author = d.core_properties.comments = ""
    d.save(out)
    print("Saved " + out)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("check", "build"):
        print(__doc__)
        sys.exit(2)
    {"check": check, "build": build}[sys.argv[1]](*sys.argv[2:])

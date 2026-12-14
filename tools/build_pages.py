"""Build separate, search-friendly pages for Learn & Grow Academy.

Reads the `resources` and `examPapers` lists from index.html, then writes:
  pages/<grade>-worksheets.html, pages/<subject>-worksheets.html,
  pages/<board>-<subject>-practice-papers.html, pages/index.html
and rewrites sitemap.xml (also listing quiz/*.html).

Run from the repository folder after adding new worksheets or papers:
    python3 tools/build_pages.py        (needs Python 3 and Node.js)
"""
import html, json, os, re, subprocess, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://summaraqasim1-del.github.io/learn-and-grow/"
E = html.escape


def extract(src, name):
    """Return the JS array literal assigned to `const name = [...]`."""
    i = src.index(f"const {name} = [") + len(f"const {name} = ")
    depth, j, q = 0, i, None
    while True:
        c = src[j]
        if q:
            if c == "\\": j += 1
            elif c == q: q = None
        elif c in "\"'`": q = c
        elif c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: return src[i:j + 1]
        j += 1


def load():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    js = "const resources=" + extract(src, "resources") + ";const examPapers=" + extract(src, "examPapers") + \
         ";process.stdout.write(JSON.stringify({resources,examPapers}))"
    data = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    m = re.search(r"const worksheetPreviews = (\{.*?\});", src, re.S)
    prev = json.loads(subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(" + m.group(1) + "))"],
                                     capture_output=True, text=True, check=True).stdout)
    return data["resources"], data["examPapers"], prev


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("–", "-").replace("&", "and")).strip("-")


HEAD = """<!DOCTYPE html><html lang="en"><head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-N8PBNEYY7B"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-N8PBNEYY7B');
</script><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{site}{path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{site}{path}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/site.css"></head><body>
<header><div class="wrap nav"><a class="brand" href="../index.html"><span class="logo">L<i>&amp;</i>G</span><span>Learn &amp; Grow Academy<small>Worksheets to Exam Prep · Early Years to Grade 12</small></span></a>
<nav><a href="../index.html">Home</a><a href="../index.html#grades">Grade Levels</a><a href="../index.html#exam-prep">Exam Prep</a><a href="index.html">All pages</a></nav></div></header><main>
<div class="hero"><div class="wrap"><div class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">All pages</a> › {crumb}</div><h1>{h1}</h1><p>{intro}</p></div></div>"""
FOOT = """</main><footer><div class="wrap">© Learn &amp; Grow Academy · Worksheets to Exam Prep · <a href="../index.html">Home</a> · <a href="index.html">All pages</a> · <a href="mailto:learnandgrow.pk26@gmail.com">learnandgrow.pk26@gmail.com</a></div></footer></body></html>"""

GRADES = [("Early Years", ["Early Years"], "Play-based worksheets for nursery and kindergarten: counting, shapes, phonics, rhyming words, animals and more."),
          ("Grade 1–2", ["Grade 1–2", "Grade 1", "Nursery / KG"], "Worksheets for Grades 1 and 2 in English, Urdu, Maths, Science, Social Studies and Health."),
          ("Grade 3–5", ["Grade 3–5"], "Worksheets for Grades 3, 4 and 5 in Maths, Urdu, English and Science, with answer keys."),
          ("Grade 6–8", ["Grade 6–8"], "Worksheets for Grades 6, 7 and 8."),
          ("Grade 9–12", ["Grade 9–12"], "Resources for Grades 9 to 12, including IGCSE and O Level exam preparation.")]


def res_card(r, prev):
    img = prev.get(r.get("file", ""))
    cover = f'<img src="../{E(img)}" alt="First page of {E(r["title"])}" loading="lazy">' if img else "<span>LEARN &amp; GROW</span>"
    f = r.get("file", "")
    href = f if f.startswith("http") else "../" + f
    btn = f'<a class="btn" href="{E(href)}" target="_blank" rel="noopener">Open →</a>' if f else ""
    return (f'<article class="card"><div class="cover">{cover}</div><div class="body"><div class="tags"><span class="tag t">{E(r["subject"])}</span>'
            f'<span class="tag">{E(r["grade"])}</span></div><h3>{E(r["title"])}</h3><p>{E(r["desc"])}</p><div class="btns">{btn}</div></div></article>')


def paper_card(p):
    cover = f'<img src="../{E(p["preview"])}" alt="First page of {E(p["title"])}" loading="lazy">' if p.get("preview") else "<span>EXAM PREP</span>"
    topics = "".join(f"<li>{E(t)}</li>" for t in p.get("topics", []))
    quiz = f'<a class="btn alt" href="../{E(p["quiz"])}">Take online quiz →</a>' if p.get("quiz") else ""
    return (f'<article class="card"><div class="cover">{cover}</div><div class="body"><div class="tags"><span class="tag t">{E(p["subject"])}</span>'
            f'<span class="tag">{E(p["course"])}</span></div><div class="chapter">{E(p["chapter"])}</div><h3>{E(p["title"])}</h3><ul>{topics}</ul>'
            f'<p>{E(p.get("details", ""))}</p><div class="btns"><a class="btn" href="../{E(p["file"])}" target="_blank" rel="noopener">Open paper →</a>{quiz}</div></div></article>')


MATRIC_LINKS = {"FBISE (Federal Board)": "https://www.fbise.edu.pk/curriculum_model_paper.php",
                "Sindh Boards (BSEK)": "https://www.bsek.edu.pk/uploads/p1.pdf",
                "Punjab Boards (BISE)": "https://www.biserawalpindi.edu.pk/Content/Uploads/Documents/28da7550-89b4-4617-9f5a-6cbcad3ea670_Smart%20Syllabus%20(ALP)%20and%20Model%20Papers%20for%20Grade-9.pdf"}
OFFICIAL = {"0610": "cambridge-igcse-biology-0610", "0620": "cambridge-igcse-chemistry-0620", "0625": "cambridge-igcse-physics-0625",
            "5090": "cambridge-o-level-biology-5090", "5070": "cambridge-o-level-chemistry-5070", "5054": "cambridge-o-level-physics-5054",
            "4024": "cambridge-o-level-mathematics-d-4024"}


def write(path, title, desc, crumb, h1, intro, body):
    out = HEAD.format(title=E(title), desc=E(desc), site=SITE, path=path, crumb=E(crumb), h1=E(h1), intro=E(intro)) + body + FOOT
    open(os.path.join(ROOT, path), "w", encoding="utf-8").write(out)
    return path


def main():
    resources, papers, prev = load()
    os.makedirs(os.path.join(ROOT, "pages"), exist_ok=True)
    made = []  # (path, label, group)

    # grade pages, grouped by subject (gives headings like "Grade 3–5 Urdu Worksheets")
    for g, members, intro in GRADES:
        items = [r for r in resources if r["grade"] in members]
        if not items and g != "Grade 9–12":
            continue
        subs = sorted({r["subject"] for r in items})
        body = '<section><div class="wrap">'
        for sub in subs:
            body += f'<h2>{E(g)} {E(sub)} Worksheets</h2><div class="grid">' + "".join(res_card(r, prev) for r in items if r["subject"] == sub) + "</div>"
        if g == "Grade 9–12":
            body += '<h2>Exam Preparation</h2><div class="links">' + "".join(
                f'<a href="{slug(b.replace('Cambridge ', ''))}-{slug(s)}-practice-papers.html">{E(b)} {E(s)} practice papers</a>'
                for b, s in sorted({(p["board"], p["subject"]) for p in papers})) + "</div>"
        body += "</div></section>"
        n = len(items)
        made.append((write(f"pages/{slug(g)}-worksheets.html", f"Free {g} Worksheets ({n} printable PDFs) | Learn & Grow Academy",
                           f"Free printable {g} worksheets: {intro}", g, f"Free {g} Worksheets", intro, body), f"{g} worksheets", "Grade levels"))

    # subject worksheet pages
    for sub in sorted({r["subject"] for r in resources}):
        items = [r for r in resources if r["subject"] == sub]
        grades = [g for g, m, _ in GRADES if any(r["grade"] in m for r in items)]
        intro = f"Free printable {sub} worksheets for {', '.join(grades) if grades else 'all grades'}."
        body = '<section><div class="wrap">'
        for g, m, _ in GRADES:
            gi = [r for r in items if r["grade"] in m]
            if gi:
                body += f'<h2>{E(g)} {E(sub)} Worksheets</h2><div class="grid">' + "".join(res_card(r, prev) for r in gi) + "</div>"
        body += "</div></section>"
        made.append((write(f"pages/{slug(sub)}-worksheets.html", f"Free {sub} Worksheets | Learn & Grow Academy", intro,
                           sub, f"Free {sub} Worksheets", intro, body), f"{sub} worksheets", "Subjects"))

    # exam board + subject pages
    for b, s in sorted({(p["board"], p["subject"]) for p in papers}):
        items = [p for p in papers if p["board"] == b and p["subject"] == s]
        m = re.search(r"(\d{4})$", items[0]["course"])
        code = m.group(1) if m else "Class 9"
        short = "IGCSE" if "IGCSE" in b else ("O Level" if "O Level" in b else b.split(" (")[0])
        chapters = ", ".join(f'{p["chapter"]}: {p["title"]}' for p in items)
        intro = (f"Free {b} {s} ({code}) chapter-wise practice papers with full mark schemes and self-marking online quizzes. "
                 f"Chapters: {chapters}.")
        body = f'<section><div class="wrap"><h2>{E(short)} {E(s)} {code} Practice Papers by Chapter</h2><div class="grid">' + "".join(paper_card(p) for p in items) + "</div>"
        if not m:
            body += (f'<h2>{E(short)} {E(s)} Model Papers</h2><div class="panel"><p>See the official model papers and exam pattern for this board.</p><div class="btns">'
                     f'<a class="btn gold" href="../index.html#exam-prep">Open Exam Prep</a>'
                     f'<a class="btn alt" href="{MATRIC_LINKS.get(b, "../index.html#exam-prep")}" target="_blank" rel="noopener">Official model papers</a></div></div></div></section>')
        else:
          body += (f'<h2>{E(short)} {E(s)} Past Papers</h2><div class="panel"><p>Use the year-wise past paper finder (2016–2025) to get the exact paper code for any series, paper and variant, '
                 f'with links to Cambridge and revision sites.</p><div class="btns"><a class="btn gold" href="../index.html#exam-prep">Open the past paper finder</a>'
                 f'<a class="btn alt" href="https://www.cambridgeinternational.org/programmes-and-qualifications/{OFFICIAL.get(code, "")}/past-papers/" target="_blank" rel="noopener">Official Cambridge past papers</a></div></div></div></section>')
        made.append((write(f"pages/{slug(b.replace('Cambridge ', ''))}-{slug(s)}-practice-papers.html",
                           (f"{short} {s} {code} Practice Papers with Mark Schemes | Learn & Grow Academy" if m else f"{short} Class 9 {s} Chapter Tests with Answer Keys | Learn & Grow Academy"), intro,
                           f"{b} {s}", (f"{b} {s} ({code}) Practice Papers" if m else f"{b} Class 9 {s} Practice Papers"), intro, body), f"{short} {s} practice papers", "Exam preparation"))

    # directory page
    groups = {}
    for path, label, grp in made:
        groups.setdefault(grp, []).append((path, label))
    quizzes = sorted(glob.glob(os.path.join(ROOT, "quiz", "*.html")))
    body = '<section><div class="wrap">'
    for grp in ["Grade levels", "Subjects", "Exam preparation"]:
        body += f"<h2>{grp}</h2><div class='links'>" + "".join(f'<a href="{os.path.basename(p)}">{E(l)}</a>' for p, l in groups.get(grp, [])) + "</div>"
    if quizzes:
        body += "<h2>Online quizzes</h2><div class='links'>" + "".join(
            f'<a href="../quiz/{os.path.basename(q)}">{E(os.path.basename(q)[:-5].replace("-", " ").replace("olevel", "O Level").replace("igcse", "IGCSE").title().replace("Igcse", "IGCSE"))}</a>'
            for q in quizzes) + "</div>"
    body += "</div></section>"
    write("pages/index.html", "All Pages – Worksheets, Practice Papers and Quizzes | Learn & Grow Academy",
          "Every Learn & Grow Academy page: worksheets by grade and subject, IGCSE and O Level practice papers, and online quizzes.",
          "All pages", "All Pages", "Browse worksheets by grade or subject, exam practice papers by board, and online quizzes.", body)

    # homepage link block (between PAGES markers in index.html) so search engines can find every page
    idx_path = os.path.join(ROOT, "index.html")
    src = open(idx_path, encoding="utf-8").read()
    block = ('<!-- PAGES:START --><section id="explore"><div class="wrap"><div class="section-head"><h2>Explore by Page</h2>'
             '<a class="text-link" href="pages/index.html">All pages →</a></div>' + "".join(
        f'<div class="explore-group"><h3>{grp}</h3><div class="explore-links">' + "".join(
            f'<a href="{p}">{E(l)}</a>' for p, l in groups.get(grp, [])) + "</div></div>" for grp in ["Grade levels", "Subjects", "Exam preparation"]) +
        '</div></section><!-- PAGES:END -->')
    if "<!-- PAGES:START -->" in src:
        src = re.sub(r"<!-- PAGES:START -->.*?<!-- PAGES:END -->", lambda m: block, src, flags=re.S)
    else:
        src = src.replace('<section id="about">', block + '\n<section id="about">', 1)
    open(idx_path, "w", encoding="utf-8").write(src)

    # sitemap
    today = datetime.date.today().isoformat()
    urls = [("", "1.0")] + [("pages/index.html", "0.8")] + [(p, "0.8") for p, _, _ in made] + \
           [("quiz/" + os.path.basename(q), "0.6") for q in quizzes]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for u, pr in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(xml)
    print(f"built {len(made)} pages + directory; sitemap has {len(urls)} URLs")
    return made


if __name__ == "__main__":
    main()

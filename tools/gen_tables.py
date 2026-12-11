"""Generate the result-table bodies of the PokeVIO project page straight from the paper's LaTeX source,
so no number on the page is transcribed by hand.

Usage: python3 -I gen_tables.py <draft.tex> <index.html>

For every table below, the rows between
    <!-- gen:NAME -->  ...  <!-- /gen:NAME -->
in index.html are replaced by freshly generated <tr> rows.
"""
import html
import re
import sys

tex_path, html_path = sys.argv[1], sys.argv[2]
tex = open(tex_path, encoding="utf-8").read()

# ---- strip LaTeX comments (keep escaped \%) -------------------------------------------------
tex = "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in tex.splitlines())


def tabular_body(label):
    """Return the raw body of the tabular that lives in the table environment holding \\label{label}."""
    i = tex.index("\\label{%s}" % label)
    start = max(tex.rfind("\\begin{table}", 0, i), tex.rfind("\\begin{table*}", 0, i))
    end = tex.index("\\end{table", i)
    env = tex[start:end]
    m = re.search(r"\\begin\{tabular\*?\}", env)
    j = m.end()
    n_groups = 2 if m.group(0).endswith("*}") else 1   # tabular* has a width argument first
    for _ in range(n_groups):                           # skip the brace-balanced column spec(s)
        assert env[j] == "{", env[j:j + 30]
        depth = 0
        while True:
            depth += env[j] == "{"
            depth -= env[j] == "}"
            j += 1
            if depth == 0:
                break
    return env[j:env.index("\\end{tabular", j)]


RULES = re.compile(r"\\(toprule|midrule|bottomrule)|\\cmidrule(\([a-z]+\))?\{[^}]*\}")


def rows(label):
    """Yield (after_midrule, [cells]) for each row of the table."""
    out, pending_mid = [], False
    for raw in tabular_body(label).split("\\\\"):
        pending_mid = pending_mid or "\\midrule" in raw
        row = RULES.sub("", raw).strip()
        if not row:
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)&", row)]
        out.append((pending_mid, cells))
        pending_mid = False
    return out


def clean(cell):
    """LaTeX cell -> (html_text, is_bold)."""
    bold = "\\textbf" in cell
    c = re.sub(r"~?\\cite\{[^}]*\}", "", cell)
    c = re.sub(r"\\rlap\{(.*)\}", r"\1", c)
    c = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}\{(.*)\}$", r"\1", c)
    c = re.sub(r"\\text(bf|it)\{(.*)\}", r"\2", c)
    c = re.sub(r"\\mathcal\{L\}_\{\\mathrm\{(\w+)\}\}", "\u2112<sub>\\1</sub>", c)
    c = c.replace("\\&", "&amp;").replace("\\%", "%").replace("$\\downarrow$", "\u2193").replace("$\\uparrow$", "\u2191")
    c = c.replace("$+$", "+").replace("$\\times$", "\u00d7").replace("\\ ", " ").replace("$", "").replace("~", " ")
    c = re.sub(r"\s+", " ", c).strip()
    assert "\\" not in c and "{" not in c, "unhandled LaTeX in cell: %r -> %r" % (cell, c)
    return c, bold


METHOD_NAMES = {
    "Ours (real-valued)": "Ours (real-valued)",
    "Ours (naive 1-bit)": "Ours (naive 1-bit)",
    "Ours (1-bit, noisy)": "PokeVIO (1-bit, noisy labels)",
    "Ours (1-bit)": "PokeVIO (1-bit)",
}


def value_cell(text):
    if text == "X":
        return '<td class="pv-fail" title="Tracking failure"><span aria-hidden="true">\u2717</span><span class="is-sr-only">failed</span></td>'
    if text == "---":
        return '<td class="pv-na" title="No average: a sequence failed"><span aria-hidden="true">\u2014</span><span class="is-sr-only">not available</span></td>'
    assert re.fullmatch(r"[0-9][0-9.,]*", text), "unexpected value %r" % text
    return "<td>%s</td>" % text


def benchmark(label, n_cols, has_sensor, groups=("Traditional methods", "Learning-based methods")):
    """Method [Sensor] v1..vn Avg tables: header rows (before the first \\midrule) are skipped."""
    all_rows = rows(label)
    first_body = next(k for k, (mid, _) in enumerate(all_rows) if mid)
    out, g = [], 0
    for k, (mid, cells) in enumerate(all_rows[first_body:]):
        assert len(cells) == n_cols, (label, len(cells), cells)
        if mid:
            out.append('<tr class="pv-group"><th colspan="%d" scope="colgroup">%s</th></tr>' % (n_cols, groups[g]))
            g += 1
        name, _ = clean(cells[0])
        cls = ""
        if name in METHOD_NAMES:
            cls = ' class="pv-ours pv-pokevio"' if name == "Ours (1-bit)" else ' class="pv-ours"'
            name = METHOD_NAMES[name]
        tds = ['<th scope="row">%s</th>' % name]
        rest = cells[1:]
        if has_sensor:
            tds.append('<td class="pv-sensor">%s</td>' % clean(rest[0])[0])
            rest = rest[1:]
        tds += [value_cell(clean(c)[0]) for c in rest]
        out.append("<tr%s>%s</tr>" % (cls, "".join(tds)))
    assert g == len(groups), (label, g)
    return out


def simple(label, n_cols, highlight_last=False, highlight_names=()):
    """Small tables: first column is a row header; rows that are a single \\multicolumn become group rows."""
    all_rows = rows(label)
    first_body = next(k for k, (mid, _) in enumerate(all_rows) if mid)
    body = all_rows[first_body:]
    out = []
    for k, (mid, cells) in enumerate(body):
        if len(cells) == 1 and "\\multicolumn" in cells[0]:
            out.append('<tr class="pv-group"><th colspan="%d" scope="colgroup">%s</th></tr>' % (n_cols, clean(cells[0])[0]))
            continue
        assert len(cells) == n_cols, (label, len(cells), cells)
        name, _ = clean(cells[0])
        hl = (highlight_last and k == len(body) - 1) or name in highlight_names
        tds = ['<th scope="row">%s</th>' % name]
        for c in cells[1:]:
            t, _ = clean(c)
            tds.append(value_cell(t) if t in ("X", "---") else "<td>%s</td>" % t)
        out.append("<tr%s>%s</tr>" % (' class="pv-pokevio"' if hl else "", "".join(tds)))
    return out


TABLES = {
    "euroc": lambda: benchmark("tab:euroc-test", 8, True),
    "tumvi": lambda: benchmark("tab:tumvi-test", 11, True),
    "oxford": lambda: benchmark("tab:oxford-test", 9, True),
    "uzhfpv": lambda: benchmark("tab:uzhfpv-test", 13, True),
    "tartanair": lambda: benchmark("tab:tartanair-test", 18, False),
    "jetson": lambda: simple("tab:eff-runtime", 4, highlight_last=True),
    "complexity": lambda: simple("tab:eff-complexity", 4),
    "abl-pokehrb": lambda: simple("tab:ablation-pokehrb", 3, highlight_last=True),
    "abl-vio": lambda: simple("tab:euroc-ablation", 7,
                              highlight_names=("w/ conf. calibration", "Visual + IMU",
                                               "+ \u2112<sub>match</sub> &amp; \u2112<sub>BA</sub>")),
    "abl-distill": lambda: simple("tab:ablation-distill", 2, highlight_last=True),
}

page = open(html_path, encoding="utf-8").read()
for name, make in TABLES.items():
    pat = re.compile(r"(?P<indent>[ \t]*)<!-- gen:%s -->.*?<!-- /gen:%s -->" % (re.escape(name), re.escape(name)), re.S)
    m = pat.search(page)
    if not m:
        print("skip  %-12s (no marker in page)" % name)
        continue
    ind = m.group("indent")
    trs = make()
    block = "\n".join([ind + "<!-- gen:%s -->" % name] + [ind + t for t in trs] + [ind + "<!-- /gen:%s -->" % name])
    page = page[:m.start()] + block + page[m.end():]
    print("ok    %-12s %d rows" % (name, len(trs)))
open(html_path, "w", encoding="utf-8").write(page)

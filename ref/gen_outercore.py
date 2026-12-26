#!/usr/bin/env python3
"""Genera el outer core a partir del holy graph de la intra.

Entradas (todas en ref/):
  project_data_21_46.json   el JSON del holy graph (cursus 21, campus 46)
  holygraph_layers.json     las 9 ramas, cada una con sus project_id
  outercore_resumenes.json  {slug: resumen en español}; opcional

Salidas:
  ref/outercore.md          el reparto por ramas, para consultar desde el repo
  web/outercore.html        la página del outer core
  web/outercore.js          los datos que pinta la galaxia

Uso: python3 ref/gen_outercore.py   (desde la raíz de ~/zenidx)
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "ref")
WEB = os.path.join(ROOT, "web")

# Los títulos van en el mismo orden que el desplegable de la intra y que
# packs/outercore/.milestones.
BRANCHES = [
    ("Algo & AI & Data", "Algo, IA y datos", "algo"),
    ("Security", "Seguridad", "seguridad"),
    ("Devops & Network", "DevOps y redes", "devops"),
    ("Web & Mobile", "Web y móvil", "web"),
    ("System & Kernel", "Sistema y kernel", "sistema"),
    ("Graphics & Gaming", "Gráficos y videojuegos", "graficos"),
    ("Cryptography & Maths", "Criptografía y matemáticas", "cripto"),
    ("Development", "Desarrollo", "desarrollo"),
    ("Professional Experience", "Experiencia profesional", "pro"),
]

KIND = {"project": "proyecto", "piscine": "piscina", "rush": "rush",
        "exam": "examen", "big_project": "proyecto"}


def load(name, default=None):
    path = os.path.join(REF, name)
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def duration_es(d):
    if not d:
        return "—"
    m = re.match(r"about (\d+) (hours|days)", d)
    if not m:
        return d
    n, unit = int(m.group(1)), m.group(2)
    return f"~{n} h" if unit == "hours" else f"~{n} días"


def anchor(slug):
    return "p-" + re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")


def main():
    data = load("project_data_21_46.json")
    layers = load("holygraph_layers.json")
    resumen = load("outercore_resumenes.json", {})
    by_pid = {p["project_id"]: p for p in data}
    by_slug = {p["slug"]: p for p in data}

    # Rama principal: la primera en la que sale; el resto se apuntan como
    # "también en".
    primary, also, missing = {}, {}, []
    for bi, (key, _, _) in enumerate(BRANCHES):
        for pid in layers[key]:
            if pid not in by_pid:
                missing.append((key, pid))
                continue
            if pid in primary:
                also.setdefault(pid, []).append(bi)
            else:
                primary[pid] = bi

    # Requisitos: el campo "by" de la intra (parent_id) y, por si acaso, los
    # "You should have validated ..." de las reglas.
    def parents(p):
        out = []
        for b in p.get("by") or []:
            pid = b.get("parent_id") or 0
            if pid and pid in primary and pid != p["project_id"]:
                out.append(pid)
        for m in re.finditer(r"should have validated ([^.]+)", p["rules"]):
            for tok in re.split(r",\s*|\s+and\s+|\s+", m.group(1)):
                q = by_slug.get(tok.strip())
                if q and q["project_id"] in primary and q["project_id"] not in out \
                        and q["project_id"] != p["project_id"]:
                    out.append(q["project_id"])
        return out

    par = {pid: parents(by_pid[pid]) for pid in primary}

    projects = []
    for pid, bi in primary.items():
        p = by_pid[pid]
        projects.append({
            "id": pid,
            "slug": p["slug"],
            "a": anchor(p["slug"]),
            "name": p["name"].strip(),
            "kind": p["kind"],
            "dur": duration_es(p["duration"]),
            "b": bi,
            "also": also.get(pid, []),
            "par": par[pid],
            "r": resumen.get(p["slug"], ""),
        })
    projects.sort(key=lambda x: (x["b"], x["name"].lower()))
    name_of = {x["id"]: x["name"] for x in projects}
    a_of = {x["id"]: x["a"] for x in projects}

    # --- web/outercore.js ---------------------------------------------------
    js = {
        "branches": [{"key": k, "t": t, "id": i} for k, t, i in BRANCHES],
        "projects": [{"id": x["id"], "t": x["name"], "a": x["a"], "b": x["b"],
                      "par": x["par"], "also": x["also"], "d": x["r"],
                      "dur": x["dur"], "k": KIND.get(x["kind"], x["kind"])}
                     for x in projects],
    }
    with open(os.path.join(WEB, "outercore.js"), "w", encoding="utf-8") as f:
        f.write("// Generado por ref/gen_outercore.py; no editar a mano.\n")
        f.write("var OC = " + json.dumps(js, ensure_ascii=False) + ";\n")

    # --- ref/outercore.md ---------------------------------------------------
    md = ["# Outer core — ramas y proyectos", "",
          "Generado por `ref/gen_outercore.py` desde `project_data_21_46.json` (holy graph",
          "de la intra, cursus 21, campus 46) y `holygraph_layers.json` (los *layers* del",
          "desplegable). Cada proyecto va en su rama principal, la primera en la que sale;",
          "`packs/outercore/MN/` sigue el mismo número de rama.", ""]
    for bi, (key, title, _) in enumerate(BRANCHES):
        rows = [x for x in projects if x["b"] == bi]
        md += [f"## M{bi} · {title} ({key})", "",
               "| Proyecto | slug | tipo | duración | requisitos | también en |",
               "|---|---|---|---|---|---|"]
        for x in rows:
            req = ", ".join(name_of[q] for q in x["par"]) or "—"
            al = ", ".join(BRANCHES[i][1] for i in x["also"]) or "—"
            md.append(f"| {x['name']} | `{x['slug']}` | {KIND.get(x['kind'], x['kind'])} "
                      f"| {x['dur']} | {req} | {al} |")
        md.append("")
    if missing:
        md += ["## Ids de las ramas que no están en el JSON", "",
               "La intra los pone en el desplegable pero no los devuelve para este campus:", ""]
        md += [f"- {k}: {pid}" for k, pid in missing]
        md.append("")
    with open(os.path.join(REF, "outercore.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    # --- web/outercore.html -------------------------------------------------
    e = html.escape
    toc = "\n".join(f'  <li><a href="#{i}">{t}</a></li>' for _, t, i in BRANCHES)
    cards = []
    for bi, (key, title, bid) in enumerate(BRANCHES):
        rows = [x for x in projects if x["b"] == bi]
        items = []
        for x in rows:
            req = ", ".join(f'<a href="#{a_of[q]}">{e(name_of[q])}</a>' for q in x["par"])
            al = ", ".join(f'<a href="#{BRANCHES[i][2]}">{BRANCHES[i][1]}</a>' for i in x["also"])
            meta = [f"<b>{KIND.get(x['kind'], x['kind'])}</b>", f"<b>{x['dur']}</b>"]
            if req:
                meta.append("después de " + req)
            if al:
                meta.append("también en " + al)
            items.append(
                f'<li id="{x["a"]}"><span class="oc-n">{e(x["name"])}</span> '
                f'<span class="oc-m">{" · ".join(meta)}</span>'
                + (f'<br><span class="oc-d">{e(x["r"])}</span>' if x["r"] else "")
                + "</li>")
        cards.append(
            f'<div class="card" id="{bid}">\n'
            f'<h2><span class="ex">M{bi}</span>{title}</h2>\n'
            f'<p class="oc-k">{e(key)} en la intra · {len(rows)} proyectos'
            + (f' · en <code>packs/outercore/M{bi}/</code>') + '</p>\n'
            f'<ul class="oc">\n' + "\n".join(items) + "\n</ul>\n</div>")
    total = len(projects)
    page = OUTER_HTML.replace("{{TOC}}", toc).replace("{{CARDS}}", "\n\n".join(cards)) \
                     .replace("{{TOTAL}}", str(total))
    with open(os.path.join(WEB, "outercore.html"), "w", encoding="utf-8") as f:
        f.write(page)

    print(f"{total} proyectos en {len(BRANCHES)} ramas; "
          f"{sum(1 for x in projects if x['r'])} con resumen; "
          f"{len(missing)} ids sin datos")


OUTER_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Outer core — 42.zenidx.com</title>
<link rel="stylesheet" href="style.css?v=20261226">
<style>
  ul.oc { list-style: none; margin: .4rem 0 0; }
  ul.oc li { padding: .55rem 0; border-top: 1px dashed var(--border); margin: 0; }
  ul.oc li:first-child { border-top: none; }
  ul.oc li:target { background: rgba(0, 186, 188, .08); }
  .oc-n { font-family: "Cascadia Code", Consolas, monospace; color: var(--accent); font-weight: 600; }
  .oc-m { color: var(--muted); font-size: .82rem; }
  .oc-m b { color: var(--fg); font-weight: 600; }
  .oc-d { font-size: .92rem; }
  .oc-k { color: var(--muted); font-size: .88rem; margin-bottom: .3rem; }
</style>
</head>
<body>
<header class="site">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="42.zenidx.com — inicio"><svg class="g42" viewBox="-3 -3 143.6 102.6" aria-hidden="true"><defs><path id="g42p" d="M0 71.2 L50.7 71.2 L50.7 96.6 L76 96.6 L76 50.7 L25.4 50.7 L76 0 L50.7 0 L0 50.7 Z M86.9 25.4 L112.2 0 L86.9 0 Z M112.2 25.4 L86.9 50.7 L86.9 76 L112.2 76 L112.2 50.7 L137.6 25.4 L137.6 0 L112.2 0 Z M137.6 50.7 L112.2 76 L137.6 76 Z"/><clipPath id="g42c"><use href="#g42p"/></clipPath><pattern id="g42s" width="23" height="19" patternUnits="userSpaceOnUse"><circle cx="3" cy="4" r=".9" fill="#fff"/><circle cx="15" cy="12" r=".6" fill="#fff" opacity=".8"/><circle cx="10" cy="1.5" r=".45" fill="#fff" opacity=".6"/><circle cx="20" cy="6.5" r=".5" fill="#fff" opacity=".9"/><circle cx="6.5" cy="15.5" r=".4" fill="#fff" opacity=".55"/><circle cx="18" cy="17" r=".7" fill="#fff"/><circle cx="12" cy="8" r=".3" fill="#fff" opacity=".5"/></pattern><filter id="g42h" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.5"/></filter></defs><g clip-path="url(#g42c)"><rect x="-3" y="-3" width="143.6" height="102.6" fill="#000"/><rect x="-3" y="-3" width="143.6" height="102.6" fill="url(#g42s)"/></g><use href="#g42p" class="g42-halo" fill="none" stroke="#fff" stroke-width="3" filter="url(#g42h)"/><use href="#g42p" fill="none" stroke="#fff" stroke-width="1.25" stroke-linejoin="miter"/></svg></a>
    <nav>
      <a href="index.html">Inicio</a>
      <a href="index.html#piscine">Piscine</a>
      <a href="index.html#cursus">Cursus</a>
      <a href="outercore.html" class="active">Outer core</a>
      <a href="galaxia.html">Galaxia</a>
      <a href="zen.html">Sistema zen</a>
      <a class="lang" href="en/outercore.html" lang="en" hreflang="en" title="Read this page in English">EN</a>
    </nav>
  </div>
</header>
<div class="wrap">

<h1>Outer core <span class="tag pend">pendiente</span></h1>
<p class="sub">Lo que viene después del common core: {{TOTAL}} proyectos repartidos en nueve
ramas de especialización, tal como los ordena el holy graph de la intra. Aún no hay ninguno
empezado; cada proyecto tendrá su página cuando se haga.</p>

<ul class="toc">
  <li><a href="#que-es">Qué es el outer core</a></li>
{{TOC}}
</ul>

<div class="trasfondo" id="que-es"><b>Qué es el outer core</b> — El common core (los ranks 00
a 06) es igual para todos y se recorre en orden: cada rank exige haber cerrado el anterior.
El outer core funciona al revés: al validar el common core se abren todas las ramas a la vez,
y cada cual elige su camino según lo que quiera ser. No hay examen que cierre una rama. Lo
que sí hay son cadenas dentro de cada una: <em>snow-crash</em> antes que <em>rainfall</em>,
<em>matcha</em> antes que <em>hypertube</em>, los <em>kfs</em> uno detrás de otro. Además
cuentan las experiencias profesionales (prácticas, media jornada, startup), que la intra
agrupa como una rama más.
<br><br>Un mismo proyecto puede estar en varias ramas: zappy, por ejemplo, sale en cuatro.
Aquí va en la primera y se apunta en qué otras sale. En la <a href="galaxia.html">galaxia</a>
cada rama es un sector del anillo exterior, con los requisitos dibujados como ramas de un
árbol, y en el <a href="zen.html#outer">sistema zen</a> es la etapa
<code>packs/outercore/</code>, con un milestone por rama.</div>

{{CARDS}}

<footer>42.zenidx.com — outer core · datos del holy graph de la intra ·
<a href="galaxia.html">ver en la galaxia →</a></footer>
</div>
<script src="toc.js?v=20261226" defer></script>
</body>
</html>
"""

if __name__ == "__main__":
    main()

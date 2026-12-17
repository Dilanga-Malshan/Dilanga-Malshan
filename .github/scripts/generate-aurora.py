"""Render an original, animated GitHub dashboard from public repository metadata and the existing snake."""
import argparse
import collections
import html
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
USER = "Dilanga-Malshan"
OUT = ROOT / "assets/aurora-dashboard.svg"
INK = "#f1f4ff"
MUTED = "#b7c2d9"
TEAL = "#79eee0"
LILAC = "#bba4ff"
W, H = 900, 1560

def esc(s):
    return html.escape(str(s), quote=True)

def query_repositories():
    headers = {"User-Agent": "aurora-profile-dashboard", "Accept": "application/vnd.github+json"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    result = []
    page = 1
    while True:
        req = Request(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}", headers=headers)
        with urlopen(req, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Unexpected repository response")
        result.extend(repo for repo in batch if not repo.get("private"))
        if len(batch) < 100:
            return result
        page += 1

def render(repos, snake):
    repos = [r for r in repos if not r.get("private")]
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)
    languages = collections.Counter(r["language"] for r in repos if r.get("language") and not r.get("fork"))
    colors = {"Python":"#73c8f7", "HTML":"#ff9b82", "CSS":"#bba4ff", "TypeScript":"#5cafff", "JavaScript":"#f7d475", "Java":"#e4a578"}
    contributions = re.search(r'class="metric">([0-9,]+)</text>\s*<text[^>]*>Contributions</text>', snake)
    total = contributions.group(1) if contributions else "—"
    # Use the existing, verified animated calendar and daily/monthly summary as a nested SVG.
    snake = re.sub(r'<svg\b', '<svg x="32" y="916"', snake, count=1)
    snake = re.sub(r'width="\d+" height="\d+"', 'width="836" height="306"', snake, count=1)
    snake = snake.replace('--cs:purple', '--cs:#bba4ff').replace('--c1:#01311f','--c1:#122d45').replace('--c2:#034525','--c2:#245a78').replace('--c3:#0f6d31','--c3:#40a9bd').replace('--c4:#00c647','--c4:#8bece1').replace('#3FB950',TEAL)
    # Resolve the snake palette to literal SVG colors for static renderers as well.
    variables = dict(re.findall(r"--([a-z0-9]+):([^;}]+)", snake))
    snake = re.sub(r"var\(--([a-z0-9]+)\)", lambda m: variables.get(m.group(1), "#152536"), snake)
    fills = dict(re.findall(r"\.c\.(c\d+)\{fill:([^;]+);", snake))
    def cell(match):
        tag = match.group(0)
        classes = re.search(r'class="c(?: (c\d+))?"', tag)
        if not classes:
            return tag
        fill = fills.get(classes.group(1), variables.get("ce", "#161b22"))
        return tag.replace('/>', f' width="12" height="12" fill="{fill}" stroke="#141b2a" stroke-width="0.7"/>')
    snake = re.sub(r'<rect class="c[^"]*"[^>]*/>', cell, snake)
    barfills = dict(re.findall(r"\.u\.(u\d+)\{fill:([^;]+);", snake))
    def progress(match):
        tag=match.group(0)
        code=re.search(r'class="u (u\d+)"',tag).group(1)
        return tag.replace('/>',f' fill="{barfills.get(code, "#26425b")}"/>')
    snake=re.sub(r'<rect class="u u\d+"[^>]*/>',progress,snake)
    snake=re.sub(r'<rect class="s s\d+"[^>]*/>',lambda m:m.group(0).replace('/>',' fill="#bba4ff"/>'),snake)
    # Explicit styles keep the calendar summary legible in static SVG previews.
    start = snake.find('<g class="activity">')
    if start >= 0:
        summary = snake[start:]
        summary = re.sub(r'<text([^>]*)class="metric"([^>]*)>', r'<text\1class="metric" font-family="Arial, sans-serif" text-anchor="middle" font-size="22" font-weight="600" fill="#f1f4ff"\2>', summary)
        summary = re.sub(r'<text((?![^>]*class="metric")[^>]*)>', r'<text\1 font-family="Arial, sans-serif" font-size="13" fill="#b7c2d9" text-anchor="middle">', summary)
        snake = snake[:start] + summary
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Dilanga Malshan — animated AI engineering portfolio</title>
<desc id="desc">AI and software engineering undergraduate, public repository metrics, about, technology stack, contribution animation, featured projects.</desc>
<defs>
 <linearGradient id="base" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0d1324"/><stop offset=".52" stop-color="#090c18"/><stop offset="1" stop-color="#161024"/></linearGradient>
 <radialGradient id="aqua"><stop stop-color="#147c95" stop-opacity=".55"/><stop offset="1" stop-color="#147c95" stop-opacity="0"/></radialGradient>
 <radialGradient id="purple"><stop stop-color="#5d36bd" stop-opacity=".6"/><stop offset="1" stop-color="#5d36bd" stop-opacity="0"/></radialGradient>
 <linearGradient id="edge"><stop stop-color="#bba4ff"/><stop offset="1" stop-color="#79eee0"/></linearGradient>
 <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#9bb2dd" stroke-opacity=".055"/></pattern>
 <clipPath id="outer"><rect x="1" y="1" width="898" height="1558" rx="28"/></clipPath>
 <style>
  .dash {{font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;}}
  .orb-glow {{animation: drift 14s ease-in-out infinite alternate; transform-origin:center;}}
  .orbit-ring {{animation: orbit 20s linear infinite; transform-origin:750px 143px;}}
  .soft-pulse {{animation: pulse 5s ease-in-out infinite;}}
  @keyframes drift {{from{{transform:translateX(-35px)}}to{{transform:translateX(65px)}}}}
  @keyframes orbit {{to{{transform:rotate(360deg)}}}}
  @keyframes pulse {{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
  @media (prefers-reduced-motion: reduce) {{.orb-glow,.orbit-ring,.soft-pulse{{animation:none}}}}
 </style>
</defs>
<g clip-path="url(#outer)">
<rect width="900" height="1560" fill="url(#base)"/>
<g class="orb-glow"><ellipse cx="175" cy="90" rx="360" ry="220" fill="url(#purple)"/><ellipse cx="720" cy="154" rx="335" ry="255" fill="url(#aqua)"/></g>
<ellipse cx="780" cy="774" rx="360" ry="340" fill="url(#purple)" opacity=".24"/>
<ellipse cx="200" cy="1390" rx="410" ry="230" fill="url(#aqua)" opacity=".29"/>
<rect width="900" height="1560" fill="url(#grid)"/>
<g class="dash">"""]
    def add(s): parts.append(s)
    def tx(x,y,value,size=15,color=INK,weight=400,anchor="start",spacing=0):
        add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}">{esc(value)}</text>')
    def card(x,y,w,h,stroke="#36415c", fill="#111728"):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="15" fill="{fill}" fill-opacity=".86" stroke="{stroke}" stroke-opacity=".85"/>')
    def section(y,label):
        add(f'<path d="M35 {y-6}H48" stroke="{TEAL}" stroke-width="3" stroke-linecap="round" class="soft-pulse"/>')
        tx(59,y,label,13,TEAL,700,spacing=2)
    def pill(x,y,w,label,c):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="31" rx="10" fill="#141e30" stroke="{c}" stroke-opacity=".35"/>')
        tx(x+w/2,y+20,label,13,c,600,"middle")
    add('<path d="M36 32H140" stroke="url(#edge)" stroke-width="4" stroke-linecap="round"/>')
    tx(36,66,"AI & SOFTWARE ENGINEERING",14,TEAL,700,spacing=2)
    tx(36,125,"Dilanga Malshan",48,INK,750)
    tx(38,161,"Aspiring Generative AI Engineer",22,LILAC,600)
    tx(38,190,"Undergraduate · Sri Lanka",16,MUTED)
    tx(38,222,"Building AI-powered solutions and reliable software.",15,INK)
    add('<g><circle cx="750" cy="143" r="88" fill="#0c1427" fill-opacity=".48" stroke="#6b8cba" stroke-opacity=".5"/><circle cx="750" cy="143" r="55" fill="#141d34" stroke="#79eee0" stroke-opacity=".6"/><g class="orbit-ring"><ellipse cx="750" cy="143" rx="99" ry="33" fill="none" stroke="#bba4ff"/><circle cx="849" cy="143" r="5" fill="#79eee0"/></g></g>')
    tx(750,153,"DM",29,TEAL,700,"middle")
    for x,y in [(570,57),(849,57),(653,230),(834,222)]:
        add(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{TEAL}" class="soft-pulse"/>')
    section(279,"GITHUB OVERVIEW")
    for i,(value,label,c) in enumerate([(len(repos),"PUBLIC REPOS",TEAL),(stars,"TOTAL STARS",LILAC),(forks,"TOTAL FORKS","#ffbd9c"),(total,"YEAR CONTRIBUTIONS",TEAL)]):
        x=35+i*211; card(x,300,197,96)
        tx(x+98.5,345,value,34,c,750,"middle")
        tx(x+98.5,372,label,11,MUTED,650,"middle",1)
    section(433,"WHAT I BUILD")
    for x,y,head,one,two,c in [
        (35,453,"AI & LLM applications","Agents, retrieval and","structured outputs",TEAL),
        (454,453,"Backend engineering","API design, validation","and data workflows",LILAC),
        (35,535,"Web & mobile","Angular, TypeScript","and Flutter interest",LILAC),
        (454,535,"Code quality","Testing and maintainable","Python software",TEAL)]:
        card(x,y,411,70)
        tx(x+15,y+23,head,15,c,700); tx(x+202,y+23,one,12,MUTED); tx(x+202,y+43,two,12,MUTED)
    section(645,"TECHNOLOGY STACK")
    groups=[("LANGUAGES",["Python","JavaScript","TypeScript","Dart"]),("AI & LLMS",["LangChain","LangGraph","OpenAI API","Ollama"]),("BACKEND / DATA",["FastAPI","PostgreSQL","Pydantic","SQLAlchemy"]),("WEB / MOBILE",["Angular","HTML","CSS","Flutter"]),("TOOLS / QA",["Git","GitHub","VS Code","pytest","Ruff"]),("IDE / DESIGN",["Android Studio","IntelliJ IDEA","PyCharm","WebStorm"])]
    for i,(group,items) in enumerate(groups):
        y=663+i*34
        tx(36,y+19,group,11,MUTED,700)
        x=185
        for label in items:
            w=max(65,len(label)*8.2+25)
            pill(x,y,w,label,TEAL if i%2==0 else LILAC); x+=w+8
    section(892,"CONTRIBUTION ACTIVITY")
    add(snake)
    section(1249,"PUBLIC REPO LANGUAGE MIX")
    sum_lang=sum(languages.values())
    x=35
    if sum_lang:
        for language,n in languages.most_common():
            w=830*n/sum_lang
            add(f'<rect x="{x:.2f}" y="1269" width="{w:.2f}" height="10" rx="5" fill="{colors.get(language,"#91a3c8")}"/>')
            x+=w
        x=35
        for language,n in languages.most_common(6):
            col=colors.get(language,"#91a3c8")
            add(f'<circle cx="{x+4}" cy="1303" r="4" fill="{col}"/>')
            label=f"{language} {n/sum_lang:.0%}"
            tx(x+14,1307,label,12,MUTED); x+=len(label)*7.5+40
    else:
        tx(36,1281,"Language data unavailable",14,MUTED)
    tx(36,1326,"Primary languages across non-fork public repositories with detected languages.",11,MUTED)
    section(1362,"FEATURED PROJECTS")
    for x,name,subtitle,one,two,c in [
        (35,"AI Academic Assistant","LangChain · RAG · FastAPI","Grounded academic answers","with human approval.",TEAL),
        (454,"README.AI Studio","Angular · AI · FastAPI","AI-assisted README editor","with live publishing preview.",LILAC)]:
        card(x,1381,411,125); tx(x+17,1411,name,21,INK,700); tx(x+17,1434,subtitle,12,c,600); tx(x+17,1461,one,14,MUTED); tx(x+17,1482,two,14,MUTED)
    add('<path d="M35 1525H865" stroke="#52617d" stroke-opacity=".5"/>')
    tx(450,1547,"LEARN · BUILD · IMPROVE",11,MUTED,650,"middle",2)
    add('</g></g><rect x="1" y="1" width="898" height="1558" rx="28" fill="none" stroke="#667499" stroke-opacity=".5"/></svg>')
    return "".join(parts)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--snapshot",type=Path)
    args=parser.parse_args()
    repos=json.loads(args.snapshot.read_text()) if args.snapshot else query_repositories()
    snake=(ROOT/"assets/contribution-snake-dark.svg").read_text(encoding="utf-8")
    svg=render(repos,snake)
    ElementTree.fromstring(svg)
    OUT.write_text(svg,encoding="utf-8")

if __name__=="__main__":
    main()

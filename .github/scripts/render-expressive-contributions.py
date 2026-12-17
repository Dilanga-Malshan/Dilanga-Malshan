"""Contain the live contribution snake in the same Material Expressive surface."""
import argparse
import re
from pathlib import Path
from xml.etree import ElementTree

PALETTES = {
    "light": dict(bg="#f4f3fa", inner="#e9e7ef", text="#1a1b21", muted="#45464f", badge="#dce1ff", ink="#344479", accent="#4c5c92", cells=["#e3e1e9","#dce1ff","#a7acc6","#818bb0","#4c5c92"]),
    "dark": dict(bg="#1a1b21", inner="#292a2f", text="#e3e1e9", muted="#c6c6d0", badge="#344479", ink="#dce1ff", accent="#b6c4ff", cells=["#34343a","#404659","#686e89","#8992ba","#b6c4ff"]),
}

def wrap(snake, stats, theme):
    p = PALETTES[theme]
    style = re.search(r"<style>(.*?)</style>", stats, re.S).group(1)
    # Retain the licensed generator's font CSS; the original snake handles reduced motion.
    style = style[:style.index(".up{")]
    root = re.search(r'<svg\b[^>]*viewBox="([^"]*)"[^>]*>', snake)
    box = list(map(float, root.group(1).split()))
    nested_height = round(784 * box[3] / box[2])
    height = 62 + nested_height + 16
    palette = {"cb":p["bg"],"cs":p["accent"],"ce":p["cells"][0],**{f"c{i}":v for i,v in enumerate(p["cells"])}}
    snake = re.sub(r"var\(--([a-z0-9]+)\)", lambda m:palette.get(m.group(1),p["accent"]), snake)
    snake = re.sub(r':root\{[^}]*\}', '', snake, count=1)
    snake = snake.replace(root.group(0),f'<svg x="28" y="62" width="784" height="{nested_height}" viewBox="{root.group(1)}">',1)
    # Literal presentation attributes keep cells visible even without animation support.
    fills = dict(re.findall(r"\.c\.(c\d+)\{fill:([^;]+);",snake))
    def cell(m):
        tag=m.group(0)
        code=re.search(r'class="c(?: (c\d+))?"',tag).group(1)
        fill=fills.get(code,p["cells"][0])
        return tag.replace("/>",f' width="12" height="12" fill="{fill}" stroke="{p["bg"]}" stroke-width="1"/>')
    snake=re.sub(r'<rect class="c(?: c\d+)?"[^>]*/>',cell,snake)
    bars=dict(re.findall(r"\.u\.(u\d+)\{fill:([^;]+);",snake))
    def bar(m):
        tag=m.group(0)
        code=re.search(r'class="u (u\d+)"',tag).group(1)
        return tag.replace("/>",f' fill="{bars.get(code,p["accent"])}"/>')
    snake=re.sub(r'<rect class="u u\d+"[^>]*/>',bar,snake)
    snake=re.sub(r'<rect class="s s\d+"[^>]*/>',lambda m:m.group(0).replace("/>",f' fill="{p["accent"]}"/>'),snake)
    snake=snake.replace("#1F883D",p["accent"]).replace("#3FB950",p["accent"])
    snake=snake.replace("#1F2328",p["text"]).replace("#F0F6FC",p["text"]).replace("#59636E",p["muted"]).replace("#9198A1",p["muted"])
    idx=snake.find('<g class="activity">')
    if idx>=0:
        summary=snake[idx:].replace('class="activity"',f'class="activity" fill="{p["muted"]}" font-family="G, R, sans-serif" font-size="13" text-anchor="middle"')
        summary=re.sub(r'<text([^>]*)class="metric"([^>]*)>',lambda m:f'<text{m.group(1)}class="metric" font-size="22" font-weight="600" fill="{p["text"]}"{m.group(2)}>',summary)
        snake=snake[:idx]+summary
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" aria-label="GitHub contributions"><title>GitHub contributions</title><style>{style}</style><rect width="840" height="{height}" rx="32" fill="{p["bg"]}"/><rect x="28" y="22" width="42" height="42" rx="15" fill="{p["badge"]}"/><g fill="none" stroke="{p["ink"]}" stroke-width="2.2" stroke-linecap="round"><rect x="39" y="34" width="20" height="19" rx="3"/><path d="M43 30v8m12-8v8m-16 4h20m-14 5h3m4 0h3"/></g><text x="82" y="50" font-size="24" font-weight="700" fill="{p["text"]}">GitHub contributions</text>{snake}</svg>'''

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("source",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    for theme, name in [("light","contribution-snake.svg"),("dark","contribution-snake-dark.svg")]:
        snake=(args.source/name).read_text()
        stats=(args.out/f"stats-{theme}.svg").read_text()
        svg=wrap(snake,stats,theme)
        ElementTree.fromstring(svg)
        (args.out/f"contributions-{theme}.svg").write_text(svg)
if __name__=="__main__":
    main()

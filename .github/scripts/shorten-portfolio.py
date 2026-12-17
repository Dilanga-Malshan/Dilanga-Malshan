"""Shorten only the portfolio social chip while keeping its actual URL."""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

DOMAIN = "dilanga-malshan-portfolio.dilangamalshan15.chatgpt.site"
LABEL = "Portfolio"
WIDTH = 140

def shorten(svg):
    if DOMAIN not in svg:
        if 'aria-label="Portfolio"' in svg:
            return svg
        raise ValueError("Portfolio social chip was not found")
    svg = re.sub(r'(<svg\b[^>]*?\bwidth=")[\d.]+(")', lambda m: f'{m[1]}{WIDTH}{m[2]}', svg, count=1)
    svg = re.sub(r'viewBox="0 0 [\d.]+ 48"', f'viewBox="0 0 {WIDTH} 48"', svg, count=1)
    svg = re.sub(r'(<rect x="1" y="1" width=")[\d.]+(")', lambda m: f'{m[1]}{WIDTH-2}{m[2]}', svg, count=1)
    svg = svg.replace(DOMAIN, LABEL)
    ElementTree.fromstring(svg)
    return svg

def main():
    out = Path(sys.argv[1])
    for mode in ("light","dark"):
        file = out / f"social-2-{mode}.svg"
        short = shorten(file.read_text())
        file.write_text(short, encoding="utf-8")
        (out / f"portfolio-chip-{mode}.svg").write_text(short, encoding="utf-8")
    readme = Path(sys.argv[2])
    text = readme.read_text()
    text = re.sub(r'(src="assets/expressive-official/social-2-light\.svg"[^>]*?alt=")[^"]+(")', r'\g<1>Portfolio\2', text, count=1)
    text = text.replace("assets/expressive-official/social-2-", "assets/expressive-official/portfolio-chip-")
    marker = r'(<img src="assets/expressive-official/social-3-light\.svg"[^>]*></picture></a>)'
    chip = '&nbsp;<picture><source media="(prefers-color-scheme: dark)" srcset="assets/expressive-official/discord-chip-dark.svg"><img src="assets/expressive-official/discord-chip-light.svg" width="auto" alt="Discord: agentdila"></picture>'
    if "discord-chip-light.svg" not in text:
        text, count = re.subn(marker, lambda match: match.group(1) + chip, text, count=1)
        if count != 1:
            raise ValueError("Social row was not found")
    readme.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    main()


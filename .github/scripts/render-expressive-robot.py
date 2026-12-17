"""Replace the official generator's personal avatar with an original animated robot."""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

CSS = """
.robot-orbit{transform-box:view-box;transform-origin:150px 150px;animation:robot-orbit 14s linear infinite;}
@keyframes robot-orbit{to{transform:rotate(360deg)}}
.robot-float{animation:robot-float 3s ease-in-out infinite;}
.robot-eye{transform-box:fill-box;transform-origin:center;animation:robot-blink 3.2s infinite;}
.robot-signal{transform-box:fill-box;transform-origin:center;animation:robot-signal 2.4s ease-in-out infinite;}
@keyframes robot-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@keyframes robot-blink{0%,91%,100%{transform:scaleY(1)}95%{transform:scaleY(.08)}}
@keyframes robot-signal{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.65;transform:scale(.84)}}
@media(prefers-reduced-motion:reduce){.robot-float,.robot-eye,.robot-signal,.robot-orbit{animation:none!important}}
"""

def robot(theme):
    body, face, eye, ears, signal = (
        ("#b6c4ff","#283761","#a5f2dd","#8a9bdc","#e3bada")
        if theme=="dark" else ("#4c5c92","#23345f","#b5ffea","#6879b6","#bc91d0")
    )
    return f'''<g role="img" aria-label="Animated AI assistant robot" transform="translate(25 62) scale(1.25)">
<g class="robot-float">
<path d="M100 41V23" stroke="{body}" stroke-width="4" stroke-linecap="round"/>
<circle class="robot-signal" cx="100" cy="20" r="7" fill="{signal}"/>
<rect x="33" y="66" width="11" height="27" rx="5.5" fill="{ears}"/>
<rect x="156" y="66" width="11" height="27" rx="5.5" fill="{ears}"/>
<rect x="43" y="41" width="114" height="77" rx="29" fill="{body}"/>
<rect x="53" y="53" width="94" height="52" rx="20" fill="{face}"/>
<g fill="{eye}"><rect class="robot-eye" x="71" y="66" width="13" height="18" rx="6.5"/><rect class="robot-eye" x="116" y="66" width="13" height="18" rx="6.5"/></g>
<path d="M90 91Q100 99 110 91" fill="none" stroke="{eye}" stroke-width="3" stroke-linecap="round"/>
</g></g>'''

def surround(theme):
    panel, outline, accent, secondary = (
        ("#26314e","#4b5c8d","#b6c4ff","#e3bada")
        if theme=="dark" else ("#dce1ff","#a9b6e4","#4c5c92","#8b6488")
    )
    return f'''<g aria-hidden="true">
<circle cx="150" cy="150" r="96" fill="{panel}"/>
<circle cx="150" cy="150" r="107" fill="none" stroke="{outline}" stroke-width="1.6"/>
<g class="robot-orbit">
<path d="M150 43A107 107 0 0 1 257 150" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
<path d="M150 257A107 107 0 0 1 43 150" fill="none" stroke="{secondary}" stroke-width="4" stroke-linecap="round"/>
<circle cx="257" cy="150" r="5.5" fill="{accent}"/>
<circle cx="43" cy="150" r="4.5" fill="{secondary}"/>
</g></g>'''

def patch(svg, theme):
    # The upstream renderer draws the spinning avatar border, then the
    # inner clipped photo surface. Replace that whole independent surround.
    border=r'<path class="spin" d="M150\.0 38\.0[^>]*?/>\s*<clipPath id="ava">.*?</clipPath>\s*<path d="M150\.0 48\.0[^>]*?/>'
    svg,count=re.subn(border,lambda _:surround(theme),svg,count=1,flags=re.S)
    if not count:
        # The no-photo fallback uses the same outer ring but a single
        # filled interior shape rather than the clipping definition.
        fallback_border=r'<path class="spin" d="M150\.0 38\.0[^>]*?/>\s*<path d="M150\.0 52\.0[^>]*?/>'
        svg,count=re.subn(fallback_border,lambda _:surround(theme),svg,count=1,flags=re.S)
    if count!=1:
        raise RuntimeError("Could not locate upstream avatar surround")
    if 'aria-label="Animated AI assistant robot"' not in svg:
        image=r'<image\b[^>]*clip-path="url\(#ava\)"[^>]*/>'
        svg,n=re.subn(image,lambda _:robot(theme),svg,count=1)
        if not n:
            fallback=r'<path\b[^>]*transform="translate\(106\.0 194\.0\) scale\(0\.0917\)"[^>]*/>'
            svg,n=re.subn(fallback,lambda _:robot(theme),svg,count=1)
        if n!=1:
            raise RuntimeError("Could not locate official hero avatar")
        svg=svg.replace("</style>",CSS+"</style>",1)
    else:
        # Upgrade the currently published custom avatar without duplicating its animation CSS.
        svg=svg.replace("</style>",'.robot-orbit{transform-box:view-box;transform-origin:150px 150px;animation:robot-orbit 14s linear infinite;}@keyframes robot-orbit{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){.robot-orbit{animation:none!important}}</style>',1)
    ElementTree.fromstring(svg)
    return svg

def main():
    root=Path(sys.argv[1])
    for theme in ("light","dark"):
        f=root/f"hero-{theme}.svg"
        f.write_text(patch(f.read_text(),theme),encoding="utf-8")

if __name__=="__main__":
    main()


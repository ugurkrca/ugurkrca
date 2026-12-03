"""Tiny helper for hand-built animated SVGs (CSS keyframes only, no JS, so GitHub renders them)."""
import os
from html import escape

FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    # amber phosphor (default)
    "amber": {"bg": "#0b0906", "panel": "#15100a", "line": "#3d2c0f", "faint": "#6b4a12", "dim": "#b07a1c",
              "amber": "#ffb000", "hot": "#ffd479", "red": "#ff6b3d", "tile": "#2a1e0a"},
    # amber body, cool cyan highlights
    "amber-cyan": {"bg": "#0b0906", "panel": "#15100a", "line": "#3d2c0f", "faint": "#6b4a12", "dim": "#b07a1c",
                   "amber": "#ffb000", "hot": "#8be9ff", "red": "#ff6b3d", "tile": "#2a1e0a"},
    # green phosphor
    "green": {"bg": "#050a06", "panel": "#0b140d", "line": "#173d22", "faint": "#1f5c30", "dim": "#3fa060",
              "amber": "#33ff77", "hot": "#c2ffd6", "red": "#ff5f56", "tile": "#0f2416"},
    # ice / IBM blue
    "ice": {"bg": "#070b12", "panel": "#0d1420", "line": "#1c2d45", "faint": "#2a4a73", "dim": "#6f95c4",
            "amber": "#8cc8ff", "hot": "#eaf5ff", "red": "#ff7a7a", "tile": "#111d2e"},
}
C = THEMES[os.environ.get("PROFILE_THEME", "amber-cyan")]


def pct(t, T):
    return f"{max(0.0, min(100.0, t / T * 100)):.3f}%"


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.body, self.css, self.defs = [], [], []
        self.n = 0

    def uid(self, p="k"):
        self.n += 1
        return f"{p}{self.n}"

    def add(self, s):
        self.body.append(s)

    def anim(self, frames, dur, delay=0.0, origin=None, timing="linear", once=False):
        """frames: list of (selector, declarations). Returns a class name."""
        name = self.uid()
        fr = "".join(f"{sel}{{{decl}}}" for sel, decl in frames)
        self.css.append(f"@keyframes {name}{{{fr}}}")
        rep = "1 both" if once else "infinite"
        extra = f"transform-box:fill-box;transform-origin:{origin};" if origin else ""
        self.css.append(f".{name}{{animation:{name} {dur}s {timing} {delay}s {rep};{extra}}}")
        return name

    # --- common animation shapes -------------------------------------------------
    def window(self, t0, T, t1=None):
        """visible from t0 until t1 (default: end of loop), hidden otherwise"""
        t0 = max(t0, 0.01)
        t1 = T * 0.97 if t1 is None else t1
        return self.anim([
            (f"0%,{pct(t0 - 0.001, T)}", "opacity:0"),
            (f"{pct(t0, T)},{pct(t1 - 0.001, T)}", "opacity:1"),
            (f"{pct(t1, T)},100%", "opacity:0"),
        ], T)

    def hide_at(self, t0, T):
        """visible until t0, hidden until loop end, visible again at restart"""
        return self.anim([
            (f"0%,{pct(t0 - 0.001, T)}", "opacity:1"),
            (f"{pct(t0, T)},{pct(T * 0.97, T)}", "opacity:0"),
            ("100%", "opacity:1"),
        ], T)

    def cover(self, x, y, w, h, t0, dur, steps, T, fill):
        """background-coloured rect that slides right in steps -> typewriter reveal"""
        c = self.anim([
            (f"0%,{pct(t0, T)}", f"transform:translateX(0);opacity:1;animation-timing-function:steps({max(1, steps)},end)"),
            (f"{pct(t0 + dur, T)}", f"transform:translateX({w:.1f}px);opacity:1"),
            (f"{pct(t0 + dur + 0.01, T)},100%", f"transform:translateX({w:.1f}px);opacity:0"),
        ], T)
        self.add(f'<rect class="cover {c}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>')

    # --- primitives ---------------------------------------------------------------
    def text(self, x, y, s, size=14, fill=None, cls="", weight=None, anchor=None, raw=False, opacity=None):
        a = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-size="{size}"', f'fill="{fill or C["amber"]}"']
        if cls:
            a.append(f'class="{cls}"')
        if weight:
            a.append(f'font-weight="{weight}"')
        if anchor:
            a.append(f'text-anchor="{anchor}"')
        if opacity is not None:
            a.append(f'opacity="{opacity}"')
        body = s if raw else escape(s)
        self.add(f'<text {" ".join(a)} xml:space="preserve">{body}</text>')

    def render(self):
        css = "".join(self.css)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
            f"<title>{escape(self.title)}</title>"
            f"<style>text{{font-family:{FONT};}}{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}.cover{display:none}}"
            "</style>"
            f"<defs>{''.join(self.defs)}</defs>"
            f"{''.join(self.body)}</svg>\n"
        )


def tspans(parts):
    """parts: list of (text, colour[, weight])"""
    out = []
    for p in parts:
        w = f' font-weight="{p[2]}"' if len(p) > 2 else ""
        out.append(f'<tspan fill="{p[1]}"{w}>{escape(p[0])}</tspan>')
    return "".join(out)

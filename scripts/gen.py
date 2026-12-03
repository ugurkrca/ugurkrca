"""Generates the static animated SVGs in assets/. Run: python3 scripts/gen.py"""
import os
import random
from collections import deque
from pathlib import Path

from svgkit import C, Svg, tspans

OUT = Path(os.environ.get("PROFILE_OUT", Path(__file__).resolve().parent.parent / "assets"))
GLOW = ('<filter id="glow" x="-5%" y="-5%" width="110%" height="110%">'
        '<feGaussianBlur stdDeviation=".6" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
SCAN = ('<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1" fill="#000" opacity=".35"/></pattern>'
        '<radialGradient id="vig" cx="50%" cy="50%" r="75%">'
        '<stop offset="60%" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="100%" stop-color="#000" stop-opacity=".55"/></radialGradient>')


# ------------------------------------------------------------------------------ hero
def hero():
    W, H, T = 880, 440, 21
    fs, lh = 14, 21
    cw = fs * 0.6
    x0, y = 28, 72
    s = Svg(W, H, "Terminal boot log: Uğur Karaca, 3rd-year Computer Science & Engineering student at GTU")
    s.defs += [GLOW, SCAN, f'<clipPath id="scr"><rect x="0" y="34" width="{W}" height="{H - 34}"/></clipPath>']

    s.add(f'<rect width="{W}" height="{H}" rx="12" fill="{C["bg"]}" stroke="{C["line"]}"/>')
    s.add(f'<path d="M12 0H{W - 12}a12 12 0 0 1 12 12V34H0V12A12 12 0 0 1 12 0z" fill="{C["panel"]}"/>')
    for i in range(3):
        s.add(f'<circle cx="{22 + i * 18}" cy="17" r="5" fill="{C["faint"]}"/>')
    s.text(W / 2, 22, "ugur@gtu: ~ — tty1", 12, C["dim"], anchor="middle")

    flick = s.anim([("0%,100%", "opacity:1"), ("41%", "opacity:1"), ("42%", "opacity:.92"),
                    ("43%", "opacity:1"), ("77%", "opacity:.96"), ("78%", "opacity:1")], 6)
    s.add(f'<g clip-path="url(#scr)"><g class="{flick}" filter="url(#glow)">')

    D, A, HOT = C["dim"], C["amber"], C["hot"]
    prompt = [("ugur@gtu", HOT, 700), (":~$ ", D)]
    t = 0.3

    def out(parts, dt=0.22):
        nonlocal y, t
        s.text(x0, y, tspans(parts), fs, raw=True, cls=s.window(t, T))
        y += lh
        t += dt

    def cmd(c, pause=0.5):
        nonlocal y, t
        t += pause
        s.text(x0, y, tspans(prompt + [(c, A)]), fs, raw=True, cls=s.window(t, T))
        dur = len(c) * 0.075
        s.cover(x0 + 12 * cw - 1, y - 15, len(c) * fs * 0.63 + 6, lh, t + 0.35, dur, len(c), T, C["bg"])
        t += 0.35 + dur + 0.35
        y += lh

    boot = [
        ("0.000000", "ugurkrca-os 3.0 booting: GTU / Computer Engineering"),
        ("0.004210", "cpu0: year 3 of 4, caffeine-scheduled"),
        ("0.013370", "loading modules: c cpp java posix pthreads spring react"),
        ("0.020001", "mounting /home/ugur on /dev/istanbul ... done"),
    ]
    for ts, msg in boot:
        out([("[", D), (f"{ts:>12}", D), ("] ", D), (msg, A)])
    out([("[", D), ("  OK  ", HOT, 700), ("] ", D), ("Started select() event loop for every new idea", A)])
    out([("[", D), ("  OK  ", HOT, 700), ("] ", D), ("Reached target ", A), ("low-level.target", HOT)])
    y += lh * 0.6

    cmd("whoami")
    out([("Uğur Karaca", HOT, 700), (" · Systems Programming & Low-Level Architecture", A)], 0.15)
    out([("3rd-year Computer Engineering student @ Gebze Technical University", A)], 0.15)
    out([("I like the layer under the abstraction: sockets, fork(), mmap, CPUs.", A)], 0.15)
    y += lh * 0.6

    cmd("ls ~/projects")
    dirs = ["tcp-server/", "log-pipeline/", "cpu-sim/", "nlp-engine/", "games/", "it-inventory/"]
    out([(d + "  ", HOT if i % 2 == 0 else A, 700) for i, d in enumerate(dirs)], 0.3)

    cmd("cat ~/now.txt", 0.4)
    out([("▸ ", HOT), ("Software Team Leader", HOT, 700), (" @ GTU Blockchain", A), ("   since 10/2026", D)], 0.2)
    out([("▸ ", HOT), ("Mathematics Instructor", HOT, 700), (", teaching in English", A), ("   SAT · YKS · CEnT-S", D)], 0.4)

    s.text(x0, y, tspans(prompt), fs, raw=True, cls=s.window(t, T))
    blink = s.anim([("0%,49%", "opacity:1"), ("50%,100%", "opacity:0")], 1, timing="steps(1,end)")
    s.add(f'<g class="{s.window(t, T)}"><rect class="{blink}" x="{x0 + 12 * cw:.1f}" y="{y - 13}" '
          f'width="{cw:.1f}" height="16" fill="{A}"/></g>')
    s.add("</g></g>")
    s.add(f'<rect y="34" width="{W}" height="{H - 34}" fill="url(#scan)"/>')
    s.add(f'<rect y="34" width="{W}" height="{H - 34}" fill="url(#vig)" rx="12"/>')
    return s


# ------------------------------------------------------------------------------ cards
CW_, CH = 420, 262


def card(title, path, lang, desc):
    s = Svg(CW_, CH, f"{title}: {' '.join(desc)}")
    s.defs += [GLOW, SCAN]
    s.add(f'<rect x=".5" y=".5" width="{CW_ - 1}" height="{CH - 1}" rx="10" fill="{C["bg"]}" stroke="{C["line"]}"/>')
    s.add(f'<path d="M10 .5H{CW_ - 10}a9.5 9.5 0 0 1 9.5 9.5V28H.5V10A9.5 9.5 0 0 1 10 .5z" fill="{C["panel"]}"/>')
    for i in range(3):
        s.add(f'<circle cx="{18 + i * 14}" cy="14.5" r="4" fill="{C["faint"]}"/>')
    s.text(66, 19, path, 11, C["dim"])
    s.text(CW_ - 14, 19, lang, 11, C["hot"], anchor="end")
    s.add('<g filter="url(#glow)">')
    s.text(20, 56, title, 16, C["hot"], weight=700)
    for i, d in enumerate(desc):
        s.text(20, 77 + i * 15, d, 11.5, C["dim"])
    s.add(f'<line x1="20" x2="{CW_ - 20}" y1="104" y2="104" stroke="{C["line"]}" stroke-dasharray="2 4"/>')
    return s


def finish(s):
    s.add("</g>")
    s.add(f'<rect x="1" y="28" width="{CW_ - 2}" height="{CH - 29}" fill="url(#scan)"/>')
    return s


def box(s, cx, cy, w, h, label, size=11, fill=None, stroke=None, sub=None):
    s.add(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w}" height="{h}" rx="4" '
          f'fill="{C["panel"]}" stroke="{stroke or C["faint"]}"/>')
    s.text(cx, cy + size * 0.35 - (5 if sub else 0), label, size, fill or C["amber"], anchor="middle")
    if sub:
        s.text(cx, cy + 12, sub, 9.5, C["dim"], anchor="middle")


def mover(s, x, y, w, h, fill, frames, T, delay):
    c = s.anim(frames, T, delay)
    s.add(f'<rect class="{c}" x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="1" fill="{fill}"/>')


def tcp_server():
    s = card("single-threaded TCP server", "~/projects/tcp-server", "C · POSIX",
             ["One thread, many clients: select() multiplexing,",
              "per-client buffers, idle timeouts, clean SIGINT."])
    srv = (210, 180)
    clients = [(68, 132, "wizard"), (68, 228, "wizard"), (352, 132, "professor"), (352, 228, "wizard")]
    for cx, cy, _ in clients:
        s.add(f'<line x1="{cx}" y1="{cy}" x2="{srv[0]}" y2="{srv[1]}" stroke="{C["line"]}" stroke-dasharray="3 3"/>')
    T = 4
    for i, (cx, cy, _) in enumerate(clients):
        dx, dy = srv[0] - cx, srv[1] - cy
        mover(s, cx, cy, 7, 7, C["hot"], [
            ("0%", "transform:translate(0,0);opacity:0"), ("4%", "opacity:1"),
            ("38%", f"transform:translate({dx}px,{dy}px);opacity:1"),
            ("39%,100%", f"transform:translate({dx}px,{dy}px);opacity:0")], T, -i * 1.0)
        mover(s, *srv, 5, 5, C["dim"], [
            ("0%,45%", "transform:translate(0,0);opacity:0"), ("47%", "opacity:1"),
            ("82%", f"transform:translate({-dx}px,{-dy}px);opacity:1"),
            ("83%,100%", f"transform:translate({-dx}px,{-dy}px);opacity:0")], T, -i * 1.0)
    for cx, cy, name in clients:
        box(s, cx, cy, 84, 26, name)
    pulse = s.anim([("0%,100%", f"stroke:{C['faint']}"), ("40%", f"stroke:{C['hot']}"), ("60%", f"stroke:{C['faint']}")], 1)
    s.add(f'<rect class="{pulse}" x="{srv[0] - 62}" y="{srv[1] - 24}" width="124" height="48" rx="5" '
          f'fill="{C["panel"]}" stroke="{C["faint"]}" stroke-width="1.5"/>')
    s.text(srv[0], srv[1] - 2, "select()", 15, C["hot"], weight=700, anchor="middle")
    s.text(srv[0], srv[1] + 14, "hogwarts · 1 thread", 9.5, C["dim"], anchor="middle")
    return finish(s)


def log_pipeline():
    s = card("concurrent log analysis pipeline", "~/projects/log-pipeline", "C · POSIX",
             ["fork() + pthreads + mmap shared memory, semaphores,",
              "a watchdog, and severity-routed analyzer processes."])
    readers = [(58, 146), (58, 214)]
    disp = (196, 180)
    lanes = [(354, 124, "ERROR"), (354, 160, "WARN"), (354, 196, "INFO"), (354, 232, "DEBUG")]
    for r in readers:
        s.add(f'<line x1="{r[0]}" y1="{r[1]}" x2="{disp[0]}" y2="{disp[1]}" stroke="{C["line"]}" stroke-dasharray="3 3"/>')
    for lx, ly, _ in lanes:
        s.add(f'<line x1="{disp[0]}" y1="{disp[1]}" x2="{lx}" y2="{ly}" stroke="{C["line"]}" stroke-dasharray="3 3"/>')
    T, route = 4.8, [0, 2, 3, 2, 1, 2, 3, 0]
    for j, lane in enumerate(route):
        rx, ry = readers[j % 2]
        lx, ly, _ = lanes[lane]
        fill = C["red"] if lane == 0 else C["hot"]
        mover(s, rx, ry, 14, 4, fill, [
            ("0%", "transform:translate(0,0);opacity:0"), ("3%", "opacity:1"),
            ("40%,50%", f"transform:translate({disp[0] - rx}px,{disp[1] - ry}px);opacity:1"),
            ("85%", f"transform:translate({lx - rx}px,{ly - ry}px);opacity:1"),
            ("86%,100%", f"transform:translate({lx - rx}px,{ly - ry}px);opacity:0")], T, -j * 0.6)
    box(s, *readers[0], 80, 26, "reader 0")
    box(s, *readers[1], 80, 26, "reader 1")
    box(s, *disp, 100, 32, "dispatcher", 12, C["hot"])
    for lx, ly, name in lanes:
        box(s, lx, ly, 92, 24, name, 11, C["red"] if name == "ERROR" else C["amber"],
            stroke=C["red"] if name == "ERROR" else None)
    beat = s.anim([("0%,100%", "opacity:.35"), ("10%", "opacity:1"), ("20%", "opacity:.35"), ("30%", "opacity:1"), ("45%", "opacity:.35")], 1.6)
    s.text(disp[0], disp[1] + 34, "watchdog ♥", 10, C["dim"], anchor="middle", cls=beat)
    return finish(s)


def cpu_sim():
    s = card("virtual CPU & assembly interpreter", "~/projects/cpu-sim", "C++",
             ["Fetch-decode-execute on a custom ISA. Hand-written",
              "lexer, 6 registers, 100 bytes of RAM, no strtok."])
    prog = ["MOV R1, 3", "PRN R1", "SUB R1, 1", "JPN R1, 5", "JMP 1", "HLT"]
    y0, dy = 128, 19
    trace = [0, 1, 2, 3, 4, 1, 2, 3, 4, 1, 2, 3, 5]
    step, start = 0.55, 0.5
    T = start + len(trace) * step + 2.2
    times = [start + k * step for k in range(len(trace))]
    frames = [(f"0%,{times[0] / T * 100 - 0.01:.3f}%", "transform:translateY(0);opacity:0")]
    for k, pc in enumerate(trace):
        frames.append((f"{times[k] / T * 100:.3f}%", f"transform:translateY({pc * dy}px);opacity:1"))
    frames.append(("97%", f"transform:translateY({trace[-1] * dy}px);opacity:1"))
    frames.append(("100%", f"transform:translateY({trace[-1] * dy}px);opacity:0"))
    pcbar = s.anim(frames, T, timing="steps(1,end)")
    s.add(f'<rect class="{pcbar}" x="20" y="{y0 - 13}" width="176" height="18" rx="3" fill="{C["faint"]}" opacity=".7"/>')
    for i, line in enumerate(prog):
        s.text(28, y0 + i * dy, f"{i:02d}", 12, C["faint"])
        op, arg = line.split(" ", 1) if " " in line else (line, "")
        s.text(56, y0 + i * dy, tspans([(op + " ", C["hot"], 700), (arg, C["amber"])]), 12.5, raw=True)

    # register panel
    px = 226
    s.add(f'<rect x="{px}" y="114" width="176" height="124" rx="5" fill="{C["panel"]}" stroke="{C["line"]}"/>')
    labels = [("PC", 138), ("R1", 166), ("OUT", 194)]
    for name, yy in labels:
        s.text(px + 14, yy, name, 11, C["dim"])

    def seq(x, yy, vals, size=14):
        """vals: list of (t, text); each shown until next"""
        for i, (t0, txt) in enumerate(vals):
            t1 = vals[i + 1][0] if i + 1 < len(vals) else None
            s.text(x, yy, txt, size, C["hot"], weight=700, cls=s.window(t0, T, t1))

    seq(px + 54, 138, [(times[k], f"{pc:02d}") for k, pc in enumerate(trace)])
    r1, outv, r1_vals, out_vals = 0, [], [(0, "0")], []
    for k, pc in enumerate(trace):
        if pc == 0:
            r1 = 3
            r1_vals.append((times[k], str(r1)))
        elif pc == 2:
            r1 -= 1
            r1_vals.append((times[k], str(r1)))
        elif pc == 1:
            outv.append(str(r1))
            out_vals.append((times[k], " ".join(outv)))
    seq(px + 54, 166, r1_vals)
    seq(px + 54, 194, [(0, "")] + out_vals)
    s.text(px + 14, 224, "HLT · dumping regs + mem", 10.5, C["amber"], cls=s.window(times[-1] + 0.3, T))
    return finish(s)


def nlp_engine():
    s = card("vector-based NLP engine", "~/projects/nlp-engine", "C",
             ["A vector-space Q&A search engine in pure C:",
              "own embeddings, serialization, similarity. 0 deps."])
    T = 9
    q = "what is C?"
    s.text(20, 128, tspans([("> ", C["dim"]), (q, C["hot"])]), 12.5, raw=True)
    s.cover(20 + 2 * 7.5, 116, len(q) * 8 + 4, 17, 0.3, len(q) * 0.08, len(q), T, C["bg"])
    rnd = random.Random(7)
    for r in range(4):
        for c in range(22):
            x, yy = 20 + c * 9, 140 + r * 9
            d = rnd.uniform(1.1, 2.6)
            on = rnd.random() < 0.3
            f = s.anim([("0%,100%", f"opacity:{1 if on else .2}"), (f"{rnd.randint(20, 45)}%", f"opacity:{.2 if on else 1}"),
                        (f"{rnd.randint(55, 85)}%", f"opacity:{1 if on else .2}")], round(d, 2), timing="steps(1,end)")
            s.add(f'<rect class="{f}" x="{x}" y="{yy}" width="7" height="7" fill="{C["amber"]}"/>')
    s.text(20, 192, "one-hot · char × position", 9.5, C["dim"])

    s.text(232, 126, "cosine-ish similarity", 9.5, C["dim"])
    cands = [("what is C?", 0.94), ("what is a pointer?", 0.47), ("who wrote linux?", 0.21)]
    for i, (lab, v) in enumerate(cands):
        yy = 144 + i * 24
        col = C["hot"] if i == 0 else C["dim"]
        s.text(232, yy, lab, 10.5, col)
        s.text(400, yy, f"{v:.2f}", 10.5, col, anchor="end", cls=s.window(2.6, T))
        s.add(f'<rect x="232" y="{yy + 4}" width="168" height="5" rx="2" fill="{C["tile"]}"/>')
        g = s.anim([(f"0%,{1.4 / T * 100:.2f}%", "transform:scaleX(0)"), (f"{2.5 / T * 100:.2f}%,97%", f"transform:scaleX({v})"),
                    ("100%", "transform:scaleX(0)")], T, origin="left")
        s.add(f'<rect class="{g}" x="232" y="{yy + 4}" width="168" height="5" rx="2" fill="{col}"/>')
    ans = "A powerful general-purpose programming language."
    s.text(20, 230, tspans([("A: ", C["hot"], 700), (ans, C["amber"])]), 11.5, raw=True, cls=s.window(3.0, T))
    s.cover(20 + 3 * 6.9, 218, len(ans) * 7.3, 17, 3.1, len(ans) * 0.045, len(ans), T, C["bg"])
    return finish(s)


def games():
    s = card("algorithmic game collection", "~/projects/games", "C · C++",
             ["Minesweeper, Reversi, Battleship, Connect-Four,",
              "Vault Breaker, Wizard Duel. No engines, just logic."])
    R, Cc, cs, gx, gy = 5, 10, 18, 20, 116
    mines = {(0, 1), (0, 8), (1, 9), (2, 0), (3, 8), (4, 2), (4, 5)}
    num = {(r, c): sum((r + a, c + b) in mines for a in (-1, 0, 1) for b in (-1, 0, 1))
           for r in range(R) for c in range(Cc)}
    click = (2, 4)
    dist, dq = {click: 0}, deque([click])
    while dq:  # the recursive flood-fill, iteratively
        r, c = dq.popleft()
        if num[(r, c)]:
            continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                n = (r + a, c + b)
                if 0 <= n[0] < R and 0 <= n[1] < Cc and n not in dist and n not in mines:
                    dist[n] = dist[(r, c)] + 1
                    dq.append(n)
    T = 7
    for r in range(R):
        for c in range(Cc):
            x, yy = gx + c * cs, gy + r * cs
            s.add(f'<rect x="{x}" y="{yy}" width="{cs - 1}" height="{cs - 1}" fill="{C["panel"]}"/>')
            n = num[(r, c)]
            if (r, c) not in mines and n:
                s.text(x + cs / 2 - .5, yy + 13, str(n), 11, [C["dim"], C["amber"], C["hot"], C["red"]][min(n, 4) - 1],
                       weight=700, anchor="middle")
            cls = s.hide_at(1.0 + dist[(r, c)] * 0.16, T) if (r, c) in dist else ""
            s.add(f'<rect class="{cls}" x="{x}" y="{yy}" width="{cs - 1}" height="{cs - 1}" rx="2" '
                  f'fill="{C["tile"]}" stroke="{C["line"]}"/>')
    cx, cy = gx + click[1] * cs + 9, gy + click[0] * cs + 9
    ring = s.anim([("0%,10%", "transform:scale(.2);opacity:0"), ("13%", "opacity:1"), ("22%,100%", "transform:scale(1.6);opacity:0")], T, origin="center")
    s.add(f'<circle class="{ring}" cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{C["hot"]}" stroke-width="2"/>')
    s.add(f'<path class="{s.window(0.4, T)}" d="M{cx} {cy}l0 13l3.5-3l2.5 5l2-1l-2.5-5l4.5 0z" fill="{C["hot"]}" stroke="{C["bg"]}"/>')
    s.text(gx, gy + R * cs + 16, "recursive flood-fill reveal", 9.5, C["dim"])

    names = ["minesweeper", "reversi", "battleship", "connect-four", "vault-breaker", "wizard-duel"]
    for i, n in enumerate(names):
        hot = i == 0
        s.text(226, 128 + i * 19, ("▸ " if hot else "  ") + n, 12, C["hot"] if hot else C["dim"], weight=700 if hot else None)
    return finish(s)


def inventory():
    s = card("IT inventory & asset management", "~/projects/it-inventory", "Java · React",
             ["Full-stack asset tracking: assignments, returns,",
              "audit log, .xlsx export. Spring Boot + React."])
    T = 9
    for x, h in [(20, "TAG"), (96, "DEVICE"), (306, "STATUS")]:
        s.text(x, 124, h, 9.5, C["dim"])
    rows = [("LT-042", "ThinkPad T14", [(0, "IN STOCK"), (1.6, "ASSIGNED")]),
            ("MN-117", 'Dell 27" monitor', [(0, "ASSIGNED"), (3.4, "RETURNED"), (5.2, "IN STOCK")]),
            ("SW-008", "Cisco switch 24p", [(0, "IN STOCK")])]
    for i, (tag, dev, states) in enumerate(rows):
        yy = 146 + i * 22
        s.text(20, yy, tag, 12, C["hot"], weight=700)
        s.text(96, yy, dev, 12, C["amber"])
        for k, (t0, st) in enumerate(states):
            t1 = states[k + 1][0] if k + 1 < len(states) else None
            col = C["hot"] if st == "ASSIGNED" else (C["red"] if st == "RETURNED" else C["dim"])
            cls = s.window(t0, T, t1) if len(states) > 1 else ""
            s.add(f'<g class="{cls}"><rect x="306" y="{yy - 12}" width="94" height="17" rx="8.5" fill="none" stroke="{col}"/>'
                  f'<text x="353" y="{yy}" font-size="10" fill="{col}" text-anchor="middle" font-weight="700">{st}</text></g>')
    s.add(f'<line x1="20" x2="400" y1="198" y2="198" stroke="{C["line"]}"/>')
    logs = [(1.6, "14:02  ASSIGN  LT-042 → E-1043"), (3.4, "14:09  RETURN  MN-117 ← E-0871"),
            (6.2, "14:11  EXPORT  inventory.xlsx ✓")]
    for i, (t0, msg) in enumerate(logs):
        s.text(20, 216 + i * 15, msg, 10.5, C["amber"] if i < 2 else C["hot"], cls=s.window(t0, T))
    return finish(s)


def main():
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    (OUT / "terminal.svg").write_text(hero().render())
    for name, fn in [("tcp-server", tcp_server), ("log-pipeline", log_pipeline), ("cpu-sim", cpu_sim),
                     ("nlp-engine", nlp_engine), ("games", games), ("it-inventory", inventory)]:
        (OUT / "cards" / f"{name}.svg").write_text(fn().render())
    print("wrote", OUT)


if __name__ == "__main__":
    main()

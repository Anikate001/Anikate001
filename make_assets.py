"""Generate every SVG used by the profile README.

Run:  python make_assets.py   (writes into ./assets)
All numbers on the cards come from each project's own README/eval.
"""
from pathlib import Path
from xml.sax.saxutils import escape as e

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

SANS = "'Inter','Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',ui-monospace,Menlo,Consolas,monospace"

BG, SURF, LINE = "#0B0D12", "#11141C", "#232938"
TXT, MUTED = "#E6EAF2", "#8A93A6"
VIOLET, CYAN, GREEN = "#8B5CF6", "#22D3EE", "#34D399"

COMMON_DEFS = f"""
    <linearGradient id="brand" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity=".9"/>
      <stop offset=".5" stop-color="{LINE}"/>
      <stop offset="1" stop-color="{CYAN}" stop-opacity=".9"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="#1C2130"/>
    </pattern>"""

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def write(name, svg):
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- hero
def hero():
    W, H = 1200, 440
    cx, cy, r = 940, 214, 150
    import math
    names = ["Planner", "Researcher", "Analyst", "Writer", "Critic"]
    pts = []
    for i in range(5):
        a = math.radians(-90 + i * 72)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    cycle = 7.5  # seconds for one full pass around the loop
    seg = 1.0 / 6  # 5 hops + a beat of rest
    edges, packets, nodes, spokes = [], [], [], []
    for i in range(5):
        x, y = pts[i]
        spokes.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{LINE}" stroke-dasharray="2 6"/>')
    hops = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 3)]  # critic sends the draft back to the writer
    for k, (a, b) in enumerate(hops):
        (x1, y1), (x2, y2) = pts[a], pts[b]
        if k < 4:
            edges.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#4B4F7A" stroke-opacity=".9" stroke-width="1.6"/>')
            path = f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"
            color = CYAN
        else:  # curved revision loop, outside the pentagon
            mx, my = (x1 + x2) / 2 - 70, (y1 + y2) / 2
            path = f"M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}"
            edges.append(f'<path d="{path}" fill="none" stroke="{VIOLET}" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="5 5"><animate attributeName="stroke-dashoffset" from="20" to="0" dur="1s" repeatCount="indefinite"/></path>')
            color = VIOLET
        t0, t1 = k * seg, (k + 1) * seg
        kt = f"0;{t0:.4f};{t1:.4f};1"
        packets.append(f"""
      <circle r="4.5" fill="{color}" filter="url(#glow)" opacity="0">
        <animateMotion dur="{cycle}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="{kt}" calcMode="linear"/>
        <animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" values="0;1;1;0" keyTimes="{kt}" calcMode="discrete"/>
      </circle>""")

    for i, (x, y) in enumerate(pts):
        w = 128
        arrive = (i * seg) if i else 0.0  # node lights up when a packet lands
        on = max(arrive - 0.0001, 0)
        off = min(arrive + seg * 0.9, 0.999)
        if i == 0:
            vals, kts = "0;.3;0;0", f"0;0.0001;{off:.4f};1"
        else:
            vals, kts = "0;0;.3;0;0", f"0;{on:.4f};{arrive:.4f};{off:.4f};1"
        nodes.append(f"""
      <g transform="translate({x - w/2:.1f} {y - 19:.1f})">
        <rect width="{w}" height="38" rx="19" fill="{SURF}" stroke="url(#brand)" stroke-width="1.4"/>
        <rect width="{w}" height="38" rx="19" fill="{VIOLET}" opacity="0">
          <animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" values="{vals}" keyTimes="{kts}"/>
        </rect>
        <text x="{w/2}" y="24.5" text-anchor="middle" style="font:600 14px {MONO};fill:{TXT}">{names[i]}</text>
      </g>""")

    chips = ["Multi-agent systems", "RAG", "LLM fine-tuning", "Backend APIs"]
    chip_svg, x = [], 72
    for c in chips:
        w = 8.6 * len(c) + 30
        chip_svg.append(f'<g transform="translate({x:.0f} 300)"><rect width="{w:.0f}" height="32" rx="16" fill="{SURF}" stroke="{LINE}"/><text x="{w/2:.0f}" y="21" text-anchor="middle" style="font:500 14px {SANS};fill:#C9D1E0">{e(c)}</text></g>')
        x += w + 10

    lines = [
        "building multi-agent systems that plan and critique",
        "shipping RAG that is measured, not guessed",
        "fine-tuning open LLMs with QLoRA",
    ]
    typed = []
    for i, ln in enumerate(lines):
        typed.append(f"""
    <clipPath id="type{i}"><rect x="72" y="246" height="30" width="0">
      <animate attributeName="width" dur="12s" begin="{i*4}s" repeatCount="indefinite" values="0;640;640;0;0" keyTimes="0;.13;.30;.31;1"/>
    </rect></clipPath>""")
    typed_text = "".join(
        f'<text x="72" y="268" clip-path="url(#type{i})" style="font:500 17px {MONO};fill:{GREEN}">&gt; {e(ln)}</text>'
        for i, ln in enumerate(lines)
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Anikate Sharma, Software Engineer building agentic and generative AI. Animated diagram of a five-agent loop: Planner, Researcher, Analyst, Writer, Critic.">
  <defs>{COMMON_DEFS}
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#DDD6FE"/><stop offset="1" stop-color="#A5F3FC"/>
    </linearGradient>
    <radialGradient id="g1" cx="0.78" cy="0.5" r="0.45"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".28"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
    <radialGradient id="g2" cx="0.12" cy="0.1" r="0.5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".12"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    {''.join(typed)}
    <style>
      .cursor{{animation:blink 1.1s steps(1) infinite}}
      @keyframes blink{{50%{{opacity:0}}}}
      .pulse{{transform-origin:84px 381px;animation:pulse 2s ease-out infinite}}
      @keyframes pulse{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(2.6);opacity:0}}}}
      .core{{transform-origin:{cx}px {cy}px;animation:spin 18s linear infinite}}
      @keyframes spin{{to{{transform:rotate(360deg)}}}}
      {REDUCED}
    </style>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect width="{W}" height="{H}" fill="url(#g1)"/>
    <rect width="{W}" height="{H}" fill="url(#g2)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="21" fill="none" stroke="{LINE}"/>

    <text x="72" y="88" style="font:500 16px {MONO}"><tspan fill="{CYAN}">~/anikate</tspan><tspan fill="{MUTED}"> $ whoami</tspan></text>
    <rect class="cursor" x="250" y="74" width="9" height="18" fill="{CYAN}"/>
    <text x="68" y="168" style="font:800 70px {SANS};fill:url(#name);letter-spacing:-1.5px">Anikate Sharma</text>
    <text x="72" y="212" style="font:500 23px {SANS};fill:#C9D1E0">Software Engineer · Agentic &amp; Generative AI</text>
    {typed_text}
    {''.join(chip_svg)}
    <circle class="pulse" cx="84" cy="381" r="6" fill="{GREEN}"/>
    <circle cx="84" cy="381" r="6" fill="{GREEN}"/>
    <text x="100" y="386" style="font:500 15px {SANS};fill:{MUTED}">SDE @ American Chase</text>

    <g>
      {''.join(spokes)}
      <g class="core">
        <polygon points="{cx},{cy-30} {cx+26},{cy-15} {cx+26},{cy+15} {cx},{cy+30} {cx-26},{cy+15} {cx-26},{cy-15}" fill="none" stroke="url(#brand)" stroke-width="1.5"/>
      </g>
      <circle cx="{cx}" cy="{cy}" r="16" fill="{SURF}" stroke="{LINE}"/>
      <text x="{cx}" y="{cy+4.5}" text-anchor="middle" style="font:700 12px {MONO};fill:{TXT}">LLM</text>
      {''.join(edges)}
      {''.join(packets)}
      {''.join(nodes)}
      <text x="{cx}" y="414" text-anchor="middle" style="font:500 12.5px {MONO};fill:{MUTED}">NEXUS · agent loop with critic revisions</text>
    </g>
  </g>
</svg>"""
    write("hero.svg", svg)


# --------------------------------------------------------------------------- cards
CW, CH = 560, 330


def card_shell(title, tag, desc, body, chips, label):
    chip_svg, x = [], 28
    for c in chips:
        w = 8.4 * len(c) + 26
        chip_svg.append(f'<g transform="translate({x:.0f} {CH-54})"><rect width="{w:.0f}" height="30" rx="8" fill="#161A24" stroke="{LINE}"/><text x="{w/2:.0f}" y="20" text-anchor="middle" style="font:500 14px {MONO};fill:#AEB6C6">{e(c)}</text></g>')
        x += w + 8
    tw = 9 * len(tag) + 26
    desc_svg = "".join(
        f'<text x="28" y="{98 + i*25}" style="font:400 17px {SANS};fill:#B4BCCB">{e(d)}</text>' for i, d in enumerate(desc)
    )
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}" role="img" aria-label="{e(label)}">
  <defs>{COMMON_DEFS}
    <radialGradient id="cg" cx="1" cy="0" r="0.9"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".16"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
    <style>{REDUCED}</style>
  </defs>
  <rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="18" fill="{BG}"/>
  <rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="18" fill="url(#cg)"/>
  <rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="18" fill="none" stroke="{LINE}"/>
  <rect x="28" y="0" width="90" height="3" rx="1.5" fill="url(#brand)"/>
  <text x="28" y="62" style="font:750 29px {SANS};fill:{TXT};letter-spacing:-.5px">{e(title)}</text>
  <g transform="translate({CW-28-tw:.0f} 38)"><rect width="{tw:.0f}" height="30" rx="15" fill="none" stroke="url(#brand)"/><text x="{tw/2:.0f}" y="20" text-anchor="middle" style="font:600 13.5px {MONO};fill:{CYAN}">{e(tag)}</text></g>
  {desc_svg}
  {body}
  {''.join(chip_svg)}
</svg>"""


def bar_row(y, label, before, after, after_txt, maxv=100, width=250, before_txt=None):
    x0 = 190
    bw = width * before / maxv
    aw = width * after / maxv
    btxt = f'<text x="{x0 + bw:.0f}" y="{y-8}" text-anchor="middle" style="font:500 12px {MONO};fill:{MUTED}">{e(before_txt)}</text>' if before_txt else ""
    return f"""
  <text x="28" y="{y+6}" style="font:500 16px {SANS};fill:#C9D1E0">{e(label)}</text>
  <rect x="{x0}" y="{y-6}" width="{width}" height="14" rx="7" fill="#1A1F2B"/>
  <rect x="{x0}" y="{y-6}" width="{aw:.1f}" height="14" rx="7" fill="url(#brand)">
    <animate attributeName="width" values="{bw:.1f};{aw:.1f};{aw:.1f};{bw:.1f}" keyTimes="0;.25;.85;1" dur="6s" repeatCount="indefinite"/>
  </rect>
  <rect x="{x0 + bw - 1.5:.1f}" y="{y-10}" width="3" height="22" rx="1.5" fill="{MUTED}"/>
  {btxt}
  <text x="{x0 + width + 14}" y="{y+6}" style="font:700 17px {SANS};fill:{GREEN}">{e(after_txt)}</text>"""


def card_documind():
    body = (
        bar_row(178, "Recall@5", 57, 93, "93%", before_txt="57%")
        + bar_row(222, "Correctness", 53, 90, "90%", before_txt="53%")
        + f'<text x="190" y="255" style="font:400 13px {SANS};fill:{MUTED}">500 → 100-word chunks · 40-question golden set</text>'
    )
    write("card-documind.svg", card_shell(
        "DocuMind", "RAG", ["Chat with your PDFs and get answers that cite", "their sources. The eval harness chose the chunking."],
        body, ["Python", "pgvector", "Groq", "Streamlit"],
        "DocuMind: RAG document Q&A. Recall@5 rose from 57% to 93% and answer correctness from 53% to 90% after retuning chunk size."))


def card_nexus():
    steps = ["Plan", "Research", "Analyse", "Write", "Critic"]
    xs = [28 + i * 104 for i in range(5)]
    y = 200
    parts = []
    for i, (x, s) in enumerate(zip(xs, steps)):
        parts.append(f'<g transform="translate({x} {y-18})"><rect width="92" height="36" rx="10" fill="{SURF}" stroke="url(#brand)" stroke-width="1.2"/><text x="46" y="23.5" text-anchor="middle" style="font:600 13.5px {MONO};fill:{TXT}">{s}</text></g>')
        if i < 4:
            parts.append(f'<path d="M{x+93} {y} L{x+103} {y}" stroke="{MUTED}" stroke-width="1.5"/>')
    wx, cx = xs[3] + 46, xs[4] + 46
    loop = f"M{cx} {y-19} C{cx} {y-44} {wx} {y-44} {wx} {y-19}"
    parts.append(f'<path d="{loop}" fill="none" stroke="{VIOLET}" stroke-width="1.5" stroke-dasharray="5 4"><animate attributeName="stroke-dashoffset" from="18" to="0" dur="1s" repeatCount="indefinite"/></path>')
    track = f"M{xs[0]+46} {y+28} L{xs[4]+46} {y+28}"
    parts.append(f'<path d="{track}" stroke="{LINE}" stroke-width="2"/>')
    parts.append(f'<circle r="5" fill="{CYAN}" filter="url(#glow)"><animateMotion dur="4s" repeatCount="indefinite" path="{track}"/></circle>')
    parts.append(f'<text x="28" y="262" style="font:500 14px {SANS};fill:{MUTED}">critic score &lt; 7 → revise (max 3) · human approval gate</text>')
    write("card-nexus.svg", card_shell(
        "NEXUS", "multi-agent", ["Five LangGraph agents research a question and", "write a cited report, with a self-critique loop."],
        "".join(parts), ["LangGraph", "FastAPI", "Postgres", "Redis", "Docker"],
        "NEXUS: five LangGraph agents (plan, research, analyse, write, critic) produce a cited report; the critic sends drafts scoring below 7 back for revision up to 3 times."))


def card_mistral():
    x0, width = 190, 250
    rows = [("Base model", 0.259, "#3A4255", "0.259"), ("+ QLoRA", 0.411, "url(#brand)", "0.411")]
    parts = []
    for i, (lab, v, fill, txt) in enumerate(rows):
        y = 172 + i * 44
        w = width * v / 0.5
        anim = f'<animate attributeName="width" values="0;{w:.1f};{w:.1f}" keyTimes="0;.3;1" dur="6s" repeatCount="indefinite"/>' if i else ""
        parts.append(f"""
  <text x="28" y="{y+6}" style="font:500 16px {SANS};fill:#C9D1E0">{lab}</text>
  <rect x="{x0}" y="{y-8}" width="{width}" height="18" rx="5" fill="#1A1F2B"/>
  <rect x="{x0}" y="{y-8}" width="{w:.1f}" height="18" rx="5" fill="{fill}">{anim}</rect>
  <text x="{x0 + width + 14}" y="{y+7}" style="font:700 17px {SANS};fill:{GREEN if i else MUTED}">{txt}</text>""")
    parts.append(f'<text x="190" y="252" style="font:400 13px {SANS};fill:{MUTED}">ROUGE-L, +59%, on 81 held-out questions</text>')
    write("card-mistral.svg", card_shell(
        "Mistral-7B QLoRA", "fine-tuning", ["Customer-support fine-tune trained on a free", "Colab GPU, adapter published on Hugging Face."],
        "".join(parts), ["PyTorch", "PEFT", "TRL", "bitsandbytes"],
        "Mistral-7B QLoRA: customer-support fine-tune. ROUGE-L rose from 0.259 to 0.411 on 81 held-out questions."))


def card_jobagent():
    steps = ["Queue", "Tailor CV", "Detect ATS", "Fill form", "Submit"]
    x0, x1, y = 56, 504, 196
    gap = (x1 - x0) / 4
    parts = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="3" stroke-linecap="round"/>',
             f'<line x1="{x0}" y1="{y}" x2="{x0}" y2="{y}" stroke="url(#brand)" stroke-width="3" stroke-linecap="round"><animate attributeName="x2" values="{x0};{x1};{x1}" keyTimes="0;.7;1" dur="5s" repeatCount="indefinite"/></line>']
    for i, s in enumerate(steps):
        x = x0 + i * gap
        t = 0.7 * i / 4
        parts.append(f"""
  <circle cx="{x:.0f}" cy="{y}" r="11" fill="{SURF}" stroke="{LINE}" stroke-width="2"/>
  <circle cx="{x:.0f}" cy="{y}" r="11" fill="{GREEN}" opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{max(t-0.001,0):.3f};{t+0.001:.3f};1" dur="5s" repeatCount="indefinite"/></circle>
  <path d="M{x-4.5:.1f} {y} l3 3.5 l6 -7" fill="none" stroke="{BG}" stroke-width="2.2" stroke-linecap="round"/>
  <text x="{x:.0f}" y="{y+36}" text-anchor="middle" style="font:500 13.5px {MONO};fill:#C9D1E0">{s}</text>""")
    parts.append(f'<text x="28" y="262" style="font:500 14px {SANS};fill:{MUTED}">one queue of job URLs in, submitted applications out</text>')
    write("card-jobagent.svg", card_shell(
        "Job Application Agent", "automation", ["Tailors the resume and cover letter, opens a real", "browser, detects the ATS and fills the form."],
        "".join(parts), ["LangGraph", "Playwright", "SQLAlchemy", "OpenAI"],
        "Job Application Agent: takes a queue of job URLs, tailors the resume, detects the ATS platform and fills and submits the form."))


# --------------------------------------------------------------------------- section headers
def header(file, num, title, W=900):
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 54" width="{W}" height="54" role="img" aria-label="{e(title)}">
  <defs>{COMMON_DEFS}
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VIOLET}"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".6"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
  </defs>
  <text x="0" y="33" style="font:600 17px {MONO};fill:{VIOLET}">{num}</text>
  <text x="38" y="34" style="font:750 25px {SANS};fill:#8B949E;letter-spacing:-.3px">{e(title)}</text>
  <rect x="0" y="48" width="{W}" height="2" rx="1" fill="url(#fade)"/>
</svg>"""
    write(file, svg)


if __name__ == "__main__":
    hero()
    card_documind(); card_nexus(); card_mistral(); card_jobagent()
    header("h-about.svg", "01", "About")
    header("h-work.svg", "02", "Selected work")
    header("h-stack.svg", "03", "Toolkit")
    print("ok")

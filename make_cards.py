"""Generate the ink-wash project cards and section headers for the profile README."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

FONT = "Georgia,'Times New Roman',serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
JP = "'Noto Serif CJK JP','Hiragino Mincho ProN','Yu Mincho',serif"

DEFS = """
  <defs>
    <filter id="paper" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.38  0 0 0 0 0.30  0 0 0 0.06 0"/>
      <feComposite in2="SourceGraphic" operator="in"/>
    </filter>
    <filter id="brush" x="-5%" y="-40%" width="110%" height="180%">
      <feTurbulence type="fractalNoise" baseFrequency="0.04 0.15" numOctaves="3" seed="11" result="t"/>
      <feDisplacementMap in="SourceGraphic" in2="t" scale="6" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </defs>"""

CARDS = [
    {
        "file": "card-documind.svg",
        "kanji": "知",
        "title": "DocuMind",
        "tag": "RAG · document Q&A",
        "lines": ["Chat with your PDFs and get cited answers.",
                  "A 40-question eval harness drove the chunking design."],
        "metrics": [("93%", "Recall@5"), ("53→90%", "answer correctness"), ("100%", "faithfulness")],
        "chips": ["Python", "pgvector", "Groq", "Streamlit"],
    },
    {
        "file": "card-nexus.svg",
        "kanji": "連",
        "title": "NEXUS",
        "tag": "multi-agent research",
        "lines": ["Five LangGraph agents plan, research, write",
                  "and critique a cited report, with human approval."],
        "metrics": [("5", "agents"), ("≤3", "critic revision loops"), ("HITL", "approval gate")],
        "chips": ["LangGraph", "FastAPI", "Postgres", "Redis", "Docker"],
    },
    {
        "file": "card-mistral.svg",
        "kanji": "鍛",
        "title": "Mistral-7B QLoRA",
        "tag": "LLM fine-tuning",
        "lines": ["Customer-support fine-tune on a free GPU,",
                  "evaluated on 81 held-out questions."],
        "metrics": [("0.26→0.41", "ROUGE-L"), ("+59%", "vs base"), ("81", "held-out Qs")],
        "chips": ["PyTorch", "PEFT", "TRL", "bitsandbytes"],
    },
    {
        "file": "card-jobagent.svg",
        "kanji": "動",
        "title": "Job Application Agent",
        "tag": "browser automation agent",
        "lines": ["Takes a queue of job URLs, tailors the resume,",
                  "detects the ATS and fills the form end to end."],
        "metrics": [("0", "clicks per application"), ("ATS", "auto-detected"), ("E2E", "pipeline")],
        "chips": ["LangGraph", "Playwright", "SQLAlchemy", "OpenAI"],
    },
]


def chip_row(chips, x, y):
    out, cx = [], x
    for c in chips:
        w = 9 * len(c) + 24
        out.append(
            f'<g transform="translate({cx:.0f} {y})"><rect width="{w:.0f}" height="28" rx="14" '
            f'fill="none" stroke="#1a1a1a" stroke-opacity=".55"/>'
            f'<text x="{w/2:.0f}" y="19" text-anchor="middle" '
            f'style="font:500 14px {MONO};fill:#2b2b2b">{escape(c)}</text></g>'
        )
        cx += w + 8
    return "\n    ".join(out)


def card(c):
    W, H = 580, 270
    metrics = []
    for i, (val, label) in enumerate(c["metrics"]):
        mx = 30 + i * 178
        metrics.append(
            f'<text x="{mx}" y="178" style="font:700 30px {FONT};fill:#c1121f">{escape(val)}</text>'
            f'<text x="{mx}" y="202" style="font:500 16px {FONT};fill:#4f4a42">{escape(label)}</text>'
        )
    lines = "".join(
        f'<text x="30" y="{108 + i*25}" style="font:400 17.5px {FONT};fill:#2f2f2f">{escape(l)}</text>'
        for i, l in enumerate(c["lines"])
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(c['title'])}: {escape(' '.join(c['lines']))}">
  {DEFS}
  <style>
    .rise{{animation:rise .9s ease-out both}}
    .ink{{stroke-dasharray:300;stroke-dashoffset:300;animation:draw 1.4s ease .2s forwards}}
    @keyframes rise{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
    @keyframes draw{{to{{stroke-dashoffset:0}}}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ink{{stroke-dashoffset:0}}}}
  </style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="#f4efe6"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="#f4efe6" filter="url(#paper)"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="none" stroke="#1a1a1a" stroke-opacity=".18"/>
  <text x="{W-34}" y="{H-36}" text-anchor="end" style="font:700 150px {JP};fill:#1a1a1a;opacity:.06">{c['kanji']}</text>
  <g class="rise">
    <text x="30" y="56" style="font:700 31px {FONT};fill:#111">{escape(c['title'])}</text>
    <text x="{W-30}" y="54" text-anchor="end" style="font:italic 400 15px {FONT};fill:#c1121f">{escape(c['tag'])}</text>
    <path class="ink" filter="url(#brush)" d="M30 70 C110 66 190 69 260 64" fill="none" stroke="#c1121f" stroke-width="4" stroke-linecap="round"/>
    {lines}
    {''.join(metrics)}
    {chip_row(c["chips"], 30, 226)}
  </g>
</svg>
"""
    (OUT / c["file"]).write_text(svg, encoding="utf-8")


def header(file, kanji, title, width=900):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 64" width="{width}" height="64" role="img" aria-label="{escape(title)}">
  {DEFS}
  <style>.ink{{stroke-dasharray:900;stroke-dashoffset:900;animation:draw 1.8s ease forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}@media (prefers-reduced-motion:reduce){{.ink{{animation:none;stroke-dashoffset:0}}}}</style>
  <g transform="translate(4 9) rotate(-4 21 21)">
    <rect width="42" height="42" rx="6" fill="#c1121f" filter="url(#brush)"/>
    <text x="21" y="31" text-anchor="middle" style="font:700 26px {JP};fill:#f4efe6">{kanji}</text>
  </g>
  <text x="64" y="40" style="font:700 26px {FONT};fill:#8a8378">{escape(title)}</text>
  <path class="ink" filter="url(#brush)" d="M64 54 C300 50 600 54 {width-8} 48" fill="none" stroke="#8a8378" stroke-opacity=".55" stroke-width="2.5" stroke-linecap="round"/>
</svg>
"""
    (OUT / file).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    for c in CARDS:
        card(c)
    header("h-about.svg", "人", "About me")
    header("h-work.svg", "作", "Selected work")
    header("h-stack.svg", "道", "Toolkit")
    print("ok")

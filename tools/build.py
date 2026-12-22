"""Profile README card generator (three candidate themes).

Every visual block is an SVG with its own CSS animations and subset-embedded
fonts, because GitHub README HTML cannot carry CSS or JS.
Usage: uv run --with fonttools --with brotli --with pillow python build.py
"""
import base64, html, io, os, re
from string import Template
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")

# ───────────────────────── content ─────────────────────────
NAME = "KJSMYTNFBD"
ROLE = "Tools · Automation · Desktop Apps"
ABOUT = ["主要使用 Python 與 TypeScript，",
         "開發 Windows 桌面應用、影像辨識、資料處理與 API 自動化工具。"]
TAGS = ["Python · TypeScript · React", "Desktop apps · Computer vision", "Data · APIs · Automation"]
LANGS = [("py", "Python"), ("ts", "TypeScript"), ("js", "JavaScript")]

TECH = [
    ("Desktop Apps", "桌面應用", [("qt", "PySide6"), ("py", "Python"), ("html", "HTML"), ("css", "CSS"), ("windows", "Windows")],
     ["系統匣常駐", "遊戲浮層", "多主題介面"]),
    ("Computer Vision", "影像辨識", [("opencv", "OpenCV"), ("si_onnx", "ONNX"), ("si_numpy", "NumPy")],
     ["RapidOCR", "模糊比對", "螢幕擷取"]),
    ("Data", "資料處理", [("si_pandas", "pandas"), ("si_numpy", "NumPy"), ("si_yaml", "YAML"), ("py", "Python")],
     ["時間序列", "回測", "規則運算"]),
    ("APIs & Automation", "API 串接與自動化", [("flask", "Flask"), ("discord", "Discord"), ("githubactions", "Actions")],
     ["REST API", "排程", "通知"]),
    ("Frontend", "前端", [("ts", "TypeScript"), ("react", "React"), ("js", "JavaScript"), ("si_esbuild", "esbuild")],
     ["元件", "外掛介面", "打包"]),
    ("Tooling", "開發工具", [("git", "Git"), ("si_uv", "uv"), ("vscode", "VS Code"), ("powershell", "PowerShell")],
     ["版本控制", "套件管理", "自動化腳本"]),
]

PROJECTS = [
    dict(key="prism", title="稜鏡 Prism", sub="英雄聯盟「海克斯大亂鬥」輔助程式",
         desc="海克斯參考浮層、隊友近期戰績、Discord 狀態，以及 24 種介面風格。",
         tech=["Python", "PySide6", "OpenCV", "OCR"], status="released", label="已發布 v1.0.0",
         img="prism.jpg", url="https://github.com/KJSMYTNFBD/prism-aram"),
    dict(key="ens", title="Enshrouded 介紹頁", sub="《霧鎖王國》1.0 非官方介紹網站",
         desc="滾動式單頁網站：BOSS 巡禮、可互動技能樹、護甲與區域介紹。",
         tech=["HTML", "CSS", "JavaScript"], status="released", label="已發布",
         img="ens.jpg", url="https://github.com/KJSMYTNFBD/enshrouded-site"),
    dict(key="quant", title="tw-quant", sub="台股 ETF 規則式自動交易",
         desc="依固定規則交易，內建回測、交割與風控檢查，每個交易日自動跑模擬盤。",
         tech=["Python", "pandas", "NumPy"], status="dev", label="開發中", img=None, url=None),
    dict(key="hermes", title="Hermes 桌面外掛", sub="Hermes Agent 桌面擴充套件",
         desc="方案用量與播放器面板、ASCII 海洋背景、Kanban 看板與對話內圖解。",
         tech=["TypeScript", "React"], status="dev", label="開發中", img=None, url=None),
]

# ───────────────────────── fonts ─────────────────────────
FONT_SPECS = {  # key: (file, variable-axis location, css family, weight, style)
    "ntc400": ("NotoSansTC-VF.ttf", {"wght": 400}, "NTC", 400, "normal"),
    "ntc700": ("NotoSansTC-VF.ttf", {"wght": 700}, "NTC", 700, "normal"),
    "sg500": ("SpaceGrotesk.ttf", {"wght": 500}, "SG", 500, "normal"),
    "sg700": ("SpaceGrotesk.ttf", {"wght": 700}, "SG", 700, "normal"),
    "jb400": ("JetBrainsMono.ttf", {"wght": 400}, "JB", 400, "normal"),
    "jb700": ("JetBrainsMono.ttf", {"wght": 700}, "JB", 700, "normal"),
    "is400": ("InstrumentSerif.ttf", None, "IS", 400, "normal"),
    "isi400": ("InstrumentSerif-Italic.ttf", None, "IS", 400, "italic"),
}
FAMILY_KEYS = {"NTC": ["ntc400", "ntc700"], "SG": ["sg500", "sg700"], "JB": ["jb400", "jb700"], "IS": ["is400", "isi400"]}
_font_cache = {}


def font_face(key, chars):
    file, loc, fam, wt, style = FONT_SPECS[key]
    text = "".join(sorted(set(chars)))
    ck = (key, text)
    import hashlib
    cache_p = os.path.join(ROOT, "fonts", "cache", f"{key}_{hashlib.sha1(text.encode()).hexdigest()[:16]}.b64")
    if ck not in _font_cache and os.path.exists(cache_p):
        _font_cache[ck] = open(cache_p).read()
    if ck not in _font_cache:
        font = TTFont(os.path.join(ROOT, "fonts", file))
        opts = subset.Options()
        opts.layout_features = ["kern", "liga", "calt"]
        opts.notdef_outline = True
        opts.hinting = False
        sub = subset.Subsetter(opts)
        sub.populate(text=text + " ")
        sub.subset(font)
        if loc and "fvar" in font:
            font = instancer.instantiateVariableFont(font, loc)
        font.flavor = "woff2"
        buf = io.BytesIO()
        font.save(buf)
        _font_cache[ck] = base64.b64encode(buf.getvalue()).decode()
        os.makedirs(os.path.dirname(cache_p), exist_ok=True)
        open(cache_p, "w").write(_font_cache[ck])
    return (f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:{style};"
            f"src:url(data:font/woff2;base64,{_font_cache[ck]}) format('woff2')}}")


def text_chars(body):
    out = []
    for m in re.finditer(r">([^<>]+)<", body):
        out.append(html.unescape(m.group(1)))
    return "".join(out)


BASE_CSS = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(w, h, body, families, css="", defs=""):
    chars = text_chars(body)
    faces = ""
    if chars.strip():
        for fam in families:
            for k in FAMILY_KEYS[fam]:
                faces += font_face(k, chars)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
            f"<style>{faces}{css}{BASE_CSS}</style><defs>{defs}</defs>{body}</svg>")


# ───────────────────────── helpers ─────────────────────────
def esc(s):
    return html.escape(s, quote=True)


def tw(s, fs, mono=False):
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += fs
        elif ch == " ":
            w += fs * (0.6 if mono else 0.28)
        elif ch in "il.,:;|!'·":
            w += fs * (0.6 if mono else 0.3)
        elif ch.isupper() or ch in "mwMW":
            w += fs * (0.6 if mono else 0.66)
        else:
            w += fs * (0.6 if mono else 0.54)
    return w


_ADV = {}


def measure(s, fam, fs, ls=0.0, bold=False):
    """Text width using the real advance widths of the Latin font (CJK = 1em)."""
    if fam not in _ADV:
        file = {"SG": "SpaceGrotesk.ttf", "JB": "JetBrainsMono.ttf", "IS": "InstrumentSerif.ttf"}.get(fam)
        tab = {}
        if file:
            f = TTFont(os.path.join(ROOT, "fonts", file))
            upm = f["head"].unitsPerEm
            hm = f["hmtx"]
            tab = {cp: hm[g][0] / upm for cp, g in f.getBestCmap().items()}
        _ADV[fam] = tab
    tab = _ADV[fam]
    w = 0.0
    for ch in s:
        cp = ord(ch)
        w += fs if cp > 0x2E80 else tab.get(cp, 0.55) * fs
        w += ls
    return w * (1.04 if bold and fam == "SG" else 1.0)


def wrap2(s, fs, maxw):
    """Two balanced lines, preferring a break after Chinese punctuation near the middle."""
    lines = wrap(s, fs, maxw)
    if len(lines) != 2:
        return lines
    total = tw(s, fs)
    best = None
    for k, ch in enumerate(s):
        if ch in "，、：；":
            a, b = s[:k + 1], s[k + 1:].lstrip()
            if tw(a, fs) <= maxw and tw(b, fs) <= maxw:
                score = abs(tw(a, fs) - total / 2)
                if score < total * 0.22 and (best is None or score < best[0]):
                    best = (score, [a, b])
    if best:
        return best[1]
    w = total / 2
    while w <= maxw:
        l = wrap(s, fs, w)
        if len(l) == 2:
            return l
        w += 8
    return lines


NO_START = "，。、：；！？」』）》"


def wrap(s, fs, maxw, mono=False):
    tokens = re.findall(r"[A-Za-z0-9.\-+/]+|\s|.", s)
    lines, cur = [], ""
    for t in tokens:
        if cur and tw(cur + t, fs, mono) > maxw and t not in NO_START:
            lines.append(cur.rstrip())
            cur = t.lstrip()
        else:
            cur += t
    if cur:
        lines.append(cur)
    return lines


def b64file(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def icon_uri(name):
    s = open(os.path.join(ROOT, "icons", name + ".svg"), encoding="utf-8").read().strip()
    if name.startswith("si_"):
        d = re.search(r'<path d="([^"]+)"', s).group(1)
        s = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
             '<rect width="256" height="256" rx="60" fill="#242938"/>'
             f'<g transform="translate(60,60) scale(5.6667)"><path d="{d}" fill="#ffffff"/></g></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


def img_uri(name, size):
    im = Image.open(os.path.join(ROOT, "assets", name)).convert("RGB")
    im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def T(s, **kw):
    return Template(s).substitute(**kw)


def font(fam, size, weight=400, fill="#fff", extra=""):
    fb = {"SG": "'SG','NTC',sans-serif", "JB": "'JB','NTC',monospace", "IS": "'IS','NTC',serif",
          "NTC": "'NTC',sans-serif"}[fam]
    return f'font-family="{fb}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}'


FADE_CSS = """
.fu{animation:fu .9s cubic-bezier(.2,.7,.2,1) both}
@keyframes fu{from{opacity:0;transform:translateY(14px)}}
.d1{animation-delay:.1s}.d2{animation-delay:.25s}.d3{animation-delay:.4s}.d4{animation-delay:.55s}.d5{animation-delay:.7s}.d6{animation-delay:.85s}
.t1,.t2,.t3{animation:cyc 9s infinite both}.t2,.t3{opacity:0}.t2{animation-delay:3s}.t3{animation-delay:6s}
@keyframes cyc{0%{opacity:0;transform:translateY(8px)}5%,30%{opacity:1;transform:none}35%,100%{opacity:0;transform:translateY(-8px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes ring{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.4);opacity:0}}
"""


def icon_row(icons, x, y, size, gap, label_style, label_dy):
    out = ""
    for j, (ic, lab) in enumerate(icons):
        cx = x + j * (size + gap)
        out += (f'<g class="ic" style="animation-delay:{0.15 * j:.2f}s">'
                f'<image href="{icon_uri(ic)}" x="{cx}" y="{y}" width="{size}" height="{size}"/>'
                f'<text x="{cx + size / 2}" y="{y + size + label_dy}" text-anchor="middle" {label_style}>{esc(lab)}</text></g>')
    return out


# ═════════════════════════ THEME A · AURORA ═════════════════════════
A = dict(bg="#0A0B1E", panel="#11122A", ink="#EEEDFF", muted="#9C99BD", line="#2A2B4A",
         acc=["#A78BFA", "#22D3EE", "#F0ABFC", "#818CF8", "#2DD4BF", "#C084FC"],
         ok="#34D399", dev="#FBBF24")


def a_hero():
    w, h = 1000, 420
    orbit_icons = ""
    for j, (ic, _) in enumerate(LANGS):
        import math
        ang = math.radians(-90 + j * 120)
        cx, cy = 790 + 130 * math.cos(ang), 210 + 130 * math.sin(ang)
        orbit_icons += f'<g class="cr"><image href="{icon_uri(ic)}" x="{cx - 26:.1f}" y="{cy - 26:.1f}" width="52" height="52"/></g>'
    about = "".join(f'<text x="64" y="{288 + i * 34}" {font("NTC", 20, 400, "#E4E2F7")} class="fu d{4 + i}">{esc(l)}</text>'
                    for i, l in enumerate(ABOUT))
    tags = "".join(f'<text x="64" y="378" {font("JB", 15, 400, "#C4B5FD")} class="t{i + 1}">{esc(t)}</text>'
                   for i, t in enumerate(TAGS))
    defs = """
<clipPath id="r"><rect width="1000" height="420" rx="28"/></clipPath>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .06 0"/></filter>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A78BFA" stop-opacity=".8"/>
<stop offset=".5" stop-color="#ffffff" stop-opacity=".08"/><stop offset="1" stop-color="#22D3EE" stop-opacity=".8"/></linearGradient>
<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="0">
<stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#ffffff"/><stop offset=".45" stop-color="#C4B5FD"/>
<stop offset=".55" stop-color="#67E8F9"/><stop offset=".65" stop-color="#ffffff"/><stop offset="1" stop-color="#ffffff"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-560 0;620 0" dur="5s" repeatCount="indefinite"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#fff"/></pattern>
<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="#A78BFA"/><stop offset="1" stop-color="#22D3EE"/></linearGradient>
"""
    css = FADE_CSS + """
.b1{animation:dr1 16s ease-in-out infinite alternate}.b2{animation:dr2 19s ease-in-out infinite alternate}.b3{animation:dr3 13s ease-in-out infinite alternate}
@keyframes dr1{to{transform:translate(160px,70px)}}@keyframes dr2{to{transform:translate(-180px,-50px)}}@keyframes dr3{to{transform:translate(-90px,110px)}}
.orb{transform-origin:790px 210px;animation:spin 48s linear infinite}
.cr{transform-box:fill-box;transform-origin:center;animation:spin 48s linear infinite reverse}
.o2{transform-origin:790px 210px;animation:spin 80s linear infinite reverse}
.dot{animation:pulse 2.4s ease-in-out infinite}
"""
    body = f"""
<g clip-path="url(#r)">
<rect width="1000" height="420" fill="{A['bg']}"/>
<g filter="url(#blur)"><circle class="b1" cx="180" cy="60" r="190" fill="#7C3AED" opacity=".55"/>
<circle class="b2" cx="840" cy="360" r="210" fill="#06B6D4" opacity=".42"/><circle class="b3" cx="620" cy="40" r="150" fill="#D946EF" opacity=".32"/></g>
<rect width="1000" height="420" fill="url(#dots)" opacity=".06"/>
<rect width="1000" height="420" filter="url(#grain)"/>
<g class="o2"><circle cx="790" cy="210" r="175" stroke="#fff" stroke-opacity=".07" stroke-dasharray="2 10"/></g>
<circle cx="790" cy="210" r="130" stroke="#fff" stroke-opacity=".10"/>
<circle cx="790" cy="210" r="78" stroke="#fff" stroke-opacity=".06"/>
<circle cx="790" cy="210" r="44" fill="#fff" fill-opacity=".04" stroke="#C4B5FD" stroke-opacity=".35"/>
<text x="790" y="217" text-anchor="middle" {font("JB", 18, 700, "#E9E5FF")}>&lt;/&gt;</text>
<g class="orb">{orbit_icons}</g>
<text x="64" y="96" {font("JB", 14, 400, "#A5B4FC", 'letter-spacing="4"')} class="fu d1">HELLO, I'M</text>
<text x="60" y="172" {font("SG", 76, 700, "url(#ng)", 'letter-spacing="-1"')} class="fu d2">{NAME}</text>
<text x="64" y="214" {font("JB", 17, 400, "#C7D2FE")} class="fu d3">{esc(ROLE)}</text>
<rect x="64" y="236" width="64" height="3" rx="1.5" fill="url(#ln)" class="fu d3"/>
{about}
<circle cx="70" cy="373" r="4" fill="{A['ok']}" class="dot"/>
<g transform="translate(16 0)">{tags}</g>
</g>
<rect x=".5" y=".5" width="999" height="419" rx="27.5" stroke="url(#bd)"/>
"""
    return svg(w, h, body, ["SG", "JB", "NTC"], css, defs)


def a_header(idx, en, zh):
    w, h = 1000, 96
    x2 = 44 + measure(en, "SG", 32, bold=True) + 14
    lx = x2 + tw(zh, 16) + 24
    css = """
.ink{fill:#F1F0FF}.mut{fill:#9C99BD}
@media (prefers-color-scheme: light){.ink{fill:#1B1A33}.mut{fill:#5B5878}}
.sweep{animation:sw 4s cubic-bezier(.6,0,.4,1) infinite}
@keyframes sw{from{stroke-dashoffset:%d}to{stroke-dashoffset:0}}
""" % int(1000 - lx + 160)
    defs = """<linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="#A78BFA"/><stop offset="1" stop-color="#22D3EE"/></linearGradient>"""
    body = f"""
<text x="6" y="60" {font("JB", 14, 700, "url(#lg)")}>{idx}</text>
<text x="44" y="62" {font("SG", 32, 700, "#fff")} class="ink">{esc(en)}</text>
<text x="{x2:.0f}" y="61" {font("NTC", 16, 400, "#999")} class="mut">{esc(zh)}</text>
<line x1="{lx:.0f}" y1="54" x2="994" y2="54" stroke="#8884B0" stroke-opacity=".3"/>
<line x1="{lx:.0f}" y1="54" x2="994" y2="54" stroke="url(#lg)" stroke-width="2" stroke-linecap="round"
 stroke-dasharray="140 {int(1000 - lx + 20)}" class="sweep"/>
<circle cx="994" cy="54" r="3" fill="#22D3EE"/>
"""
    return svg(w, h, body, ["SG", "JB", "NTC"], css, defs)


def a_tech(i, cat):
    en, zh, icons, kws = cat
    w, h = 490, 236
    c = A["acc"][i % 6]
    defs = f"""
<clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".7"/>
<stop offset=".6" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity=".12"/></linearGradient>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
"""
    css = FADE_CSS + f"""
.glow{{animation:gl 6s ease-in-out {i * .7:.1f}s infinite alternate}}@keyframes gl{{from{{opacity:.25}}to{{opacity:.6}}}}
.shine{{animation:sh 7s ease-in-out {i * .9:.1f}s infinite}}@keyframes sh{{0%{{transform:translateX(-300px)}}35%,100%{{transform:translateX(700px)}}}}
.ic{{animation:fu .8s cubic-bezier(.2,.7,.2,1) both}}
"""
    body = f"""
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="{A['panel']}"/>
<circle cx="{w - 40}" cy="20" r="90" fill="{c}" filter="url(#bl)" class="glow"/>
<rect x="0" y="0" width="160" height="{h}" fill="url(#sh)" transform="skewX(-20)" class="shine"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" stroke="url(#bd)"/>
<text x="28" y="44" {font("JB", 13, 700, c)}>{i + 1:02d}</text>
<text x="56" y="45" {font("SG", 23, 700, A['ink'])}>{esc(en)}</text>
<text x="{56 + measure(en, "SG", 23, bold=True) + 12:.0f}" y="45" {font("NTC", 15, 400, A['muted'])}>{esc(zh)}</text>
{icon_row(icons, 28, 74, 50, 22, font("JB", 11, 400, A['muted']), 20)}
<line x1="28" y1="176" x2="{w - 28}" y2="176" stroke="#fff" stroke-opacity=".07"/>
<text x="28" y="206" {font("NTC", 14, 400, "#C9C6E6")}>{esc("  ·  ".join(kws))}</text>
"""
    return svg(w, h, body, ["SG", "JB", "NTC"], css, defs)


def status_pill(p, x_right, y, fam, ok, dev, bg="#ffffff10", ink="#fff"):
    color = ok if p["status"] == "released" else dev
    lw = tw(p["label"], 13) + 40
    x = x_right - lw
    return f"""<g>
<rect x="{x:.0f}" y="{y}" width="{lw:.0f}" height="28" rx="14" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".45"/>
<circle cx="{x + 16:.0f}" cy="{y + 14}" r="4" fill="{color}"/>
<circle cx="{x + 16:.0f}" cy="{y + 14}" r="4" fill="{color}" class="ring" style="transform-origin:{x + 16:.0f}px {y + 14}px"/>
<text x="{x + 28:.0f}" y="{y + 19}" {font(fam, 13, 700, color)}>{esc(p['label'])}</text></g>"""


def art(p, t, x, y, w, h, style):
    """Illustration for projects without a UI screenshot."""
    c1, c2 = t["acc"][0], t["acc"][1]
    if p["key"] == "quant":
        import random
        random.seed(7)
        pts, v = [], 0.55
        for k in range(29):
            v = min(.9, max(.15, v + random.uniform(-.09, .11)))
            pts.append((x + 20 + k * (w - 40) / 28, y + h - 30 - v * (h - 70)))
        path = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        area = path + f" L{pts[-1][0]:.1f} {y + h - 30} L{pts[0][0]:.1f} {y + h - 30} Z"
        candles = ""
        for k in range(0, 28, 2):
            a, b = pts[k]
            up = pts[k + 1][1] < b
            col = t["ok"] if up else "#F87171"
            candles += f'<rect x="{a - 3:.1f}" y="{min(b, pts[k + 1][1]):.1f}" width="6" height="{abs(pts[k + 1][1] - b) + 4:.1f}" rx="1.5" fill="{col}" opacity=".35"/>'
        grid = "".join(f'<line x1="{x + 20}" y1="{y + 40 + g * (h - 70) / 4:.0f}" x2="{x + w - 20}" y2="{y + 40 + g * (h - 70) / 4:.0f}" stroke="#fff" stroke-opacity=".06"/>' for g in range(5))
        L = 1400
        return f"""
<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}" stop-opacity=".35"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></linearGradient></defs>
{grid}{candles}
<path d="{area}" fill="url(#ar)" class="area"/>
<path d="{path}" stroke="{c2}" stroke-width="2.5" stroke-linejoin="round" stroke-dasharray="{L}" class="draw"/>
<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="5" fill="{c2}" class="dot"/>
<text x="{x + 22}" y="{y + 28}" {font(style, 11, 700, t['muted'], 'letter-spacing="2"')}>BACKTEST · EQUITY CURVE</text>
<style>.draw{{animation:dw 6s ease-in-out infinite}}@keyframes dw{{0%{{stroke-dashoffset:{L}}}55%,100%{{stroke-dashoffset:0}}}}
.area{{animation:ap 6s ease-in-out infinite}}@keyframes ap{{0%,30%{{opacity:0}}60%,100%{{opacity:1}}}}
.dot{{animation:pulse 1.6s infinite}}</style>"""
    # hermes: plugin panel illustration
    bars = "".join(f'<rect x="{x + 250 + k * 12}" y="{y + 120}" width="7" height="40" rx="3" fill="{c1}" class="eq" style="animation-delay:{k * .13:.2f}s;transform-origin:{x + 253 + k * 12}px {y + 160}px"/>' for k in range(10))
    waves = "".join(f'<text x="{x + 24}" y="{y + h - 52 + k * 16}" {font("JB", 12, 400, c2)} opacity="{.35 + .2 * k:.2f}" class="wv" style="animation-delay:{k * .4:.1f}s">{"~ " * 15}</text>' for k in range(3))
    return f"""
<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="12" fill="#ffffff" fill-opacity=".03" stroke="#fff" stroke-opacity=".08"/>
<circle cx="{x + 34}" cy="{y + 34}" r="4" fill="#F87171"/><circle cx="{x + 48}" cy="{y + 34}" r="4" fill="#FBBF24"/><circle cx="{x + 62}" cy="{y + 34}" r="4" fill="#34D399"/>
<text x="{x + 24}" y="{y + 70}" {font(style, 11, 700, t['muted'], 'letter-spacing="2"')}>PLAN USAGE</text>
<circle cx="{x + 90}" cy="{y + 130}" r="38" stroke="#fff" stroke-opacity=".08" stroke-width="10"/>
<circle cx="{x + 90}" cy="{y + 130}" r="38" stroke="{c1}" stroke-width="10" stroke-linecap="round" stroke-dasharray="239" class="gauge" transform="rotate(-90 {x + 90} {y + 130})"/>
<text x="{x + 90}" y="{y + 136}" text-anchor="middle" {font(style, 16, 700, t['ink'])}>72%</text>
<text x="{x + 250}" y="{y + 70}" {font(style, 11, 700, t['muted'], 'letter-spacing="2"')}>NOW PLAYING</text>
<rect x="{x + 250}" y="{y + 84}" width="120" height="6" rx="3" fill="#fff" fill-opacity=".12"/><rect x="{x + 250}" y="{y + 98}" width="80" height="6" rx="3" fill="#fff" fill-opacity=".07"/>
{bars}{waves}
<style>.eq{{animation:eq 1.1s ease-in-out infinite alternate}}@keyframes eq{{from{{transform:scaleY(.2)}}to{{transform:scaleY(1)}}}}
.gauge{{animation:gg 5s ease-in-out infinite alternate}}@keyframes gg{{from{{stroke-dashoffset:239}}to{{stroke-dashoffset:67}}}}
.wv{{animation:wv 3s ease-in-out infinite alternate}}@keyframes wv{{to{{transform:translateX(14px)}}}}</style>"""


def project_layout(p, i, t, frame, fams, title_fam, mono_fam, title_size=30, extra_css="", img_round=16, number=None):
    w, h = 1000, 280
    ix, iy, iw, ih = 24, 24, 420, 232
    if p["img"]:
        media = f"""<clipPath id="im"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="{img_round}"/></clipPath>
<g clip-path="url(#im)"><image href="{img_uri(p['img'], (840, 464))}" x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice"/>
<rect x="{ix}" y="{iy}" width="140" height="{ih}" fill="url(#shn)" transform="skewX(-18)" class="shine"/></g>
<rect x="{ix + .5}" y="{iy + .5}" width="{iw - 1}" height="{ih - 1}" rx="{img_round}" stroke="#fff" stroke-opacity=".12"/>"""
    else:
        media = f"""<clipPath id="im"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="{img_round}"/></clipPath>
<g clip-path="url(#im)"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#000" fill-opacity=".25"/>{art(p, t, ix, iy, iw, ih, mono_fam)}</g>
<rect x="{ix + .5}" y="{iy + .5}" width="{iw - 1}" height="{ih - 1}" rx="{img_round}" stroke="#fff" stroke-opacity=".10"/>"""
    tx = 476
    num = number or f"{i + 1:02d}"
    lines = wrap2(p["desc"], 16, 480)
    ty = 62 + title_size + 10
    dy = ty + 60
    desc = "".join(f'<text x="{tx}" y="{dy + k * 25}" {font("NTC", 16, 400, t["desc"])}>{esc(l)}</text>' for k, l in enumerate(lines[:2]))
    chips, cx = "", tx
    for tech in p["tech"]:
        cw = measure(tech, "JB", 12) + 22
        chips += (f'<rect x="{cx:.0f}" y="222" width="{cw:.0f}" height="26" rx="{t.get("chip_r", 13)}" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".12"/>'
                  f'<text x="{cx + 11:.0f}" y="239" {font("JB", 12, 400, t["chip"])}>{esc(tech)}</text>')
        cx += cw + 8
    link = ""
    if p["url"]:
        link = f'<text x="976" y="242" text-anchor="end" {font(mono_fam, 13, 700, t["acc"][1])} class="arrow">View repo →</text>'
    body = f"""{frame}
{media}
<text x="{tx}" y="62" {font(mono_fam, 12, 700, t['acc'][i % 2], 'letter-spacing="3"')}>{num} / {"RELEASED" if p['status'] == 'released' else "IN DEVELOPMENT"}</text>
<text x="{tx}" y="{ty}" {font(title_fam, title_size, 700 if title_fam != 'IS' else 400, t['ink'])}>{esc(p['title'])}</text>
<text x="{tx}" y="{ty + 28}" {font("NTC", 15, 500, t['muted'])}>{esc(p['sub'])}</text>
{desc}
{chips}{link}
{status_pill(p, 976, 40, "NTC", t['ok'], t['dev'])}
"""
    css = FADE_CSS + """
.shine{animation:shn 6s ease-in-out infinite}@keyframes shn{0%{transform:translateX(-260px)}40%,100%{transform:translateX(760px)}}
.ring{animation:ring 2s ease-out infinite}
.arrow{animation:ar 2.4s ease-in-out infinite}@keyframes ar{0%,100%{transform:none}50%{transform:translateX(4px)}}
""" + extra_css
    defs = """<linearGradient id="shn" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>"""
    return svg(w, h, body, fams, css, defs)


def a_project(i, p):
    t = dict(A, desc="#D6D4EE", chip="#C7C4E8")
    c = A["acc"][i % 2]
    frame = f"""
<defs><clipPath id="cf"><rect width="1000" height="280" rx="24"/></clipPath>
<filter id="pb" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
<linearGradient id="pbd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".7"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="{A['acc'][1 - i % 2]}" stop-opacity=".5"/></linearGradient></defs>
<g clip-path="url(#cf)"><rect width="1000" height="280" fill="{A['panel']}"/>
<circle cx="980" cy="280" r="160" fill="{c}" opacity=".28" filter="url(#pb)" class="glow"/></g>
<rect x=".5" y=".5" width="999" height="279" rx="23.5" stroke="url(#pbd)"/>"""
    css = ".glow{animation:gl 7s ease-in-out infinite alternate}@keyframes gl{from{opacity:.15}to{opacity:.4}}"
    return project_layout(p, i, t, frame, ["SG", "JB", "NTC"], "SG", "JB", extra_css=css)


def a_footer():
    defs = """<clipPath id="r"><rect width="1000" height="120" rx="28"/></clipPath>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>"""
    css = FADE_CSS + """.b1{animation:f1 10s ease-in-out infinite alternate}.b2{animation:f2 12s ease-in-out infinite alternate}
@keyframes f1{to{transform:translateX(300px)}}@keyframes f2{to{transform:translateX(-320px)}}"""
    body = f"""<g clip-path="url(#r)"><rect width="1000" height="120" fill="{A['bg']}"/>
<g filter="url(#blur)"><ellipse class="b1" cx="250" cy="130" rx="260" ry="60" fill="#7C3AED" opacity=".6"/>
<ellipse class="b2" cx="760" cy="130" rx="280" ry="60" fill="#06B6D4" opacity=".5"/></g></g>
<text x="500" y="58" text-anchor="middle" {font("SG", 20, 700, "#EEEDFF", 'letter-spacing="1"')}>Thanks for stopping by.</text>
<text x="500" y="84" text-anchor="middle" {font("JB", 12, 400, "#A5A3C8", 'letter-spacing="3"')}>PYTHON · TYPESCRIPT · WINDOWS</text>
<rect x=".5" y=".5" width="999" height="119" rx="27.5" stroke="#fff" stroke-opacity=".08"/>"""
    return svg(1000, 120, body, ["SG", "JB"], css, defs)


# ═════════════════════════ THEME B · NEON GRID ═════════════════════════
B = dict(bg="#06040E", panel="#0B0817", ink="#E8FBFF", muted="#7D8BA8", line="#1E1A33",
         acc=["#00F0FF", "#FF2BD6", "#FFE600", "#00F0FF", "#FF2BD6", "#FFE600"],
         ok="#39FF88", dev="#FFB020", chip_r=3)


def neon_defs():
    return """<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="glow2" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="2" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".35"/></pattern>"""


def b_hero():
    w, h = 1000, 440
    # perspective grid floor
    horizon = 300
    vlines = "".join(f'<line x1="{500 + (k - 10) * 18}" y1="{horizon}" x2="{500 + (k - 10) * 160}" y2="{h}" stroke="#FF2BD6" stroke-opacity=".55"/>' for k in range(21))
    hl = "".join(f'<line x1="0" y1="{horizon + 6 * (1.55 ** k):.1f}" x2="1000" y2="{horizon + 6 * (1.55 ** k):.1f}" stroke="#FF2BD6" stroke-opacity=".6" class="hl" style="animation-delay:-{k * .25:.2f}s"/>' for k in range(7))
    about = "".join(f'<text x="72" y="{226 + i * 30}" {font("NTC", 18, 400, "#CFEFFF")} class="fu d{4 + i}">{esc(l)}</text>' for i, l in enumerate(ABOUT))
    tags = "".join(f'<text x="96" y="122" {font("JB", 15, 400, "#FFE600")} class="t{i + 1}">{esc(t)}</text>' for i, t in enumerate(TAGS))
    corners = ""
    for (x, y, dx, dy) in [(16, 16, 1, 1), (984, 16, -1, 1), (16, 424, 1, -1), (984, 424, -1, -1)]:
        corners += f'<path d="M{x} {y + dy * 26} V{y} H{x + dx * 26}" stroke="#00F0FF" stroke-width="2" filter="url(#glow2)"/>'
    defs = neon_defs() + f"""
<clipPath id="r"><rect width="{w}" height="{h}" rx="6"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06040E"/><stop offset=".68" stop-color="#1A0630"/><stop offset=".69" stop-color="#06040E"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06040E" stop-opacity="1"/><stop offset=".35" stop-color="#06040E" stop-opacity="0"/></linearGradient>
<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE600"/><stop offset="1" stop-color="#FF2BD6"/></linearGradient>
<clipPath id="sunc"><circle cx="800" cy="250" r="96"/></clipPath>
<mask id="sunm"><rect width="1000" height="440" fill="#fff"/>{''.join(f'<rect x="680" y="{250 + k * 13}" width="240" height="{2 + k * 1.3:.1f}" fill="#000"/>' for k in range(1, 8))}</mask>"""
    css = FADE_CSS + f"""
.hl{{animation:hl 2s linear infinite}}
@keyframes hl{{from{{transform:translateY(0)}}to{{transform:translateY(0)}}}}
.floor{{animation:fl 1.4s linear infinite}}@keyframes fl{{from{{transform:translateY(0)}}to{{transform:translateY(24px)}}}}
.type{{animation:ty 2.2s steps(12) .3s both}}@keyframes ty{{from{{width:0}}to{{width:150px}}}}
.cur{{animation:pulse 1s steps(1) infinite}}
.gl1{{animation:g1 5s steps(1) infinite}}.gl2{{animation:g2 5s steps(1) infinite}}
@keyframes g1{{0%,91%,100%{{transform:none;opacity:0}}92%{{transform:translate(-5px,2px);opacity:.9}}94%{{transform:translate(4px,-2px);opacity:.9}}96%{{transform:translate(-2px,0);opacity:.7}}}}
@keyframes g2{{0%,91%,100%{{transform:none;opacity:0}}92%{{transform:translate(5px,-2px);opacity:.9}}94%{{transform:translate(-4px,2px);opacity:.9}}96%{{transform:translate(2px,1px);opacity:.7}}}}
.scanbar{{animation:sb 6s linear infinite}}@keyframes sb{{from{{transform:translateY(-60px)}}to{{transform:translateY(460px)}}}}
.sunb{{animation:pulse 4s ease-in-out infinite}}
"""
    floor_lines = "".join(f'<line x1="0" y1="{horizon + y}" x2="1000" y2="{horizon + y}" stroke="#FF2BD6" stroke-opacity="{min(.8, .15 + y / 160):.2f}"/>' for y in range(0, 168, 24))
    body = f"""
<g clip-path="url(#r)">
<rect width="{w}" height="{h}" fill="url(#sky)"/>
<g mask="url(#sunm)"><circle cx="800" cy="250" r="96" fill="url(#sun)" opacity=".9" class="sunb"/></g>
<rect x="0" y="{horizon}" width="1000" height="{h - horizon}" fill="#06040E"/>
<svg x="0" y="{horizon}" width="1000" height="{h - horizon}" overflow="hidden"><g transform="translate(0 {-horizon})">{vlines}
<g class="floor">{floor_lines}</g></g></svg>
<rect x="0" y="{horizon}" width="1000" height="80" fill="url(#fade)"/>
<line x1="0" y1="{horizon}" x2="1000" y2="{horizon}" stroke="#FF2BD6" stroke-width="2" filter="url(#glow)"/>
<text x="72" y="84" {font("JB", 16, 400, "#39FF88")} class="fu d1">❯</text>
<svg x="92" y="64" width="150" height="30" class="type" overflow="hidden"><text x="0" y="20" {font("JB", 16, 400, "#39FF88")}>whoami</text></svg>
<rect x="160" y="70" width="9" height="18" fill="#39FF88" class="cur"/>
<text x="72" y="122" {font("JB", 15, 400, "#FFE600")}>//</text>{tags}
<g class="fu d2">
<text x="68" y="190" {font("JB", 62, 700, "#FF2BD6")} class="gl1" opacity="0">{NAME}</text>
<text x="68" y="190" {font("JB", 62, 700, "#00F0FF")} class="gl2" opacity="0">{NAME}</text>
<text x="68" y="190" {font("JB", 62, 700, "#E8FBFF")} filter="url(#glow2)">{NAME}</text></g>
{about}
<text x="72" y="{horizon - 6}" {font("JB", 13, 700, "#00F0FF", 'letter-spacing="3"')} class="fu d6" filter="url(#glow2)">{esc(ROLE.upper())}</text>
<rect width="1000" height="440" fill="url(#scan)" opacity=".5"/>
<rect x="0" y="0" width="1000" height="50" fill="#00F0FF" opacity=".04" class="scanbar"/>
</g>
{corners}
<rect x=".5" y=".5" width="999" height="439" rx="6" stroke="#00F0FF" stroke-opacity=".25"/>
"""
    return svg(w, h, body, ["JB", "NTC"], css, defs)


def b_header(idx, en, zh):
    tag = en.upper().replace(" ", "_").replace("&", "+")
    x2 = 8 + measure(f"[{idx}] {tag}", "JB", 24) + 18
    lx = x2 + 4 + measure("// ", "JB", 15) + tw(zh, 15) + 20
    css = f""".ink{{fill:#E8FBFF}}.mut{{fill:#7D8BA8}}
@media (prefers-color-scheme: light){{.ink{{fill:#0B0817}}.mut{{fill:#5A6680}}}}
.run{{animation:run 3.2s linear infinite}}@keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX({994 - lx - 60:.0f}px)}}}}
.blink{{animation:pulse 1s steps(1) infinite}}"""
    body = f"""
<text x="8" y="58" {font("JB", 24, 700, "#00F0FF")} filter="url(#glow2)">[{idx}]</text>
<text x="{8 + measure(f'[{idx}] ', 'JB', 24):.0f}" y="58" {font("JB", 24, 700, "#fff")} class="ink">{tag}</text>
<rect x="{x2 - 12:.0f}" y="40" width="10" height="20" fill="#FF2BD6" class="blink"/>
<text x="{x2 + 4:.0f}" y="57" {font("JB", 15, 400, "#888")} class="mut">// {esc(zh)}</text>
<line x1="{lx:.0f}" y1="51" x2="994" y2="51" stroke="#00F0FF" stroke-opacity=".25" stroke-dasharray="6 6"/>
<rect x="{lx:.0f}" y="49" width="60" height="4" fill="#00F0FF" filter="url(#glow2)" class="run"/>
"""
    return svg(1000, 90, body, ["JB", "NTC"], css, neon_defs())


def notch_path(w, h, n=18):
    return f"M{n} 0 H{w} V{h - n} L{w - n} {h} H0 V{n} Z"


def b_tech(i, cat):
    en, zh, icons, kws = cat
    w, h = 490, 236
    c = B["acc"][i % 3]
    d = notch_path(w - 2, h - 2)
    css = FADE_CSS + f"""
.ic{{animation:fu .8s cubic-bezier(.2,.7,.2,1) both}}
.scan{{animation:sc 5s linear {i * .6:.1f}s infinite}}@keyframes sc{{from{{transform:translateY(-40px)}}to{{transform:translateY(260px)}}}}
.edge{{animation:pulse 3s ease-in-out {i * .4:.1f}s infinite}}"""
    body = f"""
<clipPath id="nc"><path d="{d}" transform="translate(1 1)"/></clipPath>
<g clip-path="url(#nc)"><rect width="{w}" height="{h}" fill="{B['panel']}"/>
<rect width="{w}" height="{h}" fill="url(#scan)" opacity=".5"/>
<rect x="0" y="0" width="{w}" height="30" fill="{c}" opacity=".06" class="scan"/></g>
<path d="{d}" transform="translate(1 1)" stroke="{c}" stroke-opacity=".55" filter="url(#glow2)"/>
<path d="M1 40 V19 L19 1 H60" stroke="{c}" stroke-width="3" class="edge" filter="url(#glow2)"/>
<text x="28" y="42" {font("JB", 11, 700, c, 'letter-spacing="2"')}>MODULE_{i + 1:02d}</text>
<text x="{w - 26}" y="42" text-anchor="end" {font("NTC", 14, 400, B['muted'])}>{esc(zh)}</text>
<text x="28" y="72" {font("JB", 21, 700, B['ink'])}>{esc(en)}</text>
{icon_row(icons, 28, 90, 46, 24, font("JB", 10, 400, B['muted']), 18)}
<text x="28" y="208" {font("JB", 13, 400, c)}>&gt;</text>
<text x="44" y="208" {font("NTC", 14, 400, "#BFD9E6")}>{esc("  /  ".join(kws))}</text>
"""
    return svg(w, h, body, ["JB", "NTC"], css, neon_defs())


def b_project(i, p):
    t = dict(B, desc="#BFD9E6", chip="#9FE8F0")
    c = B["acc"][i % 2]
    d = notch_path(998, 278, 22)
    frame = f"""
<clipPath id="nc"><path d="{d}" transform="translate(1 1)"/></clipPath>
<g clip-path="url(#nc)"><rect width="1000" height="280" fill="{B['panel']}"/><rect width="1000" height="280" fill="url(#scan)" opacity=".5"/>
<rect x="0" y="0" width="1000" height="40" fill="{c}" opacity=".05" class="scan"/></g>
<path d="{d}" transform="translate(1 1)" stroke="{c}" stroke-opacity=".5" filter="url(#glow2)"/>
<path d="M1 50 V23 L23 1 H90" stroke="{c}" stroke-width="3" filter="url(#glow2)"/>
<path d="M999 230 V257 L977 279 H910" stroke="{c}" stroke-width="3" filter="url(#glow2)"/>"""
    css = """.scan{animation:sc 6s linear infinite}@keyframes sc{from{transform:translateY(-40px)}to{transform:translateY(300px)}}"""
    s = project_layout(p, i, t, frame, ["JB", "NTC"], "JB", "JB", title_size=28, extra_css=css, img_round=2)
    return s.replace("<defs>", "<defs>" + neon_defs(), 1)


def b_footer():
    vl = "".join(f'<line x1="{500 + (k - 10) * 30}" y1="0" x2="{500 + (k - 10) * 120}" y2="110" stroke="#FF2BD6" stroke-opacity=".4"/>' for k in range(21))
    hl = "".join(f'<line x1="0" y1="{y}" x2="1000" y2="{y}" stroke="#FF2BD6" stroke-opacity="{.2 + y / 200:.2f}"/>' for y in range(0, 130, 22))
    css = ".floor{animation:fl 1.4s linear infinite}@keyframes fl{to{transform:translateY(22px)}}.cur{animation:pulse 1s steps(1) infinite}"
    body = f"""<clipPath id="r"><rect width="1000" height="110" rx="6"/></clipPath>
<g clip-path="url(#r)"><rect width="1000" height="110" fill="#06040E"/>{vl}<g class="floor">{hl}</g>
<rect width="1000" height="110" fill="#06040E" opacity=".55"/></g>
<text x="500" y="62" text-anchor="middle" {font("JB", 16, 700, "#E8FBFF", 'letter-spacing="4"')} filter="url(#glow2)">END_OF_TRANSMISSION</text>
<rect x="{500 + measure("END_OF_TRANSMISSION", "JB", 16, 4) / 2 + 4:.0f}" y="48" width="10" height="18" fill="#00F0FF" class="cur"/>
<rect x=".5" y=".5" width="999" height="109" rx="6" stroke="#00F0FF" stroke-opacity=".25"/>"""
    return svg(1000, 110, body, ["JB"], css, neon_defs())


# ═════════════════════════ THEME C · PRISM EDITORIAL ═════════════════════════
C = dict(bg="#0D0D10", panel="#121216", ink="#F3EFE6", muted="#8F8A80", line="#2A2A30",
         acc=["#FFB86B", "#7DD3FC", "#F9A8D4", "#A7F3D0", "#C4B5FD", "#FDE68A"],
         ok="#86EFAC", dev="#FCD34D", chip_r=2)
SPEC = ["#FF5F6D", "#FFB86B", "#FDE68A", "#86EFAC", "#7DD3FC", "#A78BFA"]


def spectrum_grad(id_, x1=0, x2=1, animate=False, units=""):
    stops = "".join(f'<stop offset="{k / (len(SPEC) - 1):.2f}" stop-color="{c}"/>' for k, c in enumerate(SPEC))
    anim = '<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="6s" repeatCount="indefinite"/>' if animate else ""
    return f'<linearGradient id="{id_}" x1="{x1}" x2="{x2}" spreadMethod="reflect"{units}>{stops}{anim}</linearGradient>'


def c_hero():
    w, h = 1000, 400
    px, py = 760, 220  # prism centre
    tri = f"M{px} {py - 92} L{px + 80} {py + 48} L{px - 80} {py + 48} Z"
    rays = ""
    for k, col in enumerate(SPEC):
        y2 = 160 + k * 38
        rays += (f'<path d="M{px + 30} {py - 8 + k * 6} L1000 {y2}" stroke="{col}" stroke-width="{7 - k * .4:.1f}" stroke-opacity=".85" '
                 f'class="ray" style="animation-delay:{k * .25:.2f}s" filter="url(#soft)"/>')
    about = "".join(f'<text x="64" y="{304 + i * 32}" {font("NTC", 18, 400, "#D9D4CA")} class="fu d{4 + i}">{esc(l)}</text>' for i, l in enumerate(ABOUT))
    tags = "".join(f'<text x="64" y="104" {font("SG", 14, 500, "#8F8A80", 'letter-spacing="3"')} class="t{i + 1}">{esc(t.upper())}</text>' for i, t in enumerate(TAGS))
    defs = f"""<clipPath id="r"><rect width="{w}" height="{h}" rx="4"/></clipPath>
<filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
{spectrum_grad("sp", animate=True)}
<linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".95"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient>"""
    css = FADE_CSS + """
.ray{animation:rf 3.6s ease-in-out infinite}@keyframes rf{0%,100%{stroke-opacity:.35}50%{stroke-opacity:.95}}
.beam{animation:bm 3.6s ease-in-out infinite}@keyframes bm{0%,100%{opacity:.55}50%{opacity:1}}
.haze{animation:hz 7s ease-in-out infinite alternate}@keyframes hz{from{opacity:.25}to{opacity:.55}}
.uline{animation:ul 1.4s cubic-bezier(.7,0,.2,1) .6s both}@keyframes ul{from{transform:scaleX(0)}}
.pr{animation:fl 6s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-8px)}}"""
    body = f"""
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{C['bg']}"/>
<g class="haze" filter="url(#haze)">{''.join(f'<circle cx="{940}" cy="{170 + k * 40}" r="40" fill="{c}" opacity=".5"/>' for k, c in enumerate(SPEC))}</g>
<path d="M440 {py + 6} L{px - 30} {py - 8}" stroke="url(#beam)" stroke-width="3" class="beam"/>
{rays}
<g class="pr"><path d="{tri}" fill="url(#glass)" stroke="#F3EFE6" stroke-opacity=".75" stroke-width="1.5"/>
<path d="M{px} {py - 92} L{px + 20} {py + 48}" stroke="#fff" stroke-opacity=".18"/></g>
<line x1="64" y1="64" x2="936" y2="64" stroke="#fff" stroke-opacity=".08"/>
<text x="64" y="50" {font("SG", 12, 500, "#8F8A80", 'letter-spacing="4"')}>PORTFOLIO</text>
<text x="936" y="50" text-anchor="end" {font("SG", 12, 500, "#8F8A80", 'letter-spacing="4"')}>№ 2026</text>
{tags}
<text x="58" y="200" {font("IS", 104, 400, "#F3EFE6", 'letter-spacing="-2"')} class="fu d2">{NAME[:6]}<tspan font-style="italic" fill="url(#sp)">{NAME[6:]}</tspan></text>
<rect x="64" y="222" width="300" height="2" fill="url(#sp)" class="uline" style="transform-origin:64px 0"/>
<text x="64" y="256" {font("SG", 16, 500, "#BDB7AC", 'letter-spacing="2"')} class="fu d3">{esc(ROLE)}</text>
{about}
</g>
<rect x=".5" y=".5" width="999" height="399" rx="4" stroke="#fff" stroke-opacity=".08"/>
"""
    return svg(w, h, body, ["IS", "SG", "NTC"], css, defs)


def c_header(idx, en, zh):
    x1 = 6 + measure(idx, "IS", 40) + 16
    x2 = x1 + measure(en, "IS", 40) + 16
    lx = x2 + tw(zh, 16) + 24
    css = f""".ink{{fill:#F3EFE6}}.mut{{fill:#8F8A80}}
@media (prefers-color-scheme: light){{.ink{{fill:#16151A}}.mut{{fill:#6B675F}}}}
.trav{{animation:tv 5s cubic-bezier(.6,0,.4,1) infinite alternate}}@keyframes tv{{from{{transform:translateX(0)}}to{{transform:translateX({994 - lx - 90:.0f}px)}}}}"""
    defs = spectrum_grad("sp")
    body = f"""
<text x="6" y="66" {font("IS", 40, 400, "#888", 'font-style="italic"')} class="mut">{idx}</text>
<text x="{x1:.0f}" y="66" {font("IS", 40, 400, "#fff")} class="ink">{esc(en)}</text>
<text x="{x2:.0f}" y="64" {font("NTC", 16, 400, "#888")} class="mut">{esc(zh)}</text>
<line x1="{lx:.0f}" y1="58" x2="994" y2="58" stroke="#8F8A80" stroke-opacity=".35"/>
<rect x="{lx:.0f}" y="57" width="90" height="2" fill="url(#sp)" class="trav"/>
"""
    return svg(1000, 96, body, ["IS", "NTC"], css, defs)


def c_tech(i, cat):
    en, zh, icons, kws = cat
    w, h = 490, 236
    defs = spectrum_grad("sp", animate=True)
    css = FADE_CSS + f""".ic{{animation:fu .8s cubic-bezier(.2,.7,.2,1) both}}
.bar{{animation:br 5s ease-in-out {i * .5:.1f}s infinite alternate}}@keyframes br{{from{{transform:scaleX(.25)}}to{{transform:scaleX(1)}}}}"""
    body = f"""
<rect width="{w}" height="{h}" rx="4" fill="{C['panel']}"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="4" stroke="#fff" stroke-opacity=".09"/>
<rect x="0" y="0" width="{w}" height="2" fill="url(#sp)" class="bar" style="transform-origin:0 0"/>
<text x="28" y="56" {font("IS", 22, 400, C['muted'], 'font-style="italic"')}>{i + 1:02d}</text>
<text x="64" y="56" {font("IS", 30, 400, C['ink'])}>{esc(en)}</text>
<text x="{w - 28}" y="54" text-anchor="end" {font("NTC", 14, 400, C['muted'])}>{esc(zh)}</text>
{icon_row(icons, 28, 82, 50, 22, font("SG", 11, 500, C['muted']), 20)}
<line x1="28" y1="180" x2="{w - 28}" y2="180" stroke="#fff" stroke-opacity=".07"/>
<text x="28" y="210" {font("NTC", 14, 400, "#C8C2B6")}>{esc("　／　".join(kws))}</text>
"""
    return svg(w, h, body, ["IS", "SG", "NTC"], css, defs)


def c_project(i, p):
    t = dict(C, desc="#D4CEC2", chip="#CFC8BA", acc=["#FFB86B", "#7DD3FC"])
    frame = f"""<defs>{spectrum_grad("sp2", animate=True)}</defs>
<rect width="1000" height="280" rx="4" fill="{C['panel']}"/>
<rect x=".5" y=".5" width="999" height="279" rx="4" stroke="#fff" stroke-opacity=".09"/>
<rect x="476" y="279" width="500" height="1" fill="url(#sp2)"/>"""
    return project_layout(p, i, t, frame, ["IS", "SG", "JB", "NTC"], "IS", "SG", title_size=38, img_round=2)


def c_footer():
    defs = spectrum_grad("sp", animate=True)
    rays = "".join(f'<line x1="500" y1="120" x2="{140 + k * 144}" y2="0" stroke="{c}" stroke-opacity=".25" class="ray" style="animation-delay:{k * .3:.1f}s"/>' for k, c in enumerate(SPEC))
    css = ".ray{animation:rf 3.6s ease-in-out infinite}@keyframes rf{0%,100%{stroke-opacity:.1}50%{stroke-opacity:.5}}"
    body = f"""<rect width="1000" height="120" rx="4" fill="{C['bg']}"/>{rays}
<rect x="0" y="0" width="1000" height="120" rx="4" fill="{C['bg']}" opacity=".45"/>
<text x="500" y="66" text-anchor="middle" {font("IS", 30, 400, "#F3EFE6", 'font-style="italic"')}>Thanks for stopping by.</text>
<rect x="440" y="84" width="120" height="2" fill="url(#sp)"/>
<rect x=".5" y=".5" width="999" height="119" rx="4" stroke="#fff" stroke-opacity=".08"/>"""
    return svg(1000, 120, body, ["IS"], css, defs)


# ═════════════════════════ assembly ═════════════════════════
THEMES = {
    "aurora": dict(hero=a_hero, header=a_header, tech=a_tech, project=a_project, footer=a_footer,
                   snake=("#22D3EE", ["#161b22", "#2e1065", "#5b21b6", "#8b5cf6", "#c4b5fd"]), label="A · Aurora"),
    "neon": dict(hero=b_hero, header=b_header, tech=b_tech, project=b_project, footer=b_footer,
                 snake=("#FF2BD6", ["#161b22", "#003b44", "#00707a", "#00b8c4", "#00F0FF"]), label="B · Neon Grid"),
    "prism": dict(hero=c_hero, header=c_header, tech=c_tech, project=c_project, footer=c_footer,
                  snake=("#F3EFE6", ["#161b22", "#3d2f45", "#6b4c7a", "#c08457", "#ffb86b"]), label="C · Prism Editorial"),
}
HEADERS = [("01", "Tech Stack", "技術"), ("02", "Projects", "專案"), ("03", "Activity", "動態")]


def readme_html(prefix, snake_src):
    alt_about = "".join(ABOUT)
    tech_imgs = "\n".join(
        f'  <img src="{prefix}tech-{k + 1}.svg" width="49%" alt="{esc(c[0])} — {esc(c[1])}" />' for k, c in enumerate(TECH))
    projs = []
    for k, p in enumerate(PROJECTS):
        img = f'<img src="{prefix}project-{k + 1}.svg" width="100%" alt="{esc(p["title"])} — {esc(p["sub"])}：{esc(p["desc"])}" />'
        if p["url"]:
            img = f'<a href="{p["url"]}">{img}</a>'
        projs.append(f'<p align="center">\n  {img}\n</p>')
    return f"""<p align="center">
  <img src="{prefix}hero.svg" width="100%" alt="{NAME} — {esc(alt_about)}" />
</p>

<p align="center">
  <img src="{prefix}header-1.svg" width="100%" alt="Tech Stack" />
</p>

<p align="center">
{tech_imgs}
</p>

<p align="center">
  <img src="{prefix}header-2.svg" width="100%" alt="Projects" />
</p>

{chr(10).join(projs)}

<p align="center">
  <img src="{prefix}header-3.svg" width="100%" alt="Activity" />
</p>

<p align="center">
{snake_src}
</p>

<p align="center">
  <img src="{prefix}footer.svg" width="100%" alt="" />
</p>

<p align="center">
  <sub>This page was edited with AI assistance (claude-opus-5-5).</sub>
</p>
"""


SNAKE_PICTURE = """  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/KJSMYTNFBD/KJSMYTNFBD/output/github-contribution-grid-snake-dark.svg" />
    <img alt="Contribution snake" src="https://raw.githubusercontent.com/KJSMYTNFBD/KJSMYTNFBD/output/github-contribution-grid-snake.svg" width="100%" />
  </picture>"""


def themed_snake(theme):
    """Preview copy of the current snake with the progress bar removed and theme colours applied."""
    s = open(os.path.join(ROOT, "snake.svg"), encoding="utf-8").read()
    s = re.sub(r'<rect class="u[^>]*/>', "", s)
    snake_col, dots = THEMES[theme]["snake"]
    s = re.sub(r"--cs:[^;]+;", f"--cs:{snake_col};", s)
    for k, col in enumerate(dots):
        s = re.sub(rf"--c{k}:[^;}}]+", f"--c{k}:{col}", s)
    s = re.sub(r"--ce:[^;]+;", f"--ce:{dots[0]};", s)
    s = s.replace('viewBox="-16 -32 880 192"', 'viewBox="-16 -32 880 176"').replace('height="192"', 'height="176"')
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    pages = []
    for name, th in THEMES.items():
        d = os.path.join(OUT, name)
        os.makedirs(d, exist_ok=True)
        files = {"hero.svg": th["hero"](), "footer.svg": th["footer"]()}
        for k, (idx, en, zh) in enumerate(HEADERS):
            files[f"header-{k + 1}.svg"] = th["header"](idx, en, zh)
        for k, cat in enumerate(TECH):
            files[f"tech-{k + 1}.svg"] = th["tech"](k, cat)
        for k, p in enumerate(PROJECTS):
            files[f"project-{k + 1}.svg"] = th["project"](k, p)
        files["snake-preview.svg"] = themed_snake(name)
        for fn, content in files.items():
            open(os.path.join(d, fn), "w", encoding="utf-8").write(content)
        total = sum(len(v) for v in files.values())
        print(f"{name}: {len(files)} files, {total / 1024:.0f} KB")
        body = readme_html(f"{name}/", f'  <img src="{name}/snake-preview.svg" width="100%" alt="snake" />')
        open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(readme_html("assets/", SNAKE_PICTURE))
        pages.append((name, th["label"], body))
    gh_css = ("<link rel='stylesheet' href='https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown-dark.min.css'>"
              "<style>body{background:#0d1117;margin:0}.markdown-body{box-sizing:border-box;max-width:880px;margin:24px auto;padding:32px;"
              "border:1px solid #30363d;border-radius:6px}.markdown-body p{margin-bottom:12px}</style>")
    for name, label, body in pages:
        open(os.path.join(OUT, f"preview-{name}.html"), "w", encoding="utf-8").write(
            f"<!doctype html><html><head><meta charset='utf-8'><title>{label}</title>{gh_css}</head>"
            f"<body><article class='markdown-body'>{body}</article></body></html>")
    tabs = "".join(f"<button onclick=\"show('{n}',this)\"{' class=on' if k == 0 else ''}>{l}</button>" for k, (n, l, _) in enumerate(pages))
    open(os.path.join(OUT, "templates.html"), "w", encoding="utf-8").write(f"""<!doctype html><html><head><meta charset="utf-8"><title>README 模板</title>
<style>body{{margin:0;background:#0d1117;font-family:system-ui,'Microsoft JhengHei',sans-serif;color:#e6edf3}}
nav{{position:sticky;top:0;z-index:2;display:flex;gap:8px;padding:12px 16px;background:#010409;border-bottom:1px solid #30363d}}
button{{background:#21262d;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:8px 14px;font-size:14px;cursor:pointer}}
button.on{{background:#7c3aed;border-color:#a78bfa}}iframe{{width:100%;height:calc(100vh - 60px);border:0;display:block}}</style></head>
<body><nav>{tabs}</nav><iframe id="f" src="preview-{pages[0][0]}.html"></iframe>
<script>function show(n,b){{document.getElementById('f').src='preview-'+n+'.html';document.querySelectorAll('button').forEach(x=>x.classList.remove('on'));b.classList.add('on')}}</script></body></html>""")


if __name__ == "__main__":
    main()

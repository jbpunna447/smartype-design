"""Builds the SmarType website into web/site from the pages below and the brand assets in design/.

    python3 web/tools/build.py

Static HTML and CSS, no framework. Brand marks, favicons and illustrations are copied from design/assets, so the
website always matches the brand kit. Vercel serves web/site."""
import html
import json
import os
import re
import shutil
import urllib.parse

WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(WEB)
DESIGN = os.path.join(ROOT, "design", "assets")
OUT = os.path.join(WEB, "site")
E = html.escape

SUPPORT = "contact@smartype.in"
PLAY_STORE_URL = "https://play.google.com/store/apps/details?id=bha.keys.smartype"
LINKEDIN_URL = "https://www.linkedin.com/company/smartype-ai"
INSTAGRAM_URL = "https://www.instagram.com/_smartype"
SOCIAL_URLS = [LINKEDIN_URL, INSTAGRAM_URL]
YEAR = 2026
UPDATED = "2026-12-28"
SITE = "https://smartype.in"
SHIPPED_TRANSLATE = [
    "English", "Spanish", "French", "German", "Chinese (Simplified)", "Japanese", "Korean",
    "Arabic", "Portuguese", "Russian", "Italian", "Dutch", "Turkish", "Polish", "Swedish",
    "Vietnamese", "Thai", "Indonesian", "Greek", "Hebrew", "Hindi",
]
SHIPPED_TRANSLATE_PROSE = ", ".join(SHIPPED_TRANSLATE[:-1]) + ", and " + SHIPPED_TRANSLATE[-1]
TRANSLATE_FAQ = (
    f"21 languages: {SHIPPED_TRANSLATE_PROSE}. It detects the language you wrote in, so there is nothing to set first. "
    "Typing layouts are separate: SmarType includes 50+ global and Indian keyboard layouts."
)
LLMS_TRANSLATE = ", ".join(SHIPPED_TRANSLATE)
VOICE_EX_FORMAL_IN = "Tell the team I need the updated figures by Friday. Make it formal."
VOICE_EX_FORMAL_OUT = "Please provide the updated figures by Friday."
VOICE_EX_HINDI_IN = "The meeting starts at ten. Write it in Hindi."
VOICE_EX_HINDI_OUT = "बैठक दस बजे शुरू होती है।"
ILLUSTRATIONS = ["art_welcome", "art_signin", "art_ai", "art_premium", "art_empty_languages", "art_empty_notes", "art_done"]


# ---------- icons (Material Symbols Rounded, the brand spark) ----------

def icon(name, cls="ic"):
    if name == "spark":
        src = os.path.join(DESIGN, "icons/brand/spark.svg")
    else:
        src = os.path.join(DESIGN, "icons/material-symbols-rounded", f"{name}.svg")
    with open(src, encoding="utf-8") as fh:
        s = fh.read()
    view = re.search(r'viewBox="([^"]+)"', s).group(1)
    paths = "".join(re.findall(r"<path[^>]*/>", s))
    return f'<svg class="{cls}" viewBox="{view}" aria-hidden="true" fill="currentColor">{paths}</svg>'


# The Google Play logo, so the button reads as Play at a glance (used as Google's brand guidelines allow, to point to the app).
PLAY = ('<svg class="play" viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="#00D7FE" d="M3.6 1.8 13.3 12 3.6 22.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1z"/>'
        '<path fill="#00F076" d="M16.6 8.6 13.3 12 3.6 1.8c.3-.2.8-.2 1.2 0z"/>'
        '<path fill="#FFC900" d="M20.4 10.7c.8.4.8 1.6 0 2.1l-3.8 2.2-3.3-3 3.3-3.4z"/>'
        '<path fill="#F7304B" d="M16.6 15.4 4.8 22.2c-.4.2-.9.2-1.2 0l9.7-10.2z"/></svg>')


def href_path(slug: str) -> str:
    """Clean canonical path matching vercel.json cleanUrls: '/' for index.html, '/foo' for 'foo.html'."""
    if slug in ("/", "index.html"):
        return "/"
    clean = slug[:-5] if slug.endswith(".html") else slug
    return "/" + clean.lstrip("/")


def page_campaign(slug: str) -> str:
    """UTM campaign identifier for a page slug: 'home' for index.html, else extensionless slug."""
    if slug in ("/", "index.html", "home"):
        return "home"
    clean = slug[:-5] if slug.endswith(".html") else slug
    return clean.strip("/")


def play_store_cta_url(campaign: str) -> str:
    """Google Play Store listing URL with URL-encoded install-referrer UTM parameters."""
    referrer = urllib.parse.quote(
        f"utm_source=smartype_web&utm_medium=cta&utm_campaign={campaign}",
        safe="",
    )
    return f"{PLAY_STORE_URL}&referrer={referrer}"


def play_button(campaign: str = "home", small: bool = False) -> str:
    """The one call to action: a flat button with the Play logo linking to the Google Play listing."""
    label = "Google Play" if small else "Get it on Google Play"
    cls_attr = "btn key sm" if small else "btn key"
    return f'<a class="{cls_attr}" href="{E(play_store_cta_url(campaign))}"><span class="play-chip">{PLAY}</span>{E(label)}</a>'


# The Apple logo, so the badge reads as the App Store at a glance (path from Simple Icons, CC0).
APPLE = ('<svg class="apple" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>')


def soon_badge():
    """The iPhone app is on its way: a badge, not a link, until it is on the App Store."""
    return '<span class="btn soon" role="note">' + APPLE + '<span class="soon-t"><small>Coming soon</small>App Store for iPhone</span></span>'


def ver(name):
    """A version from the file's contents for its link, so a browser never keeps an old copy after a change."""
    import hashlib
    path = os.path.join(WEB, "tools", name) if os.path.exists(os.path.join(WEB, "tools", name)) else os.path.join(WEB, "tools/vendor", name)
    with open(path, "rb") as fh:
        return f"/assets/{'js/' if name.endswith('.js') else ''}{name}?v={hashlib.sha1(fh.read()).hexdigest()[:8]}"


def art(name, size, cls="", eager=False):
    """An illustration that switches to its dark version with the system theme. Above the fold it loads first."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="art {cls}"><source media="(prefers-color-scheme: dark)" srcset="/assets/art/{name}-dark.svg">'
            f'<img src="/assets/art/{name}.svg" alt="" width="{size}" height="{size}" {load}></picture>')


def not_looking():
    """The brand key with its eyes squeezed shut, turning away from a message it can't read. The key, lip, ink and blush
    colours are the illustration set's (design/src/illustration_set.py); the privacy section is always dark."""
    ink, lip, mint = "#08323B", "#C3D5DA", "#4BDCA4"
    x, y, k = 148, 80, 72
    ex1, ex2, ey, rx, ry = x + .35 * k, x + .65 * k, y + .40 * k, .07 * k, .095 * k
    eyes = (f'<path d="M{ex1 - rx:.1f} {ey - ry * .8:.1f} L{ex1 + rx:.1f} {ey:.1f} L{ex1 - rx:.1f} {ey + ry * .8:.1f}"/>'
            f'<path d="M{ex2 + rx:.1f} {ey - ry * .8:.1f} L{ex2 - rx:.1f} {ey:.1f} L{ex2 + rx:.1f} {ey + ry * .8:.1f}"/>')
    mx, my = x + .5 * k, y + .63 * k
    lines = "".join(f'<rect x="28" y="{yy}" width="{w}" height="8" rx="4"/>' for yy, w in ((60, 92), (74, 104), (88, 60)))
    return (f'<svg class="peek" viewBox="0 0 240 170" role="img" aria-label="The SmarType key with its eyes shut, not looking at your message">'
            '<defs><filter id="peek-blur" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.6"/></filter>'
            f'<linearGradient id="peek-key" x1="0" y1="{y}" x2="0" y2="{y + k}" gradientUnits="userSpaceOnUse"><stop stop-color="#FFFFFF"/><stop offset="1" stop-color="#EDF3F5"/></linearGradient></defs>'
            # your message, too blurred to read
            '<path class="peek-msg" d="M26 40 h96 a14 14 0 0 1 14 14 v42 a14 14 0 0 1 -14 14 H44 l-14 12 l2 -12 H26 a14 14 0 0 1 -14 -14 v-42 a14 14 0 0 1 14 -14 z"/>'
            f'<g class="peek-words" filter="url(#peek-blur)">{lines}</g>'
            # the key, turned away
            f'<g class="peek-key"><rect x="{x}" y="{y + .06 * k:.1f}" width="{k}" height="{k}" rx="{.24 * k:.1f}" fill="{lip}"/>'
            f'<rect x="{x}" y="{y}" width="{k}" height="{k}" rx="{.24 * k:.1f}" fill="url(#peek-key)"/>'
            f'<g fill="none" stroke="{ink}" stroke-width="{.045 * k:.1f}" stroke-linecap="round" stroke-linejoin="round">{eyes}'
            f'<path d="M{mx - .09 * k:.1f} {my:.1f} q{.045 * k:.1f} -{.04 * k:.1f} {.09 * k:.1f} 0 q{.045 * k:.1f} {.04 * k:.1f} {.09 * k:.1f} 0"/></g>'
            + "".join(f'<ellipse cx="{cx:.1f}" cy="{y + .58 * k:.1f}" rx="{.07 * k:.1f}" ry="{.04 * k:.1f}" fill="{mint}" opacity=".55"/>' for cx in (x + .2 * k, x + .8 * k))
            + '</g>'
            # what it says
            '<g class="peek-say"><path d="M150 26 h70 a12 12 0 0 1 12 12 v6 a12 12 0 0 1 -12 12 H204 l-6 9 l-2 -9 H150 a12 12 0 0 1 -12 -12 v-6 a12 12 0 0 1 12 -12 z" fill="#FFFFFF"/>'
            f'<text x="185" y="45" text-anchor="middle" fill="{ink}" font-size="12.5" font-weight="700" font-family="\'Google Sans Flex\', system-ui, sans-serif">not looking!</text></g>'
            '</svg>')


# ---------- layout ----------

# The header links: sections of the home page, then pages. On the home page a section link only scrolls.
NAV = [("how", "How it works"), ("features", "Features"), ("/languages", "Languages"), ("/compare", "Compare"), ("privacy", "Privacy"), ("/help", "Help")]

VERCEL_ANALYTICS = (
    '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};'
    'window.va("beforeSend",function(e){try{if(!e||typeof e.url!=="string")return null;'
    'var u=new URL(e.url,location.origin);u.hash="";var p=u.pathname.replace(/\\/+$/,"");'
    'if(p==="/custom-style"||p==="/custom-style.html"||p==="/invite"||p==="/invite.html"){u.search=""}'
    'else{Array.from(u.searchParams.keys()).forEach(function(k){if(k.indexOf("utm_")!==0)u.searchParams.delete(k)})}'
    'return Object.assign({},e,{url:u.toString()})}catch(_){return null}});</script>'
    '<script defer src="/_vercel/insights/script.js"></script>'
)


def nav_links(name):
    current = href_path(name)
    out = []
    for h, label in NAV:
        if h.startswith("/"):
            attrs = ' class="on" aria-current="page"' if h == current else ""
            out.append(f'<a href="{h}"{attrs}>{E(label)}</a>')
        else:
            out.append(f'<a href="{"" if name == "index.html" else "/"}#{h}" data-sec="{h}">{E(label)}</a>')
    return "".join(out)


def lockup(height):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="/assets/lockup-porcelain.svg">'
            f'<img src="/assets/lockup-ink.svg" alt="SmarType" height="{height}"></picture>')


def ld(*objs):
    """JSON-LD blocks for search engines and AI answer engines."""
    return "".join('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **o}, ensure_ascii=False).replace("</", "<\\/") + "</script>" for o in objs)


def crumbs(name, label):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": label, "item": SITE + href_path(name)}]}


def page(name, title, description, body, extra="", schema=None, og_type="website"):
    """A page: the floating header (a pill; on phones a Menu sheet), the content and the footer. Links and assets
    start at the site root, so the 404 page also works at any depth."""
    links = nav_links(name)
    campaign = page_campaign(name)
    url = SITE + href_path(name)
    if name == "404.html":
        where = '<meta name="robots" content="noindex">'
    elif name == "custom-style.html":
        where = '<meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">'
    elif name == "invite.html":
        where = '<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">'
    else:
        where = (f'<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"><link rel="canonical" href="{url}">'
                 f'<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}"><meta property="og:url" content="{url}">')
    if schema is None and name not in ("index.html", "404.html", "custom-style.html", "invite.html"):
        schema = [crumbs(name, title.split(" · ")[0])]
    jsonld = ld(*schema) if schema else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(description)}">{where}
<meta property="og:type" content="{E(og_type)}"><meta property="og:site_name" content="SmarType"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}"><meta property="og:locale" content="en_US"><meta property="og:image" content="https://smartype.in/assets/og.png">
<meta property="og:image:width" content="1024"><meta property="og:image:height" content="500"><meta property="og:image:alt" content="SmarType, the AI keyboard for Android">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(description)}"><meta name="twitter:image" content="https://smartype.in/assets/og.png">
<meta name="theme-color" content="#F5FAFB" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0B1416" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="manifest" href="/assets/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{ver("site.css")}">{jsonld}{VERCEL_ANALYTICS}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="top-pill"><a class="brand" href="/" aria-label="SmarType home">{lockup(28)}</a>
<nav class="top-nav" aria-label="Main"><span class="nav-hl" aria-hidden="true"></span>{links}</nav>{play_button(campaign, small=True)}
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button></div>
<nav class="menu" id="menu" aria-label="Menu" hidden>{links}{play_button(campaign)}</nav></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap foot-in">
<div>{lockup(26)}<p>The Android keyboard that helps you type, speak and get it right.</p></div>
<nav class="foot-links" aria-label="Footer"><div><h2>Product</h2><a href="/languages">Languages</a><a href="/compare">Compare</a><a href="/blog">Blog</a><a href="/help">Help</a><a href="/contact">Contact</a></div><div><h2>Free tools</h2><a href="/voice-typing-keyboard">Voice typing keyboard</a><a href="/polite-whatsapp-rewriter">Polite WhatsApp rewriter</a><a href="/ai-tone-translator">AI tone translator</a><a href="/rough-notes-to-neat-list">Rough notes to neat list</a></div><div><h2>Privacy &amp; legal</h2><a href="/privacy-architecture">Privacy architecture</a><a href="/privacy">Privacy policy</a><a href="/terms">Terms</a></div><div><h2>Social</h2><a href="{LINKEDIN_URL}" rel="noopener noreferrer">LinkedIn</a><a href="{INSTAGRAM_URL}" rel="noopener noreferrer">Instagram</a></div></nav>
<p class="copy">© {YEAR} SmarType</p></div></footer><script src="{ver("site.js")}" defer></script>{extra}</body></html>
"""


# ---------- home ----------

# The phone in How it works, as in the design system's keyboard mockups (design/src/components.py): the smartbar
# (Rewrite, Translate, Format, Clipboard, Notes, More, then Voice), suggestions and four rows of keys. Its texts:
ROUGH = "great, can u send the adress"
FIXED = "Great! Can you send me the address?"
HINDI = "बढ़िया! क्या तुम मुझे पता भेज सकते हो?"
SPOKEN = "Can't wait, see you on Saturday!"


def sb(name, k="", ai=True):
    """A smartbar button: AI actions sit in a gradient circle."""
    data = f' data-k="{k}"' if k else ""
    inner = f"<span>{icon(name)}</span>" if ai else icon(name)
    return f'<span class="sb{" ai" if ai else ""}"{data}>{inner}</span>'


def keyboard():
    letters = lambda row: "".join(f'<i data-c="{c}">{c}</i>' for c in row)
    rows = [letters("qwertyuiop"), "<b></b>" + letters("asdfghjkl") + "<b></b>",
            f'<i class="fn k3">{icon("shift", "ic key")}</i>' + letters("zxcvbnm") + f'<i class="fn k3">{icon("backspace", "ic key")}</i>',
            f'<i class="fn k3">?123</i><i class="fn">{icon("language", "ic sm")}</i><i class="space k10" data-c=" ">English</i>'
            f'<i class="fn" data-c=".">.</i><i class="ent k3">{icon("keyboard_return", "ic key")}</i>']
    bar = (sb("spark", "fix") + sb("translate", "tr") + sb("format_list_bulleted") + sb("content_paste", ai=False)
           + sb("sticky_note_2", ai=False) + sb("more_horiz", ai=False) + '<span class="sp"></span>' + sb("mic", "mic"))
    voice = (sb("delete", ai=False) + '<span class="rec"><i></i><span class="rec-t">0:00</span></span><span class="veq">'
             + "<i></i>" * 18 + '</span><span class="vprog">Writing it up…</span><span class="vlang">Auto</span>' + sb("check"))

    def panel(k, title, chips, meta, text, lang=""):
        ch = "".join(f'<span{" class=sel" if i == 0 else ""}{f" lang={l}" if l else ""}>{E(c)}</span>' for i, (c, l) in enumerate(chips))
        return (f'<div class="ime-panel ip-{k}"><div class="ip-head">{sb("arrow_back", ai=False)}<span>{E(title)}</span></div>'
                f'<div class="ip-body"><div class="ip-chips">{ch}</div><div class="ip-res"><div class="ip-meta">{E(meta)}</div>'
                f'<div class="ip-text"{f" lang={lang}" if lang else ""}>{E(text)}</div></div>'
                '<div class="ip-dock"><span class="ip-btn">Copy</span><span class="ip-btn ai">Replace</span></div></div></div>')

    return (f'<div class="ime"><div class="ime-top"><div class="ime-bar">{bar}</div><div class="ime-voice">{voice}</div></div>'
            '<div class="ime-sugg"><span>adress</span><span class="b">address</span><span>addresses</span></div>'
            '<div class="ime-keys">' + "".join(f'<div class="krow">{r}</div>' for r in rows) + "</div>"
            + panel("fix", "Rewrite", [("Grammar fix", ""), ("Professional", ""), ("Casual", ""), ("Polite", "")], "Grammar fix", FIXED)
            + panel("tr", "Translate", [("हिन्दी", "hi"), ("Español", "es"), ("Português", "pt"), ("Indonesia", "id")], "Hindi", HINDI, "hi")
            + "</div>")


HOME_DESC = ("Free AI keyboard for Android: fix grammar and tone in one tap, type across 50+ global and Indian layouts, "
             "translate into 21 languages, and speak editing, tone, or translation instructions for finished text. Private by default.")


def home():
    """The home page, one idea per section: what it is, how it works, styles, everything around it, privacy, try it.
    Text is typed in as each part appears and only the section in the middle of the screen moves (home.js); without
    JavaScript, or with reduced motion, every part shows its final state and the steps still switch on a tap."""
    steps = [
        ("Type", "Type the way you always do. Suggestions learn your words, on your phone.", "keyboard",
         '<span class="tag">' + icon("keyboard", "ic sm") + "Learns on your phone</span>"),
        ("Fix", "Tap the spark. Grammar, spelling and tone are fixed right where you type.", "spark",
         '<span class="diff"><s>u</s><b>you</b></span><span class="diff"><s>adress</s><b>address</b></span>'
         '<span class="diff"><s>great,</s><b>Great!</b></span>'),
        ("Translate", "Translate into 21 languages, separate from 50+ typing layouts. Pin the ones you use one tap away.", "translate",
         '<span class="tag">English</span>' + icon("chevron_right", "ic sm") + '<span class="tag on" lang="hi">हिन्दी</span>'
         '<span class="tag" lang="es">Español</span><span class="tag" lang="pt">Português</span>'),
        ("Speak", "Speak up to 60 seconds, add an editing, tone, or translation instruction, and get only the finished text.", "mic",
         '<span class="diff"><s>“… Make it formal.”</s><b>“Please provide the updated figures…”</b></span>'),
    ]
    acc = "".join(
        f'<li class="acc-item{" on" if i == 0 else ""}" data-step="{i}"><div class="acc-bar" aria-hidden="true"><i class="acc-fill"></i></div>'
        f'<h3 class="acc-h"><button class="acc-head" type="button" id="acc-h{i}" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="acc-b{i}">'
        f'<span class="acc-num">0{i + 1}</span><span class="acc-title">{E(t)}</span><span class="acc-icon" aria-hidden="true">{icon(ic, "ic sm")}</span></button></h3>'
        f'<div class="acc-body" id="acc-b{i}" role="region" aria-labelledby="acc-h{i}"><div class="acc-body-in"><div class="acc-pad"><p>{E(d)}</p>'
        f'<div class="step-detail">{det}</div></div></div></div></li>' for i, (t, d, ic, det) in enumerate(steps))
    phone = (f'<div class="phone" aria-hidden="true" data-rough="{E(ROUGH)}" data-fixed="{E(FIXED)}" data-hindi="{E(HINDI)}" data-spoken="{E(SPOKEN)}">'
             '<div class="ph-screen"><div class="ph-chat"><div class="incoming">Party at our new place on Saturday!</div>'
             f'<div class="ph-field"><span class="field-text">{E(FIXED)}</span><i class="caret dc"></i></div></div>{keyboard()}</div></div>')

    # Real styles from the app (AiSuggestionStyle): it has more than 20, plus the user's own.
    tones = {"Professional": "I'd like to request leave on Friday. I'll finish my work before then.",
             "Casual": "Mind if I take Friday off? I'll wrap up my work before.",
             "Polite": "Would it be okay if I took Friday off? I'll make sure my work is done first.",
             "Simple": "Can I take Friday off? I'll finish my work first."}
    tone_chips = "".join(f'<button class="chip{" on" if i == 0 else ""}" type="button" aria-pressed="{"true" if i == 0 else "false"}" data-tone="{E(v)}">{E(k)}</button>'
                         for i, (k, v) in enumerate(tones.items()))

    hellos = [("Hello", "English", "en"), ("नमस्ते", "Hindi", "hi"), ("నమస్కారం", "Telugu", "te"), ("வணக்கம்", "Tamil", "ta"),
              ("নমস্কার", "Bengali", "bn"), ("Hola", "Spanish", "es"), ("Bonjour", "French", "fr")]
    lang_names = "".join(f'<li data-hello="{E(h)}" data-lang="{l}">{E(n)}</li>' for h, n, l in hellos)
    cards = [
        ("c-format", "format_list_bulleted", "Rough notes,<br><em>neat lists.</em>", "Bullets, numbered steps or a table, from whatever you typed.",
         '<div class="mini"><div class="raw">need tickets, hotel for 2 nights, cab from airport, dinner sat</div>'
         '<ul class="list"><li data-typeon>Tickets</li><li data-typeon>Hotel for 2 nights</li><li data-typeon>Cab from the airport</li><li data-typeon>Dinner on Saturday</li></ul></div>'),
        ("c-notes", "sticky_note_2", "Notes that<br><em>AI can polish.</em>", "Jot a list or keep something you copied. Ask AI to add to it or change its tone; undo in one tap.",
         '<div class="mini"><div class="ask">' + icon("spark", "ic sm") + '<span data-typeon>add that I\'ll pay the rent on Friday</span></div>'
         '<div class="note">Hey Ravi, the tap\'s fixed, thanks a lot! <mark data-typeon>I\'ll pay the rent on Friday.</mark></div></div>'),
        ("c-clip", "content_paste", "Copied it?<br><em>Paste in one tap.</em>", "Recent and pinned clips sit right above your keys, and stay on your phone.",
         '<div class="mini"><div class="clip pin">Office Wi-Fi: Lake-5G ' + icon("keep", "ic sm") + '</div><div class="clip">Order #48213 confirmed for Friday</div>'
         '<div class="clip">maps.app/meet-point</div></div>'),
        ("c-langs", "language", "Your languages,<br><em>one key apart.</em>", "Type across 50+ global and Indian layouts—including English, Hindi, Telugu, Tamil, Bengali, and Urdu—separate from 21-language AI translation. Add a language and the globe key switches with English.",
         '<div class="mini hello"><div class="hello-card" aria-hidden="true"><span class="hello-word">Hello</span><i class="caret dc"></i></div>'
         f'<div class="hello-foot"><span class="globe" aria-hidden="true">{icon("language")}</span><ul class="lang-names">{lang_names}</ul></div></div>'),
    ]
    card_html = "".join(f'<article class="card {c}"><div class="card-copy"><div class="card-ic">{icon(i)}</div><h3>{h}</h3><p>{E(d)}</p></div>'
                        f'<div class="card-vis">{v}</div></article>' for c, i, h, d, v in cards)

    # Privacy: three promises, and one picture of where text goes (home.js plays one promise at a time).
    vows = [("keyboard", "Typing stays on your phone", "Suggestions are learned here. Your clipboard and notes stay here too."),
            ("spark", "AI sees only what you send", "Text or voice is sent, encrypted, only when you tap an AI button or Check. If you're offline or out of tries, the mic uses your phone's system voice typing."),
            ("lock", "Password fields switch it off", "No AI, no voice and no learning while you type a password.")]
    vow_html = "".join(f'<li class="vow{" on" if i == 0 else ""}" data-phase="{i}"><button type="button" aria-pressed="{"true" if i == 0 else "false"}">'
                       f'<span class="pk">{icon(ic)}</span><span class="vow-t"><b>{E(t)}</b><span>{E(d)}</span></span></button></li>'
                       for i, (ic, t, d) in enumerate(vows))
    offs = "".join(f'<span>{icon("check_circle", "ic sm")}{t}</span>' for t in ("AI off", "Voice off", "Learning off"))
    seal = ('<div class="seal" aria-hidden="true" data-rough="hi mom ill be home by 6" data-fixed="Hi Mom, I\'ll be home by 6.">'
            f'<div class="seal-phone"><div class="seal-head"><span class="seal-lock">{icon("lock", "ic sm")}</span>Your phone<span class="seal-badge">Stays here</span></div>'
            '<div class="seal-field"><span class="seal-label">Message</span><span class="seal-text">Hi Mom, I\'ll be home by 6.</span><i class="caret dc"></i></div>'
            f'<div class="seal-bar">{sb("spark", "fix")}{sb("translate")}{sb("format_list_bulleted")}<span class="sp"></span>{sb("mic")}</div>'
            f'<div class="seal-offs">{offs}</div></div>'
            f'<div class="seal-pipe"><i class="pipe"></i><span class="packet">a7 f3 0c</span><span class="pipe-tag">{icon("lock", "ic sm")}<span>Encrypted</span></span></div>'
            f'<div class="seal-ai"><span class="ai-orb">{icon("spark", "ic sm")}</span>AI</div></div>')

    body = f"""
<section class="hero2" id="top"><div class="glow g1" data-depth="-.25"></div>
<div class="wrap hero2-in"><div class="hero2-copy">
<p class="kicker" data-reveal>The AI keyboard for Android</p>
<h1 data-type="hero">Type it.<br>Say it.<br><em>Get it right.</em></h1>
<p class="lede" data-reveal>SmarType fixes, translates and tidies your words, right where you type, in every app.</p>
<div class="cta" data-reveal>{play_button("home")}{soon_badge()}</div>
<p class="assure-link" data-reveal><a class="link" href="#how">See how it works</a></p>
<p class="assure" data-reveal>{icon("lock", "ic sm")}Typing stays on your phone. No account needed to type.</p></div>
<div class="hero2-art">{art("art_welcome", 480, eager=True)}</div></div></section>

<section class="story" id="how"><div class="glow g-story" data-depth=".3"></div>
<div class="wrap story-head"><p class="kicker" data-reveal>How it works</p><h2 data-type>Watch it <em>work.</em></h2></div>
<div class="wrap story-in"><ol class="accordion">{acc}</ol><div class="story-stage">{phone}</div></div>
<div class="wrap"><p class="doc-inline" data-reveal><a href="/languages">Compare 50+ typing layouts and 21 translation languages</a> · <a href="/voice-typing-keyboard">Try 60-second spoken voice instructions</a></p></div></section>

<section class="tone" id="styles"><div class="glow g-tone" data-depth=".2"></div>
<div class="wrap"><p class="kicker" data-reveal>Styles</p><h2 data-type>Say it <em>your way.</em></h2>
<p class="lede" data-reveal>Same message, the tone you need. Pick from more than 20 styles, or write your own.</p>
<div class="tone-box" data-reveal><p class="tone-in"><span>You typed</span>can i take friday off? ill finish my work before</p>
<div class="tone-chips" role="group" aria-label="Writing styles"><span class="chip-pill" aria-hidden="true"></span>{tone_chips}</div>
<div class="tone-screen"><p class="tone-text"><span class="tone-words">{E(list(tones.values())[0])}</span><i class="caret dc" aria-hidden="true"></i></p></div></div>
</div></section>

<section class="stack" id="features"><div class="wrap"><p class="kicker" data-reveal>And more</p><h2 data-type>Everything <em>around it.</em></h2></div>
<div class="wrap cards">{card_html}<div class="stack-end" aria-hidden="true"></div></div></section>

<section class="vault" id="privacy"><div class="glow g3" data-depth=".25"></div>
<div class="wrap vault-grid"><div class="vault-copy"><p class="kicker" data-reveal>Privacy</p><h2 data-type>Private <em>by default.</em></h2>
<p class="lede" data-reveal>A keyboard sees everything you type. SmarType keeps typing on your phone, and sends text or voice audio only when you ask.</p>
<ol class="vows">{vow_html}</ol>
</div>
{seal}</div>
<div class="wrap"><div class="peek-note" data-reveal>{not_looking()}<div><h3>We don't know what you type. Honestly.</h3>
<p>Nothing in SmarType tracks your words. If you sign in, we keep your name, email and Google photo, so your free AI tries and Premium can follow you to a new phone. What you write, rewrite and almost send is your business, not ours. We never sell your data or use what you type for ads.</p>
<a class="link" href="/privacy">Read the privacy policy {icon("chevron_right", "ic sm")}</a> · <a class="link" href="/privacy-architecture">See the privacy architecture {icon("chevron_right", "ic sm")}</a></div></div></div></section>

<section class="closing2"><div class="glow g-close" data-depth=".2"></div>
<div class="wrap split"><div class="close-art" data-reveal>{art("art_signin", 320)}</div><div>
<h2 data-type>Try the AI <em>for free.</em></h2>
<p class="lede" data-reveal>Sign in with Google to get free AI tries for rewrite, translate, format and AI voice typing. Typing and suggestions work without an account.</p>
<div class="cta" data-reveal>{play_button("home")}{soon_badge()}</div></div></div>
</section>
"""
    scripts = "".join(f'<script src="{ver(f)}" defer></script>' for f in ("gsap.min.js", "ScrollTrigger.min.js", "home.js"))
    app = {"@type": "MobileApplication", "@id": SITE + "/#app", "name": "SmarType", "alternateName": "SmarType AI Keyboard",
           "operatingSystem": "Android 8.0+", "applicationCategory": "UtilitiesApplication", "applicationSubCategory": "Keyboard",
           "url": SITE + "/", "downloadUrl": PLAY_STORE_URL, "installUrl": PLAY_STORE_URL, "image": SITE + "/assets/og.png",
           "description": HOME_DESC, "inLanguage": "en", "isAccessibleForFree": True, "publisher": {"@id": SITE + "/#org"},
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
           "featureList": ["One-tap grammar fix and 22 rewrite styles",
                           "AI translation into 21 languages, separate from 50+ global and Indian typing layouts",
                           "60-second AI voice typing: speak editing, tone, or translation instructions and get only the finished text",
                           "Typing across 50+ global and Indian layouts—including English, Hindi, Telugu, Tamil, Bengali, and Urdu—with a globe key",
                           "Quick Notes and clipboard on your phone", "AI, voice and learning off in password fields"]}
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": "SmarType", "url": SITE + "/", "logo": SITE + "/assets/apple-touch-icon.png",
           "email": SUPPORT, "sameAs": [PLAY_STORE_URL, *SOCIAL_URLS]}
    site = {"@type": "WebSite", "@id": SITE + "/#site", "name": "SmarType", "url": SITE + "/", "inLanguage": "en", "publisher": {"@id": SITE + "/#org"}}
    return page("index.html", "SmarType: AI Keyboard for Android – Grammar, Translate & Voice", HOME_DESC,
                body, extra=scripts, schema=[app, org, site])


def doc(name, title, description, h1, updated, sections):
    toc = "".join(f'<li><a href="#{E(sid)}">{E(t)}</a></li>' for sid, t, _ in sections)
    body = "".join(f'<section id="{E(sid)}"><h2>{E(t)}</h2>{content}</section>' for sid, t, content in sections)
    return page(name, title, description,
                f'<div class="wrap doc"><h1>{E(h1)}</h1><p class="meta">Last updated: {E(updated)}</p>'
                f'<nav class="toc" aria-label="On this page"><ol>{toc}</ol></nav>{body}</div>')


def privacy():
    s = [
        ("summary", "In short", "<ul><li>What you type stays on your phone. Suggestions are learned on the device.</li>"
         "<li>Your message text or voice audio is sent to AI only when you ask for AI: Rewrite, Translate, Format, Notes AI, or voice typing.</li>"
         "<li>Built-in mascot stickers work offline; cloud GIFs and reaction stickers load from KLIPY when you open GIFs, tap a cloud reaction chip in Stickers, or submit a Search KLIPY query, and can be turned off in Settings → Emojis.</li>"
         "<li>Nothing is learned or sent from password fields.</li>"
         "<li>If you sign in, we keep your Google account's ID, name, email, photo and sign-in dates, and how many AI tries you've used.</li>"
         "<li>We don't sell your data and we don't use what you type or say for advertising.</li></ul>"),
        ("typing", "What stays on your phone", "<p>Your keystrokes, glide trails, the words SmarType learns in memory for suggestions, your clipboard history and your Quick Notes text stay on your phone and are excluded from Android backup; your settings, custom styles, personal dictionary and custom themes (including any theme photo and installed keyboard extensions) also stay on your phone unless Android backup or device transfer is enabled on your phone (none are sent to SmarType's servers). "
         "Clipboard history masks items flagged sensitive by Android 13+ or copied/cut with SmarType in password or incognito fields, and periodically removes unpinned sensitive items older than 20 seconds by default. Uninstalling the app or clearing its data removes on-device data. "
         "See <a href=\"/privacy-architecture\">Privacy architecture</a> for a simple picture of where everything goes.</p>"),
        ("ai", "When you use AI", "<p>When you tap Rewrite, Translate or Format, or ask AI to change a note, the text you chose is sent over an encrypted connection to SmarType's server (Google Firebase), "
         "which sends it to an AI model provider (currently Google's Gemini) to produce the result and returns it to you.</p>"
         "<p>Voice typing: after you accept the voice notice and microphone permission, SmarType records up to 60 seconds of speech in memory while you dictate. "
         "If you cancel, the audio is deleted immediately on your phone. When you tap Check, the audio is sent over an encrypted connection to SmarType's server (Google Firebase) and Gemini to return clean text. "
         "When you're offline or out of free AI tries, the microphone switches to Android's system voice input when available (processed by that provider under its own privacy terms), or shows a notice in the keyboard.</p>"
         "<p>We use your text and voice audio only to produce that result. We don't store them after the request, and we don't use them to train models. "
         "Our AI provider processes them under its terms for API customers. We count each completed use against your free tries or plan.</p>"),
        ("media", "Stickers and GIFs", "<p>Built-in SmarType mascot stickers are bundled inside the app and work offline on your phone with no network requests; opening the Stickers tab starts on these offline mascot stickers.</p>"
         "<p>Cloud GIFs and reaction stickers are powered by KLIPY and are turned on by default in normal text fields while your phone is unlocked. "
         "When you open the GIFs tab, tap a cloud reaction chip in Stickers, or submit a search in the isolated Search KLIPY box, your phone connects directly over HTTPS to KLIPY (<code>api.klipy.com</code> and KLIPY's media servers) to load results and previews. "
         "Requests include the reaction chip or Search KLIPY query (or trending request), your device or app language and country code, a medium content-safety filter, a generic app identifier, requested media-format and pagination parameters, and SmarType's partner credential—never your chat messages, everyday keystrokes, clipboard items, voice audio, Quick Notes, or Google account details. "
         "Downloaded previews and media files are cached temporarily on your phone (up to 24 MB, excluded from Android backup).</p>"
         "<p>Cloud GIFs and stickers are blocked in password fields, incognito mode, private fields, and while the phone is locked. "
         "You can turn off Cloud GIFs &amp; stickers (KLIPY) at any time in Settings → Emojis, which stops KLIPY network requests and deletes cached KLIPY files on your phone.</p>"),
        ("account", "Your account", "<p>Signing in is optional. If you sign in with Google, we store your account ID, name, email address, profile photo, and when you created the account and last signed in. "
         "We use them to give you free AI tries, keep Premium on all your phones and help you if you contact us.</p>"),
        ("payments", "Payments", "<p>Premium is bought through Google Play. Google handles payment details; we receive only whether your subscription is active and when it renews.</p>"),
        ("device", "Keeping the service safe", "<p>To stop abuse of the AI service, the app uses Firebase App Check with Google Play Integrity, which confirms requests come from a real copy of the app on a real device.</p>"),
        ("analytics", "Usage analytics", "<p>The app includes Google Analytics for Firebase, which collects basic, non-content information such as app opens, device model, Android version, approximate country, "
         "and AI feature actions and stage response times (for example whether Rewrite, Format, Translate or voice typing succeeded, was cancelled or was applied, and how long each step took). "
         "AI feature analytics are not recorded in incognito mode, private fields or password fields, and analytics never receive what you type, copy, save or dictate.</p>"),
        ("sharing", "Who we share data with", "<p>Only the service providers that run SmarType: Google (Firebase, Gemini, Google Play), and KLIPY when Cloud GIFs &amp; stickers (KLIPY) is turned on and you open cloud Stickers or GIFs (processed under KLIPY's privacy terms). "
         "We don't sell personal data. We may disclose data if the law requires it.</p>"),
        ("choices", "Your choices", "<ul><li>Use SmarType without signing in: typing and on-device suggestions work without an account.</li>"
         "<li>Turn off clipboard history in Settings, turn off Cloud GIFs &amp; stickers (KLIPY) in Settings → Emojis (which also clears cached KLIPY files on your phone), or reset the voice typing notice in SmarType AI settings.</li>"
         f"<li>Delete your SmarType account and its data: email <a href=\"mailto:{SUPPORT}\">{SUPPORT}</a> from the Google address you signed in with. "
         "Within 30 days we delete your account ID, name, email address, profile photo, sign-in dates, AI usage count and subscription status from our servers. "
         "Google Play keeps its own purchase records under Google's terms, and data stored only on your phone stays there until you clear app data or uninstall SmarType.</li></ul>"),
        ("children", "Children", "<p>SmarType isn't directed at children under 13 and we don't knowingly collect their data.</p>"),
        ("changes", "Changes and contact", f"<p>We'll update this page when how we handle data changes, and change the date at the top. Questions: <a href=\"mailto:{SUPPORT}\">{SUPPORT}</a>.</p>"),
    ]
    return doc("privacy.html", "Privacy policy · SmarType", "How SmarType handles your data: typing stays on your phone; message text or voice audio goes to AI only when you ask for AI, and cloud GIFs and stickers can be turned off in Settings.",
               "Privacy policy", "25 December 2026", s)


def terms():
    s = [
        ("about", "About these terms", "<p>These terms apply when you use the SmarType keyboard app and its AI features. By using SmarType you agree to them.</p>"),
        ("use", "Using SmarType", "<p>Use SmarType lawfully and don't try to misuse or overload the AI service, get around limits or copy the app.</p>"),
        ("ai", "AI results", "<p>AI suggestions can be wrong or unsuitable. Read them before you send. You're responsible for what you send.</p>"),
        ("tries", "Free tries and Premium", "<p>Signed-in users get a number of free AI tries; this number can change. Premium is a subscription sold through Google Play; "
         "Google Play's terms cover billing, renewals, cancellations and refunds. You can cancel any time in Google Play.</p>"),
        ("content", "Your content", "<p>What you write or dictate stays yours. You give us only the permission needed to process text or voice audio you send to AI and return the result.</p>"),
        ("availability", "Availability", "<p>We work to keep SmarType running, but features can change and the AI service can be unavailable at times.</p>"),
        ("liability", "Liability", "<p>To the extent the law allows, SmarType is provided as is, and we aren't liable for indirect losses from using it.</p>"),
        ("changes", "Changes and contact", f"<p>We may update these terms and will change the date at the top. Questions: <a href=\"mailto:{SUPPORT}\">{SUPPORT}</a>.</p>"),
    ]
    return doc("terms.html", "Terms · SmarType", "The terms for using the SmarType keyboard and its AI features.", "Terms of use", "18 November 2026", s)


FAQ = [
    ("Getting started", [
        ("Is SmarType on iPhone?", "Not yet. SmarType is on Google Play for Android 8.0 and later, and we are working on the iPhone app for the App Store."),
        ("How do I turn on SmarType?", "Open SmarType and follow the two steps: allow it in Android's keyboard settings, then choose it as your keyboard. The app moves on by itself when each step is done."),
        ("How do I switch back to my old keyboard?", "Long-press the globe key, or tap the keyboard icon in the navigation bar, and pick another keyboard."),
        ("Do I need an account?", "No. Typing and suggestions work without one. Sign in with Google if you want AI features (Rewrite, Translate, Format, Notes AI and AI voice typing) or Premium."),
    ]),
    ("AI features", [
        ("What happens to the text or voice audio I send to AI?", "It goes over an encrypted connection to our server and our AI provider only to produce your result, and isn't stored after the request. See the privacy policy."),
        ("How many free tries do I get?", "Signed-in users get a set number of free AI tries; the app shows how many are left. Premium removes the limit."),
        ("Why doesn't AI work in password fields?", "On purpose: SmarType never sends or learns anything typed in a password field."),
    ]),
    ("Languages and voice", [
        ("Which languages can I type in?", "50+ global and Indian keyboard layouts, including English, Hindi, Telugu, Tamil, Bengali, and Urdu. Add one in Languages and English stays in the list, so the globe key switches between English and your language. Typing layouts are separate from AI Translate's 21 target languages."),
        ("Which languages can Translate write in?", TRANSLATE_FAQ),
        ("How do I keep my languages in Translate?", "Open Translate, tap More, search for a language and add it. Added languages show as chips next to English, so they are one tap away next time."),
        ("Can I speak editing, tone, or translation instructions?",
         f"Yes. Speak your message and say an editing, tone, or translation instruction right after it, then tap Check. SmarType applies your spoken instruction and returns only the finished text—never your command words. For example, say “{VOICE_EX_FORMAL_IN}” to get “{VOICE_EX_FORMAL_OUT}” Or say “{VOICE_EX_HINDI_IN}” to get “{VOICE_EX_HINDI_OUT}”"),
        ("What happens if I pause while speaking?", "Nothing: SmarType keeps listening and shows Still listening. Recording ends only when you tap Check, tap Delete or reach 60 seconds."),
        ("Does voice typing send my audio?", "SmarType sends audio only when you use SmarType AI voice typing and tap Check. While you speak, it keeps up to 60 seconds of audio in memory. Delete throws it away on your phone. Check sends it, encrypted, to our server and Gemini to return only the finished text, and we don't keep it after that. If you're offline or out of free tries, the mic uses your phone's system voice input when available, which follows that provider's own privacy terms."),
    ]),
    ("Account and data", [
        ("How do Stickers and GIFs handle my privacy?",
         "Built-in SmarType mascot stickers work offline on your phone, and opening the Stickers tab starts on that offline pack. Cloud GIFs and reaction stickers load over HTTPS from KLIPY only when you open GIFs, tap a cloud reaction chip in Stickers, or submit a query in Search KLIPY in a normal unlocked text field. Requests send the reaction chip or Search KLIPY query (or trending request), your device or app language and country code, a medium content-safety filter, a generic app identifier, media-format and pagination parameters, and SmarType's partner credential—never your chat messages, clipboard items, or Google account. Cloud GIFs and stickers are blocked in password and incognito fields, and you can turn off Cloud GIFs & stickers (KLIPY) anytime in Settings → Emojis."),
        ("How do I delete my account?", f"Write to {SUPPORT} from your Google sign-in email address. Within 30 days we delete your SmarType account profile, AI usage count and subscription status from our servers."),
        ("How do I cancel Premium?", "In Google Play: Profile → Payments and subscriptions → Subscriptions → SmarType → Cancel."),
    ]),
]


def _faq_html(text: str) -> str:
    escaped = E(text)
    hindi_escaped = E(VOICE_EX_HINDI_OUT)
    return escaped.replace(hindi_escaped, f'<span lang="hi">{hindi_escaped}</span>')


def help_page():
    groups = "".join(f'<section><h2>{E(g)}</h2>' + "".join(
        f'<details><summary>{E(q)}</summary><p>{_faq_html(a)}</p></details>' for q, a in items) + "</section>" for g, items in FAQ)
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                              for _, items in FAQ for q, a in items]}
    return page("help.html", "Help · SmarType", "Answers about setting up SmarType, AI rewrite and translate, Indian languages, voice typing and your account.",
                schema=[faq, crumbs("help.html", "Help")], body=
                f'<div class="wrap doc"><h1>Help</h1><p class="lede">Quick answers. Still stuck? <a href="/contact">Contact us</a>.</p>{groups}</div>')


def contact():
    return page("contact.html", "Contact · SmarType", "How to reach SmarType.",
                f'<div class="wrap doc contact">{art("art_done", 200)}<h1>Contact us</h1>'
                f'<p class="lede">Questions, feedback or a problem? Write to <a href="mailto:{SUPPORT}">{SUPPORT}</a>. We usually reply within two working days.</p>'
                '<p>To delete your account, write from the email address you sign in with. For billing, Google Play handles payments and refunds.</p></div>')


def compare():
    rows = [
        ("Rewriting a message", "Tap the spark and pick one of 22 styles, like Grammar fix, Polite, Professional or Casual. You can write your own and pin your four favourites above the keys.",
         "Proofread and Writing Tools, but only on some Pixel and Gemini phones.", "Copilot can rewrite tone from the toolbar.", "Strong on English grammar and tone."),
        ("Typing layouts and AI translation", "Type across 50+ global and Indian layouts—including English, Hindi, Telugu, Tamil, Bengali, and Urdu. AI Translate writes in 21 languages, including Hindi, Spanish, Portuguese, Indonesian, and Arabic.",
         "The widest choice of Indian layouts, plus Google Translate.", "Indian layouts, plus Microsoft Translator.", "English only, and it uses the layouts from your existing keyboard."),
        ("Voice typing", f"Speak for up to 60 seconds through pauses, then add a spoken editing, tone, or translation instruction—like “{VOICE_EX_HINDI_IN}” Tap Check and SmarType returns only the finished text. Delete discards audio on your phone.",
         "Fast dictation. Punctuation depends on the phone.", "Uses your phone's voice input.", "No voice typing of its own."),
        ("Notes", "Quick Notes: a notes panel inside the keyboard, plus a small floating window you can keep over any app.",
         "Clipboard history only.", "Clipboard pins and To Do.", "None."),
        ("Password fields", "AI, voice, learning and autocorrect all switch off. In incognito fields, AI and voice switch off.",
         "Turns off suggestions.", "Turns off suggestions.", "Pauses checking."),
    ]
    trs = "".join(f'<tr><th scope="row">{r[0]}</th><td class="st-col">{E(r[1])}</td><td>{E(r[2])}</td><td>{E(r[3])}</td><td>{E(r[4])}</td></tr>' for r in rows)
    pillars = [
        ("spark", "Fixing a message takes one tap", "Most of us know what we want to say and just want it to sound right. Type it rough, tap the spark, pick Polite or Professional, and send. You stay in WhatsApp the whole time."),
        ("translate", "50+ typing layouts, 21 translation languages", 'Type in English, Hindi, Telugu, Tamil, Bengali, or Urdu across 50+ keyboard layouts, and translate chats into 21 languages like Hindi, Spanish, Portuguese, Indonesian, or Arabic without leaving WhatsApp. <a href="/languages">See all 50+ typing layouts and 21 translation languages</a>.'),
        ("mic", "Voice that takes spoken instructions", 'Speak your message for up to 60 seconds and tell SmarType how to edit, change tone, or translate right after it; Check returns only the finished text. <a href="/voice-typing-keyboard">Try 60-second spoken voice instructions</a>.'),
        ("sticky_note_2", "A notepad that floats", "Copy an address, jot a list, keep a draft. The note window sits over whatever app you're in, and AI can tidy it if you ask."),
        ("lock", "It doesn't read over your shoulder", 'Your message typing stays on your phone, and message text goes to AI only when you tap an AI button; optional cloud GIFs and Search KLIPY can be turned off in Settings → Emojis. In password fields, all of it switches off. <a href="/privacy-architecture">Here is exactly what stays on your phone</a>.'),
    ]
    cards = "".join(f'<article class="arch-card"><div class="arch-ic">{icon(ic)}</div><h3>{E(t)}</h3><p>{d}</p></article>' for ic, t, d in pillars)
    body = (f'<div class="wrap page-wide"><p class="kicker">Android keyboard comparison</p>'
            '<h1>SmarType vs Gboard vs SwiftKey vs Grammarly: which AI keyboard should you use?</h1>'
            '<p class="lede">Honest answer: if you only type in English and never rewrite anything, Gboard is fine. We built SmarType for people who switch languages, want a message to sound right before they send it, and would rather their keyboard not read along.</p>'
            f'<div class="cta">{play_button("compare")}<a class="btn key alt" href="/privacy-architecture">How we handle privacy</a></div>'
            '<div class="cmp-scroll" tabindex="0" role="region" aria-label="Android keyboard comparison"><table class="cmp-table"><thead><tr><th scope="col">What you need</th><th scope="col" class="st-col">SmarType</th>'
            f'<th scope="col">Gboard</th><th scope="col">SwiftKey</th><th scope="col">Grammarly Android assistant</th></tr></thead><tbody>{trs}</tbody></table></div>'
            '<p class="doc-inline">We compared the free versions on Android in December 2026. Features change, so if something here is out of date, <a href="/contact">tell us</a> and we will fix it.</p>'
            f'<h2>Where SmarType is different</h2><div class="arch-grid">{cards}</div>'
            '<div class="cta-strip"><div><h2>Try it free on Android 8.0 and later</h2><p>You can type without an account. Sign in with Google when you want to try the AI.</p></div>'
            f'{play_button("compare")}</div></div>')
    return page("compare.html", "Best AI Keyboard for Android: SmarType vs Gboard, SwiftKey, Grammarly",
                "An honest comparison of SmarType, Gboard, SwiftKey and Grammarly: rewriting messages, 50+ typing layouts, 21-language AI translation, spoken voice instructions, notes and privacy.", body)

INDIAN_TYPING_LAYOUTS = [
    ("हिन्दी", "Hindi", "hi", "Hindi typing layout · Also in 21-language AI Translate"),
    ("తెలుగు", "Telugu", "te", "Telugu typing layout · Switch with English via globe key"),
    ("தமிழ்", "Tamil", "ta", "Tamil typing layout · Switch with English via globe key"),
    ("বাংলা", "Bengali", "bn", "Bengali typing layout · Switch with English via globe key"),
    ("اردو", "Urdu", "ur", "Urdu RTL typing layout · Switch with English via globe key"),
]

TRANSLATE_SHOWCASE = [
    ("English", "English", "en"),
    ("Español", "Spanish", "es"),
    ("Français", "French", "fr"),
    ("Deutsch", "German", "de"),
    ("简体中文", "Chinese (Simplified)", "zh-Hans"),
    ("日本語", "Japanese", "ja"),
    ("한국어", "Korean", "ko"),
    ("العربية", "Arabic", "ar"),
    ("Português", "Portuguese", "pt"),
    ("Русский", "Russian", "ru"),
    ("Italiano", "Italian", "it"),
    ("Nederlands", "Dutch", "nl"),
    ("Türkçe", "Turkish", "tr"),
    ("Polski", "Polish", "pl"),
    ("Svenska", "Swedish", "sv"),
    ("Tiếng Việt", "Vietnamese", "vi"),
    ("ไทย", "Thai", "th"),
    ("Bahasa Indonesia", "Indonesian", "id"),
    ("Ελληνικά", "Greek", "el"),
    ("עברית", "Hebrew", "he"),
    ("हिन्दी", "Hindi", "hi"),
]


def languages_page():
    """Landing page explaining SmarType's 50+ typing layouts and exact 21 AI translation targets."""
    typing_tiles = "".join(
        f'<article class="arch-card"><h3 lang="{c}">{E(n)}</h3><p>{E(desc)}</p></article>'
        for n, _, c, desc in INDIAN_TYPING_LAYOUTS
    )
    typing_tiles += (
        '<article class="arch-card"><h3>50+ global &amp; Indian layouts</h3>'
        '<p>Add Spanish, Portuguese, Indonesian, French, German, Arabic, Russian, and 40+ more layouts in Languages; English stays one globe tap away.</p></article>'
    )
    translate_tiles = "".join(
        f'<article class="arch-card"><h3 lang="{c}">{E(native)}</h3><p>AI Translate target: {E(en)}</p></article>'
        for native, en, c in TRANSLATE_SHOWCASE
    )
    qa = [
        ("How do typing layouts differ from AI Translate languages?",
         f"Typing layouts change the keys on your keyboard: SmarType includes 50+ global and Indian layouts—including English, Hindi, Telugu, Tamil, Bengali, and Urdu—with one-key globe switching. AI Translate rewrites a message you already typed or spoke into 21 target languages: {SHIPPED_TRANSLATE_PROSE}."),
        ("Is SmarType a Hindi keyboard?",
         "Yes. Add Hindi in Languages to type in Devanagari with English one globe tap away, or use AI Translate and spoken voice instructions to turn English into Hindi."),
        ("Can I type in Telugu, Tamil, Bengali or Urdu?",
         "Yes. Add Telugu, Tamil, Bengali, or Urdu in Languages and switch with the globe key. Those layouts are for direct typing; today Hindi is the Indian language supported in AI Translate alongside 20 global languages."),
        ("Can I speak in English and ask for Hindi or another translation?",
         f"Yes. Speak your message and say a translation or tone instruction right after it—like “{VOICE_EX_HINDI_IN}”—then tap Check. SmarType returns only the finished text."),
        ("Is it free?",
         "Typing in all 50+ layouts is free and needs no account. Sign in with Google for free AI tries for Translate, Rewrite, and AI voice typing; Premium removes the limit."),
    ]
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    body = ('<div class="wrap page-wide"><p class="kicker">50+ typing layouts · 21 AI translation languages</p>'
            '<h1>50+ typing layouts and 21 AI translation languages in one keyboard</h1>'
            '<p class="lede">Switch between English and 50+ global and Indian keyboard layouts with one globe key, and translate messages into 21 languages right inside WhatsApp, Gmail, or Slack.</p>'
            f'<div class="cta">{play_button("languages")}{soon_badge()}</div>'
            f'<h2>50+ global and Indian typing layouts</h2><div class="arch-grid">{typing_tiles}</div>'
            f'<h2>All 21 AI Translate target languages</h2><p class="doc-inline">AI Translate auto-detects the language you wrote in and outputs {E(SHIPPED_TRANSLATE_PROSE)}.</p><div class="arch-grid">{translate_tiles}</div>'
            '<h2>Questions</h2><div class="doc-inline">' + "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa) + '</div>'
            '<p class="doc-inline">Preview polite and casual registers in the <a href="/ai-tone-translator">AI tone translator</a>, or try 60-second spoken instructions on the <a href="/voice-typing-keyboard">voice typing keyboard</a> page.</p>'
            '<div class="cta-strip"><div><h2>Type and translate without leaving chat</h2><p>Free on Android 8.0 and later. No account needed to type.</p></div>'
            f'{play_button("languages")}</div></div>')
    return page("languages.html", "50+ Typing Layouts & 21 AI Translation Languages · SmarType",
                "Type across 50+ global and Indian layouts including Hindi, Telugu, Tamil, Bengali and Urdu, and translate messages into 21 languages inside any Android app.",
                body, schema=[faq, crumbs("languages.html", "Languages")])


def privacy_architecture():
    zones = [
        ("keyboard", "Stays on your phone", "What never leaves",
         ["What you type, your swipe trails and the words SmarType learns for suggestions.",
          "Your clipboard history and your notes. Neither is included in Android backups.",
          "Your settings, custom styles, personal dictionary and custom themes. They are only copied if you turn on Android backup or move to a new phone yourself.",
          "Clipboard items Android marks as sensitive are hidden, periodically removing unpinned sensitive items older than 20 seconds by default."]),
        ("lock", "Password and incognito fields", "Everything switches off",
         ["No AI, no voice, no cloud GIFs or stickers, no learning.",
          "In password fields autocorrect, swipe typing and the mic button are off too, so nothing can be recorded.",
          "When SmarType changes text, it only touches the exact words it was asked to change. It never selects everything and deletes it."]),
        ("spark", "When you ask for AI or cloud media", "What leaves, and when",
         ["The text you chose goes to our server over an encrypted connection when you tap Rewrite, Translate, Format or ask AI about one of your Quick Notes.",
          "Voice is kept in memory, up to 60 seconds. Delete throws it away on the phone. Check sends it encrypted to our server and Google's Gemini.",
          "Opening GIFs, tapping a cloud reaction chip in Stickers, or submitting a Search KLIPY query connects over HTTPS to KLIPY without sending your chat messages; you can turn it off in Settings → Emojis.",
          "Firebase App Check with Google Play Integrity checks that AI requests come from the real app. We do not store your text or audio after we send back the result, and we don't train models on it."]),
    ]
    zhtml = "".join(
        f'<article class="arch-card"><span class="arch-tag">{tag}</span><div class="arch-ic">{icon(ic)}</div><h3>{E(t)}</h3>'
        + "<ul>" + "".join(f"<li>{E(li)}</li>" for li in items) + "</ul></article>" for ic, tag, t, items in zones
    )
    body = (f'<div class="wrap page-wide"><p class="kicker">Privacy</p>'
            '<h1>What stays on your phone, and what leaves when you ask</h1>'
            '<p class="lede">A keyboard sees every keystroke, so you should know exactly where they go. Everyday typing works without an account, and here is the rest in plain words.</p>'
            f'<div class="cta">{play_button("privacy-architecture")}<a class="btn key alt" href="/privacy#choices">Delete your data</a></div>'
            f'<h2>Three simple rules</h2><div class="arch-grid">{zhtml}</div>'
            '<section class="doc-inline"><h2>Signing in, cloud GIFs, and when the mic uses Google</h2>'
            '<p>You don\'t need an account to type. If you sign in with Google for free AI tries or Premium, we keep your account ID, name, email, photo, sign-in dates, how many AI tries you\'ve used and whether you have Premium. That\'s it. '
            'Built-in mascot stickers stay offline on your phone; cloud GIFs and reaction stickers connect to KLIPY only when you open GIFs, tap a cloud reaction chip in Stickers, or submit a Search KLIPY query in a normal unlocked field (never in password or incognito fields) and can be turned off in Settings → Emojis. '
            'If you are offline or out of AI tries, the mic hands over to your phone\'s own voice typing, which follows that provider\'s privacy terms. '
            'The full details are in the <a href="/privacy">privacy policy</a>, and you can <a href="/privacy#choices">delete your account</a> at any time.</p></section>'
            '<div class="cta-strip"><div><h2>A keyboard that minds its own business</h2><p>Install SmarType and start typing. No account needed.</p></div>'
            f'{play_button("privacy-architecture")}</div></div>')
    return page("privacy-architecture.html", "Private Keyboard for Android: What Stays on Your Phone · SmarType",
                "Where your typing goes with SmarType: keystrokes, clipboard and notes stay on your phone, password fields switch everything off, message text goes to AI only when you tap AI, and cloud GIFs can be turned off in Settings.", body)

MICRO_TOOLS_META = (
    ("voice-typing-keyboard.html", "mic", "Voice typing keyboard",
     "Speak for up to 60 seconds, add a spoken tone or translation instruction, and get only the finished text."),
    ("polite-whatsapp-rewriter.html", "spark", "Polite WhatsApp rewriter",
     "Four everyday messages, rewritten four ways."),
    ("ai-tone-translator.html", "translate", "AI tone translator",
     "See the same message in Hindi, Portuguese, Indonesian, Spanish or English, polite or casual."),
    ("rough-notes-to-neat-list.html", "format_list_bulleted", "Rough notes to neat list",
     "Paste a messy list and get bullets, steps, a checklist or a table."),
)


def tool_btn_row(items, key, cls, attr, label):
    btns = "".join(f'<button type="button" class="{cls}{" on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}">{E(it[key])}</button>' for i, it in enumerate(items))
    return f'<div class="tool-row" role="group" aria-label="{E(label)}" {attr}>{btns}</div>'


def micro_tool_page(fname, title, desc, kicker, h1, lede, card_inner, strip_h2, strip_p, data_obj):
    campaign = page_campaign(fname)
    others = [
        f'<article class="arch-card"><div class="arch-ic">{icon(ic)}</div><h3><a href="{href_path(slug)}">{E(name)}</a></h3><p>{E(blurb)}</p></article>'
        for slug, ic, name, blurb in MICRO_TOOLS_META if slug != fname
    ]
    others.append(
        f'<article class="arch-card"><div class="arch-ic">{icon("lock")}</div><h3><a href="/privacy-architecture">What stays on your phone</a></h3>'
        '<p>Where your typing goes, in plain words.</p></article>'
    )
    payload_json = json.dumps(data_obj, ensure_ascii=False).replace("</", "<\\/")
    body = (
        f'<div class="wrap page-wide"><p class="kicker">{E(kicker)}</p><h1>{E(h1)}</h1><p class="lede">{E(lede)}</p>'
        f'{card_inner}<h2>More free tools</h2><div class="arch-grid">{"".join(others)}</div>'
        f'<div class="cta-strip"><div><h2>{E(strip_h2)}</h2><p>{E(strip_p)}</p></div>{play_button(campaign)}</div></div>'
    )
    extra = f'<script id="tool-data" type="application/json">{payload_json}</script><script src="{ver("tools.js")}" defer></script>'
    return page(fname, title, desc, body, extra)


def preset_tool_card(groups, step_labels, src_label, dock_html, note_text, campaign):
    g0 = groups[0]
    p0 = g0["presets"][0]
    t0 = p0["tones"][0]
    sub = t0.get("sub", "")
    group_html = f'<span class="tool-label">{E(step_labels[0])}</span>{tool_btn_row(groups, "label", "tool-tab", "data-group-row", step_labels[0])}' if len(groups) > 1 else ""
    p_label, t_label = step_labels[-2], step_labels[-1]
    return (
        f'<div class="tool-card" data-tool="presets">{group_html}'
        f'<span class="tool-label">{E(p_label)}</span>{tool_btn_row(g0["presets"], "label", "tool-tab", "data-preset-row", p_label)}'
        f'<span class="tool-label">{E(src_label)}</span><div class="tool-src" data-source dir="{g0.get("dir", "ltr")}" lang="{g0.get("lang", "en")}">{E(p0["raw"])}</div>'
        f'<span class="tool-label">{E(t_label)}</span>{tool_btn_row(p0["tones"], "name", "tool-chip", "data-tone-row", t_label)}'
        f'<div class="tool-res" aria-live="polite"><div class="tool-res-head"><span class="tool-badge" data-badge>{E(t0["name"])} result</span>'
        f'<button type="button" class="tool-copy" data-copy>{icon("content_copy")}<span data-copy-label>Copy</span></button></div>'
        f'<p class="tool-out" data-output lang="{g0.get("outLang", "en")}">{E(t0["out"])}</p><p class="tool-sub" data-sub{" hidden" if not sub else ""}>{E(sub)}</p></div>'
        f'<div class="tool-dock"><p>{dock_html}</p>{play_button(campaign)}</div>'
        f'<p class="tool-note">{icon("lock")}<span>{E(note_text)}</span></p></div>'
    )


def polite_whatsapp_rewriter():
    presets = [
        {"label": "Ask Friday off", "raw": "can i take friday off? ill finish my work before", "tones": [
            {"name": "Polite", "out": "Hi! Would it be alright if I took Friday off? I will finish all of my pending tasks before Thursday evening."},
            {"name": "Professional", "out": "I would like to request leave this Friday. All current deliverables will be completed beforehand."},
            {"name": "Empathetic", "out": "I know it's a busy week. Would Friday off still work if I wrap up everything on my plate by Thursday?"},
            {"name": "Firm", "out": "I am taking Friday off and will hand over my completed tasks by Thursday afternoon."},
        ]},
        {"label": "Pending invoice", "raw": "you still havent paid last weeks invoice, send today", "tones": [
            {"name": "Polite", "out": "Hi Priya, hope your week is going well! Just checking in on last week's invoice. Could you let me know when the transfer is planned?"},
            {"name": "Professional", "out": "Hello Priya, following up on last week's invoice. Please share an update on the payment schedule today."},
            {"name": "Empathetic", "out": "Hi Priya, I know schedules get busy! Whenever you have a moment today, could you check on last week's open invoice?"},
            {"name": "Firm", "out": "Hello Priya, last week's invoice remains unpaid. Please complete the transfer today and send confirmation."},
        ]},
        {"label": "Decline weekend call", "raw": "cant do saturday call im with family, monday morning works", "tones": [
            {"name": "Polite", "out": "Thanks for reaching out! I am with family on Saturday, so could we speak on Monday morning instead?"},
            {"name": "Professional", "out": "I am unavailable for a call on Saturday. Let us schedule this for Monday morning."},
            {"name": "Empathetic", "out": "I want to give our chat proper attention, and Saturday is family time for me. Does Monday morning work for you?"},
            {"name": "Firm", "out": "I do not take calls on Saturdays. Let us connect on Monday morning at 10 AM."},
        ]},
        {"label": "Late rent update", "raw": "hey priya rent will be 2 days late bank transfer stuck", "tones": [
            {"name": "Polite", "out": "Hi Priya, wanted to let you know early that my bank transfer is delayed, so rent will reach you in two days. Sorry for the wait!"},
            {"name": "Professional", "out": "Hello Priya, please note that this month's rent transfer is delayed at my bank and will clear within two days."},
            {"name": "Empathetic", "out": "Hi Priya, I want to keep you posted: my bank transfer got held up, and the rent will arrive in two days. Thank you for your patience."},
            {"name": "Firm", "out": "Hello Priya, my bank transfer is processing and the full rent will land within two days. I will share the receipt once it clears."},
        ]},
    ]
    card = preset_tool_card(
        [{"presets": presets}], ("1. Pick a real WhatsApp draft", "2. Tap a SmarType tone chip"), "Rough draft",
        "<strong>Want this for your own messages?</strong> On Android, SmarType does it inside WhatsApp, Gmail or Slack. Type, tap the spark, pick a tone.",
        "These are fixed examples, so nothing you do here is sent anywhere.",
        "polite-whatsapp-rewriter",
    )
    return micro_tool_page(
        "polite-whatsapp-rewriter.html", "Polite WhatsApp message rewriter · SmarType",
        "See how a blunt WhatsApp message reads when it's rewritten to sound polite, professional, kind or firm. Free examples for asking for leave, chasing payment and saying no.",
        "Free WhatsApp tool", "Polite WhatsApp message rewriter: make any message sound kind",
        "We've all sent a message that came out ruder than we meant. Pick one of these everyday drafts and see how it reads in four different tones.",
        card, "Do this to any message, right in your keyboard",
        "22 styles, your four favourites pinned above the keys, and you never leave the chat.", {"presets": presets},
    )


def ai_tone_translator():
    groups = [
        {"label": "English → Hindi (हिन्दी)", "dir": "ltr", "lang": "en", "outLang": "hi", "presets": [
            {"label": "Running 10 mins late", "raw": "I am stuck in traffic, I will reach in 10 minutes.", "tones": [
                {"name": "Respectful (आप)", "out": "मैं ट्रैफ़िक में फँसा हूँ, बस 10 मिनट में पहुँच जाऊँगा। कृपया चिंता न करें।", "sub": "Main traffic mein phansa hoon, bas 10 minute mein pahunch jaaunga. Kripya chinta na karein."},
                {"name": "Warm (तुम)", "out": "थोड़ा ट्रैफ़िक मिल गया है, बस 10 मिनट में पहुँच रहा हूँ।", "sub": "Thoda traffic mil gaya hai, bas 10 minute mein pahunch raha hoon."},
                {"name": "Formal Hindi", "out": "यातायात अधिक होने के कारण मुझे लगभग 10 मिनट का विलंब होगा।", "sub": "Yaatayaat adhik hone ke kaaran mujhe lagbhag 10 minute ka vilamb hoga."},
            ]},
            {"label": "Send address before 5 PM", "raw": "Great! Can you send me the address before 5 PM?", "tones": [
                {"name": "Respectful (आप)", "out": "बहुत बढ़िया! क्या आप शाम 5 बजे से पहले मुझे पता भेज सकते हैं?", "sub": "Bahut badhiya! Kya aap shaam 5 baje se pehle mujhe pata bhej sakte hain?"},
                {"name": "Warm (तुम)", "out": "बढ़िया! क्या तुम शाम 5 बजे से पहले पता भेज सकते हो?", "sub": "Badhiya! Kya tum shaam 5 baje se pehle pata bhej sakte ho?"},
                {"name": "Formal Hindi", "out": "धन्यवाद। कृपया शाम 5 बजे से पूर्व पूरा पता साझा करें।", "sub": "Dhanyavaad. Kripya shaam 5 baje se poorv poora pata saajha karein."},
            ]},
        ]},
        {"label": "English → Portuguese (Português)", "dir": "ltr", "lang": "en", "outLang": "pt", "presets": [
            {"label": "Running 10 mins late", "raw": "I am stuck in traffic, I will reach in 10 minutes.", "tones": [
                {"name": "Polite (você cordial)", "out": "Estou preso no trânsito, chego em 10 minutos. Por favor, não se preocupe.", "sub": "Courteous everyday Brazilian and global Portuguese."},
                {"name": "Casual (bate-papo)", "out": "Peguei um pouco de trânsito, chego aí em 10 minutinhos.", "sub": "Relaxed WhatsApp chat with friends."},
                {"name": "Formal", "out": "Devido ao trânsito intenso, chegarei em aproximadamente 10 minutos.", "sub": "Clear workplace Portuguese."},
            ]},
            {"label": "Send address before 5 PM", "raw": "Great! Can you send me the address before 5 PM?", "tones": [
                {"name": "Polite (por gentileza)", "out": "Ótimo! Você poderia me enviar o endereço antes das 17h, por favor?", "sub": "Polite request for clients or hosts."},
                {"name": "Casual (bate-papo)", "out": "Boa! Consegue me mandar o endereço antes das 17h?", "sub": "Quick chat with teammates."},
                {"name": "Formal", "out": "Perfeito. Por gentileza, compartilhe o endereço completo antes das 17h.", "sub": "Professional follow-up."},
            ]},
        ]},
        {"label": "English → Indonesian (Bahasa Indonesia)", "dir": "ltr", "lang": "en", "outLang": "id", "presets": [
            {"label": "Running 10 mins late", "raw": "I am stuck in traffic, I will reach in 10 minutes.", "tones": [
                {"name": "Polite (sopan)", "out": "Mohon maaf, saya sedang terjebak macet dan akan tiba dalam 10 menit.", "sub": "Respectful Indonesian for work and elders."},
                {"name": "Casual (santai)", "out": "Lagi kena macet nih, paling 10 menit lagi sampai ya.", "sub": "Natural everyday WhatsApp Indonesian."},
                {"name": "Professional", "out": "Karena lalu lintas padat, saya diperkirakan tiba dalam 10 menit.", "sub": "Formal meeting update."},
            ]},
            {"label": "Send address before 5 PM", "raw": "Great! Can you send me the address before 5 PM?", "tones": [
                {"name": "Polite (sopan)", "out": "Baik, terima kasih! Apakah alamatnya bisa dikirim sebelum pukul 5 sore?", "sub": "Courteous request."},
                {"name": "Casual (santai)", "out": "Mantap! Tolong kirim alamatnya sebelum jam 5 sore ya.", "sub": "Relaxed everyday chat."},
                {"name": "Professional", "out": "Terima kasih. Mohon bagikan alamat lengkapnya sebelum pukul 17.00.", "sub": "Clear workplace message."},
            ]},
        ]},
        {"label": "English → Spanish (Español)", "dir": "ltr", "lang": "en", "outLang": "es", "presets": [
            {"label": "Move tomorrow's meeting", "raw": "Could we move tomorrow's meeting to 3 PM? A client visit came up.", "tones": [
                {"name": "Polite (usted)", "out": "¿Podríamos pasar la reunión de mañana a las 3 p. m.? Surgió una visita con un cliente.", "sub": "Respectful usted register for clients and new contacts."},
                {"name": "Casual (tú)", "out": "Oye, ¿podemos mover la reunión de mañana a las 3 p. m.? Me salió una visita con un cliente.", "sub": "Relaxed tú register for teammates you know well."},
                {"name": "Professional", "out": "Le agradecería reprogramar nuestra reunión de mañana para las 15:00 debido a una visita con un cliente.", "sub": "Formal workplace Spanish."},
            ]},
            {"label": "Confirm hotel check-in", "raw": "Our flight lands late tonight. Please hold our reservation.", "tones": [
                {"name": "Polite (usted)", "out": "Nuestro vuelo aterriza tarde esta noche. ¿Podrían mantener nuestra reserva, por favor?", "sub": "Courteous hospitality request."},
                {"name": "Casual (tú)", "out": "Nuestro vuelo llega tarde esta noche, ¿nos guardas la reserva por favor?", "sub": "Everyday host chat."},
                {"name": "Professional", "out": "Les informamos que nuestro vuelo llegará tarde esta noche; agradecemos que mantengan activa nuestra reserva.", "sub": "Clear written notice."},
            ]},
        ]},
        {"label": "Arabic → English (العربية)", "dir": "rtl", "lang": "ar", "outLang": "en", "presets": [
            {"label": "Send meeting summary", "raw": "شكراً جزيلاً على وقتكم اليوم، سأرسل الملخص قبل المساء.", "tones": [
                {"name": "Polite", "out": "Thank you very much for your time today! I will send over the summary before this evening.", "sub": "Natural courteous English from Arabic source text."},
                {"name": "Professional", "out": "Thank you for meeting today. I will share the written summary before the end of the day.", "sub": "Clear workplace follow-up."},
                {"name": "Simple", "out": "Thanks for your time today. I will send the summary before evening.", "sub": "Short plain-English phrasing."},
            ]},
            {"label": "Confirm delivery time", "raw": "هل يمكن توصيل الطلب غداً بعد الساعة الثانية ظهراً؟", "tones": [
                {"name": "Polite", "out": "Could you please deliver the order tomorrow after 2 PM?", "sub": "Polite customer request."},
                {"name": "Professional", "out": "Please schedule the delivery for tomorrow after 2:00 PM.", "sub": "Direct scheduling instruction."},
                {"name": "Simple", "out": "Can the order arrive tomorrow after 2 PM?", "sub": "Everyday chat question."},
            ]},
        ]},
        {"label": "French → English (Français)", "dir": "ltr", "lang": "fr", "outLang": "en", "presets": [
            {"label": "Train held up", "raw": "Désolé pour le retard, le train est resté bloqué dix minutes.", "tones": [
                {"name": "Polite", "out": "So sorry for the delay, my train was held up for ten minutes, and I am on my way now.", "sub": "Warm polite English."},
                {"name": "Professional", "out": "Apologies for the delay. My train was held for ten minutes, and I will join shortly.", "sub": "Work-ready update."},
                {"name": "Casual", "out": "Sorry I am running late! The train got stuck for ten minutes.", "sub": "Quick chat message."},
            ]},
        ]},
    ]
    card = preset_tool_card(
        groups, ("1. Choose a language pair", "2. Pick a message", "3. Select tone & register"), "Source message",
        "<strong>Translate while you type.</strong> SmarType works out which language you wrote in and translates it into one of 21 languages, right inside the app you are using.",
        "These are fixed examples, so nothing you do here is sent anywhere.",
        "ai-tone-translator",
    )
    return micro_tool_page(
        "ai-tone-translator.html", "AI Tone Translator: English to Hindi, Portuguese, Indonesian & Spanish · SmarType",
        "English-to-Hindi, Portuguese, Indonesian, and Spanish translation with the right tone: compare polite aap, você, sopan, and usted registers across 21 languages.",
        "Free translation tool", "English-to-Hindi, Portuguese, Indonesian, and Spanish tone translator",
        "Word-for-word translation can sound blunt. Compare respectful and casual phrasing across Hindi, Portuguese, Indonesian, Spanish, Arabic, and French.",
        card, "Translate inside any app, in 21 languages",
        "Type in your language across 50+ keyboard layouts, tap Translate, and the translation replaces your text.", {"groups": groups},
    )


def voice_typing_keyboard():
    presets = [
        {"label": "Spoken formal instruction", "lang": "en", "outLang": "en",
         "raw": VOICE_EX_FORMAL_IN,
         "tones": [
             {"name": "Finished text", "lang": "en", "out": VOICE_EX_FORMAL_OUT,
              "sub": "Speak your message plus a tone instruction; Check applies the instruction and returns only the finished text."},
             {"name": "Polite variation", "lang": "en", "out": "Could the team please share the updated figures by Friday?",
              "sub": "Say “Make it polite” at the end when a chat needs a warmer ask."},
         ]},
        {"label": "Spoken Hindi translation", "lang": "en", "outLang": "hi",
         "raw": VOICE_EX_HINDI_IN,
         "tones": [
             {"name": "Finished Hindi (हिन्दी)", "lang": "hi", "out": VOICE_EX_HINDI_OUT,
              "sub": "Say “Write it in Hindi” right after your sentence; SmarType strips the command and returns only the Hindi text."},
             {"name": "Clean English", "lang": "en", "out": "The meeting starts at 10:00.",
              "sub": "Without a translation instruction, Check returns clean, punctuated text in the language you spoke."},
         ]},
        {"label": "60-second dictation with pauses", "lang": "en", "outLang": "en",
         "raw": "um hey team quick update the design review moved to thursday at 3 pm and uh please add your comments before lunch",
         "tones": [
             {"name": "Clean dictation", "lang": "en", "out": "Hey team, quick update: the design review moved to Thursday at 3 PM. Please add your comments before lunch.",
              "sub": "Pause while you think; Check clears filler words and adds punctuation."},
             {"name": "Professional", "lang": "en", "out": "Hello team, the design review is rescheduled to Thursday at 3:00 PM. Please share your feedback before noon.",
              "sub": "Add “Make it professional” at the end, or tap the spark after Check."},
         ]},
        {"label": "Spoken Spanish instruction", "lang": "en", "outLang": "es",
         "raw": "Our flight lands late tonight, please hold our room. Write it in polite Spanish.",
         "tones": [
             {"name": "Finished Spanish (Español)", "lang": "es", "out": "Nuestro vuelo aterriza tarde esta noche. ¿Podrían mantener nuestra habitación, por favor?",
              "sub": "Works across all 21 AI translation target languages, returning only the finished text."},
             {"name": "Clean English", "lang": "en", "out": "Our flight lands late tonight. Please hold our room.",
              "sub": "Punctuated English transcript when spoken without a translation instruction."},
         ]},
    ]
    card = preset_tool_card(
        [{"presets": presets}], ("1. Pick a spoken note or instruction", "2. See the finished text"), "What you spoke (message + optional instruction)",
        "<strong>Speak inside any Android app.</strong> Dictate for up to 60 seconds, add a spoken editing, tone, or translation instruction right after your message, and tap Check for only the finished text.",
        "These browser presets run locally in this tab; nothing you click here is recorded or sent anywhere.",
        "voice-typing-keyboard",
    )
    arch = [
        ("mic", "60-second buffer + spoken instructions",
         E("Pause to think without getting cut off, then say an editing, tone, or translation instruction right after your message. SmarType holds up to 60 seconds in memory until you tap Check—returning only the finished text—or tap Delete to discard audio on your phone.")),
        ("translate", "21 AI translation targets · 50+ typing layouts",
         E("Speak a translation instruction into any of 21 AI translation languages (including Hindi, Spanish, Portuguese, Indonesian, Arabic, French, German, Japanese, and Korean), separate from SmarType's 50+ global and Indian typing layouts. ")
         + '<a href="/languages">Compare 50+ typing layouts and 21 translation languages</a>.'),
        ("lock", "Zero transcript retention and password block",
         E("Audio is sent encrypted over HTTPS to Google Firebase and Gemini (guarded by Firebase App Check) only when you tap Check. We do not store your audio or transcript after the request and never use them to train models. Password and incognito fields switch off AI voice dictation, and Android system voice input serves as the fallback when you are offline or out of free AI tries (processed under that provider's own privacy terms).")),
    ]
    arch_html = "".join(
        f'<article class="arch-card"><div class="arch-ic">{icon(ic)}</div><h3>{E(t)}</h3><p>{d}</p></article>'
        for ic, t, d in arch
    )
    qa = [
        ("Can I speak editing, tone, or translation instructions?",
         f"Yes. Speak your message and add a short instruction at the end—such as “{VOICE_EX_FORMAL_IN}” or “{VOICE_EX_HINDI_IN}”—then tap Check. SmarType applies your instruction and returns only the finished text, never the instruction words."),
        ("Does SmarType stop listening when I pause?",
         "No. SmarType keeps listening for up to 60 seconds and shows Still listening while you gather your thoughts. Recording stops only when you tap Check, tap Delete to cancel, or reach 60 seconds."),
        ("How do the 21 AI translation languages differ from typing layouts?",
         f"AI Translate and spoken translation instructions output 21 languages ({SHIPPED_TRANSLATE_PROSE}). Typing layouts are separate: you can type directly across 50+ global and Indian keyboard layouts."),
        ("How is my voice audio handled, and what happens in password fields?",
         "Speech stays in memory while you talk; Delete discards it on your phone immediately, and Check sends it encrypted to SmarType's Firebase server and Gemini only to return your finished text (never stored afterward or used to train models). Password and incognito fields switch off AI voice dictation completely, and Android system voice input serves as the offline or out-of-tries fallback under that provider's privacy terms."),
    ]
    faq_html = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa)
    faq_ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa
    ]}
    others = [
        f'<article class="arch-card"><div class="arch-ic">{icon(ic)}</div><h3><a href="{href_path(slug)}">{E(name)}</a></h3><p>{E(blurb)}</p></article>'
        for slug, ic, name, blurb in MICRO_TOOLS_META if slug != "voice-typing-keyboard.html"
    ]
    others.append(
        f'<article class="arch-card"><div class="arch-ic">{icon("language")}</div><h3><a href="/languages">50+ typing layouts &amp; 21 translation languages</a></h3>'
        '<p>See which languages have direct keyboard layouts and which 21 are AI translation targets.</p></article>'
    )
    others.append(
        f'<article class="arch-card"><div class="arch-ic">{icon("lock")}</div><h3><a href="/privacy-architecture">What stays on your phone</a></h3>'
        '<p>Where your typing and voice audio go, in plain words.</p></article>'
    )
    payload_json = json.dumps({"presets": presets}, ensure_ascii=False).replace("</", "<\\/")
    body = (
        '<div class="wrap page-wide"><p class="kicker">Android speech to text</p>'
        '<h1>Voice typing keyboard for Android: speak your message and instruction in one go</h1>'
        '<p class="lede">Most speech to text keyboards cut you off mid-thought and dump raw words. SmarType listens for up to 60 seconds through pauses, lets you speak editing, tone, or translation instructions right after your message, and returns only the finished text.</p>'
        f'{card}'
        f'<h2>Built for real speech and real privacy</h2><div class="arch-grid">{arch_html}</div>'
        f'<h2>Voice typing questions</h2><div class="doc-inline">{faq_html}</div>'
        f'<h2>More free tools</h2><div class="arch-grid">{"".join(others)}</div>'
        '<div class="cta-strip"><div><h2>Dictate and polish in WhatsApp, Gmail and Notes</h2>'
        '<p>Everyday typing across 50+ layouts is free without an account. Sign in with Google for free AI tries on Android 8.0 and later.</p></div>'
        f'{play_button("voice-typing-keyboard")}</div></div>'
    )
    extra = f'<script id="tool-data" type="application/json">{payload_json}</script><script src="{ver("tools.js")}" defer></script>'
    return page(
        "voice-typing-keyboard.html",
        "Voice Typing Keyboard for Android: 60s Spoken Instructions & Speech to Text · SmarType",
        "Android voice typing keyboard with 60-second speech to text, spoken editing, tone, and 21-language translation instructions returning only finished text, and zero transcript retention.",
        body,
        extra=extra,
        schema=[faq_ld, crumbs("voice-typing-keyboard.html", "Voice typing keyboard")],
    )


def rough_notes_to_neat_list():
    presets = [
        {"label": "Trip packing", "raw": "book flight tickets, 2 nights hotel near metro, cab from airport, dinner with priya sat"},
        {"label": "Standup notes", "raw": "fixed login timeout; updated hindi strings; review release checklist; check play console"},
        {"label": "Key-value plan", "raw": "Flight: AI-102 at 9 AM\nHotel - 2 nights near metro\nPickup: Priya at Gate 4"},
    ]
    modes = [{"id": "bullets", "name": "Bullet points"}, {"id": "numbered", "name": "Numbered list"}, {"id": "checklist", "name": "Checklist"}, {"id": "table", "name": "Table"}]
    default_out = "• Book flight tickets\n• 2 nights hotel near metro\n• Cab from airport\n• Dinner with priya sat"
    card = (
        f'<div class="tool-card" data-tool="notes"><span class="tool-label">Load a sample or type your own</span>{tool_btn_row(presets, "label", "tool-tab", "data-preset-row", "Load a sample or type your own")}'
        '<label class="tool-label" for="notes-input">Your notes (they stay in this tab)</label>'
        f'<textarea id="notes-input" class="tool-input" data-notes-input maxlength="2000">{E(presets[0]["raw"])}</textarea>'
        f'<span class="tool-label">Output format</span>{tool_btn_row(modes, "name", "tool-chip", "data-mode-row", "Output format")}'
        f'<div class="tool-res" aria-live="polite"><div class="tool-res-head"><span class="tool-badge" data-badge>Bullet points result</span>'
        f'<button type="button" class="tool-copy" data-copy>{icon("content_copy")}<span data-copy-label>Copy</span></button></div>'
        f'<p class="tool-out" data-output data-empty="false">{E(default_out)}</p></div>'
        '<div class="tool-dock"><p><strong>Do this in any Android app.</strong> In SmarType, tap Format and your notes become a list or a table, right above your keys.</p>'
        f'{play_button("rough-notes-to-neat-list")}</div><p class="tool-note">{icon("lock")}<span>This runs in your browser. Nothing you paste is sent or saved.</span></p></div>'
    )
    return micro_tool_page(
        "rough-notes-to-neat-list.html", "Turn Rough Notes into a Neat List: Free Formatter · SmarType",
        "Paste messy notes and get clean bullet points, numbered steps, a checklist or a table. Free, and it runs in your browser.",
        "Free notes tool", "Rough-notes-to-neat-list formatter",
        "Paste what you jotted down, separated by commas, semicolons or new lines, and pick how you want it laid out.",
        card, "Keep notes and tidy them from your keyboard",
        "A small note window floats over any app. One tap turns it into a list.", {"presets": presets, "modes": modes},
    )


def custom_style_preview():
    card = (
        '<div class="tool-card" data-tool="custom-style">'
        '<div aria-live="polite">'
        '<div data-style-valid hidden>'
        '<div class="tool-res-head"><span class="tool-badge">Style name</span><span class="style-count" data-style-name-count>0 / 50</span></div>'
        '<h2 class="style-name" data-style-name>Custom style</h2>'
        '<div class="tool-res"><div class="tool-res-head"><span class="tool-badge">Style instructions</span>'
        '<div class="style-meta"><span class="style-count" data-style-prompt-count>0 / 150</span>'
        f'<button type="button" class="tool-copy" data-copy>{icon("content_copy")}<span data-copy-label>Copy</span></button></div></div>'
        '<p class="tool-out" data-output></p></div>'
        '<div class="style-actions">'
        f'<a class="btn key" data-add-style href="ui://smartype/custom-style" rel="noopener">{icon("spark")}Add to SmarType</a>'
        '<p class="style-hint">Opens SmarType\'s <strong>New style</strong> sheet on Android so you can review or edit before saving.</p>'
        '</div></div>'
        '<div class="style-empty" data-style-empty>'
        '<h2 class="style-name">Open a shared custom style link</h2>'
        '<p>This page previews stateless custom style links shared from <strong>SmarType → AI → Writing styles</strong> on Android. If a link looks incomplete, ask the sender to tap Share on the style again, or install SmarType below to create your own.</p>'
        '</div></div>'
        '<div class="tool-dock"><p><strong>Do not have SmarType yet?</strong> Install SmarType on Android from Google Play, then tap <strong>Add to SmarType</strong> on the shared link.</p>'
        f'{play_button("custom-style")}</div>'
        f'<p class="tool-note">{icon("lock")}<span>Stateless link preview: links shared from SmarType keep the style name (up to 50 characters) and prompt (up to 150 characters) in the # URL fragment, and SmarType never stores shared styles in a database.</span></p></div>'
    )
    body = (
        '<div class="wrap page-wide"><p class="kicker">Shareable AI writing style</p>'
        '<h1>Shared AI writing style</h1>'
        '<p class="lede">Preview a custom rewrite style shared from SmarType and add it to your Android keyboard after reviewing the instructions.</p>'
        f'{card}'
        '<div class="cta-strip"><div><h2>Create and pin your own rewrite styles on Android</h2>'
        '<p>Combine 22 built-in rewrite styles with your own custom styles and pin up to 4 on the top bar.</p></div>'
        f'{play_button("custom-style")}</div></div>'
    )
    return page(
        "custom-style.html", "Shared AI writing style · SmarType",
        "Preview a shared custom AI writing style and add it to SmarType on Android, or install SmarType from Google Play.",
        body, f'<script src="{ver("tools.js")}" defer></script>',
    )


def invite_preview():
    default_play = E(play_store_cta_url("invite"))
    card = (
        '<div class="tool-card" data-tool="invite">'
        '<div aria-live="polite">'
        '<div data-invite-valid hidden>'
        '<div class="tool-res-head"><span class="tool-badge">Personal invite</span></div>'
        '<h2 class="style-name">Unlock bonus free AI tries together</h2>'
        '<p class="invite-desc">SmarType sends your friend\'s invite code through Google Play, or you can paste it in <strong>SmarType → Home → Invite friends</strong> after setup.</p>'
        '<div class="invite-code-box">'
        '<div class="invite-code-meta"><span class="tool-badge">Invite code</span><code class="invite-code-val" data-invite-code>--------</code></div>'
        f'<button type="button" class="tool-copy" data-copy-invite-code>{icon("content_copy")}<span data-copy-label>Copy code</span></button>'
        '</div>'
        '<div class="style-actions">'
        f'<a class="btn key alt" data-open-invite href="ui://smartype/invite" rel="noopener">{icon("spark")}Already installed? Open in SmarType</a>'
        '<p class="style-hint">Opens SmarType\'s <strong>Have an invite code?</strong> sheet on Android with the code pre-filled.</p>'
        '</div></div>'
        '<div class="style-empty" data-invite-fallback>'
        '<h2 class="style-name">Open a friend\'s personal invite link</h2>'
        '<p>This invite link is incomplete or missing an 8-character code. Ask your friend to tap <strong>Invite friends</strong> in SmarType and share the link again, or install SmarType from Google Play below and enter their code in the app.</p>'
        '</div></div>'
        '<div class="tool-dock"><p><strong>Install SmarType on Android.</strong> Sign in with Google and enable the SmarType keyboard so bonus free AI tries apply automatically.</p>'
        f'<a class="btn key" href="{default_play}" data-invite-play><span class="play-chip">{PLAY}</span>Get it on Google Play</a></div>'
        f'<p class="tool-note">{icon("lock")}<span>Stateless invite preview: SmarType reads your invite code locally in your browser to build the Google Play install link and scrubs invite URLs from web analytics.</span></p></div>'
    )
    body = (
        '<div class="wrap page-wide"><p class="kicker">Personal invite</p>'
        '<h1>You were invited to try SmarType</h1>'
        '<p class="lede">Install SmarType on Android, sign in with Google, and turn on the keyboard to unlock bonus free AI tries together.</p>'
        f'{card}'
        '<div class="cta-strip"><div><h2>Rewrite, translate, and speak with confidence</h2>'
        '<p>Polite tone rewrites, 21-language AI translation, global and Indian typing layouts, 60-second spoken voice instructions, and Quick Notes in one private Android keyboard.</p></div>'
        f'{play_button("invite")}</div></div>'
    )
    return page(
        "invite.html", "Personal invite · SmarType",
        "Accept a friend's SmarType invite on Android to unlock bonus free AI tries after signing in and enabling the keyboard.",
        body, f'<script src="{ver("tools.js")}" defer></script>',
    )


# ---------- engineering blog & buyer guides ----------

VOICE_ARTICLE_SLUG = "blog/voice-dictation-architecture.html"
VOICE_ARTICLE_TITLE = "How SmarType turns 60 seconds of speech into a finished message"
VOICE_ARTICLE_DATE = "2026-12-03"
VOICE_ARTICLE_BYLINE = "SmarType engineering team"
BLOG_CONTENT_DIR = os.path.join(WEB, "content", "blog")
BUYER_GUIDE_FILES = (
    "best-ai-keyboard-apps-for-android-2027.md",
    "best-keyboard-apps-for-android-2027.md",
    "best-grammarly-keyboard-alternatives-android.md",
    "best-voice-typing-keyboards-for-android.md",
    "best-multilingual-roman-script-ai-keyboard-android.md",
)
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_MD_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
_MD_EM_RE = re.compile(r"\*([^*]+)\*")
_MD_CODE_RE = re.compile(r"`([^`]+)`")
_MD_H2_RE = re.compile(r"^##\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?\s*$")
_MD_OL_RE = re.compile(r"^\d+\.\s+(.+)$")
_EM_STYLE = "font-style:italic;background:none;-webkit-background-clip:border-box;background-clip:border-box;color:inherit"
_SCRIPT_SPANS = (
    (re.compile(r"[\u0900-\u097F]+(?:\s+[\u0900-\u097F]+)*"), 'lang="hi"'),
    (re.compile(r"[\u0980-\u09FF]+(?:\s+[\u0980-\u09FF]+)*"), 'lang="bn"'),
    (re.compile(r"[\u0B80-\u0BFF]+(?:\s+[\u0B80-\u0BFF]+)*"), 'lang="ta"'),
    (re.compile(r"[\u0C00-\u0C7F]+(?:\s+[\u0C00-\u0C7F]+)*"), 'lang="te"'),
    (re.compile(r"[\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+)*"), None),
)


def _esc_i18n(text: str) -> str:
    s = E(text)
    for rx, attr in _SCRIPT_SPANS:
        s = rx.sub(lambda m, a=attr: f'<span {a or ("lang=\"ar\" dir=\"rtl\"" if m.group(0) == "العربية" else "lang=\"ur\" dir=\"rtl\"")}>{m.group(0)}</span>', s)
    return s


def _wrap_spans(rx, text: str, inner, fmt) -> str:
    out, pos = [], 0
    for m in rx.finditer(text):
        out.extend((inner(text[pos:m.start()]), fmt(inner(m.group(1)))))
        pos = m.end()
    out.append(inner(text[pos:]))
    return "".join(out)


def _md_code(text: str) -> str:
    return _wrap_spans(_MD_CODE_RE, text, _esc_i18n, lambda s: f"<code>{s}</code>")


def _md_em(text: str) -> str:
    return _wrap_spans(_MD_EM_RE, text, _md_code, lambda s: f'<em style="{_EM_STYLE}">{s}</em>')


def _md_spans(text: str) -> str:
    return _wrap_spans(_MD_BOLD_RE, text, _md_em, lambda s: f"<strong>{s}</strong>")


def _md_inline(text: str) -> str:
    out, pos = [], 0
    for m in _MD_LINK_RE.finditer(text):
        out.append(_md_spans(text[pos:m.start()]))
        label, href = m.group(1), m.group(2).strip()
        if not ((href.startswith("/") and not href.startswith("//")) or href.startswith("#") or href.startswith("https://")):
            raise ValueError(f"Unsupported markdown link href: {href!r}")
        out.append(f'<a href="{E(href)}">{_md_spans(label)}</a>')
        pos = m.end()
    out.append(_md_spans(text[pos:]))
    return "".join(out)


def _md_plain(text: str) -> str:
    s = _MD_LINK_RE.sub(r"\1", text)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def _parse_buyer_guide(filename: str) -> dict:
    with open(os.path.join(BLOG_CONTENT_DIR, filename), encoding="utf-8") as fh:
        raw = fh.read()
    fm_match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.DOTALL)
    if not fm_match:
        raise ValueError(f"Missing frontmatter in {filename}")
    meta = {}
    for line in fm_match.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    lines = fm_match.group(2).splitlines()
    toc_items = [(m.group(2), m.group(1).strip()) for ln in lines if (m := _MD_H2_RE.match(ln)) and m.group(2)]
    toc_html = ('<nav class="toc" aria-label="In this guide"><ol>'
                + "".join(f'<li><a href="#{E(fid)}">{_md_inline(lbl)}</a></li>' for fid, lbl in toc_items)
                + "</ol></nav>")
    parts, faqs, toc_emitted, sec_open, i, n = [], [], False, False, 0, len(lines)
    while i < n:
        ln = lines[i].strip()
        if not ln:
            i += 1
            continue
        h2 = _MD_H2_RE.match(ln)
        if h2:
            if sec_open:
                parts.append("</section>")
                sec_open = False
            heading, fid = h2.group(1).strip(), h2.group(2)
            if fid:
                if not toc_emitted:
                    parts.append(toc_html)
                    toc_emitted = True
                parts.append(f'<section id="{E(fid)}"><h2>{_md_inline(heading)}</h2>')
                sec_open = True
            else:
                parts.append(f"<h2>{_md_inline(heading)}</h2>")
            i += 1
        elif ln.startswith("### "):
            parts.append(f"<h3>{_md_inline(ln[4:].strip())}</h3>")
            i += 1
        elif ln.startswith("[Table:") and ln.endswith("]"):
            caption = ln[7:-1].strip()
            i += 1
            while i < n and not lines[i].strip():
                i += 1
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= {"-", ":"} and c for c in cells):
                    rows.append(cells)
                i += 1
            if len(rows) < 2 or any(len(r) != len(rows[0]) for r in rows[1:]):
                raise ValueError(f"Malformed table in {filename}")
            head = "".join(f'<th scope="col">{_md_inline(c)}</th>' for c in rows[0])
            body_rows = "".join(
                f'<tr><th scope="row">{_md_inline(r[0])}</th>' + "".join(f"<td>{_md_inline(c)}</td>" for c in r[1:]) + "</tr>"
                for r in rows[1:]
            )
            parts.append(f'<div class="cmp-scroll" tabindex="0" role="region" aria-label="{E(_md_plain(caption))}">'
                         f'<table class="cmp-table"><caption>{_md_inline(caption)}</caption>'
                         f"<thead><tr>{head}</tr></thead><tbody>{body_rows}</tbody></table></div>")
        elif ln.startswith(":::card "):
            tag = ln[8:].strip()
            i += 1
            card_lines = []
            while i < n and lines[i].strip() != ":::" and not lines[i].strip().startswith("## "):
                if lines[i].strip():
                    card_lines.append(f"<p>{_md_inline(lines[i].strip())}</p>")
                i += 1
            if i >= n or lines[i].strip() != ":::":
                raise ValueError(f"Unclosed :::card in {filename}")
            i += 1
            parts.append(f'<div class="arch-card doc-inline"><span class="arch-tag">{E(tag)}</span>{"".join(card_lines)}</div>')
        elif ln.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(f"<li>{_md_inline(lines[i].strip()[2:].strip())}</li>")
                i += 1
            parts.append(f"<ul>{''.join(items)}</ul>")
        elif _MD_OL_RE.match(ln):
            items = []
            while i < n and (om := _MD_OL_RE.match(lines[i].strip())):
                items.append(f"<li>{_md_inline(om.group(1).strip())}</li>")
                i += 1
            parts.append(f"<ol>{''.join(items)}</ol>")
        elif ln.startswith("? "):
            q = ln[2:].strip()
            i += 1
            ans = []
            while i < n and lines[i].strip() and not lines[i].strip().startswith(("? ", "## ", "### ", "- ", "[Table:", ":::card ")) and not _MD_OL_RE.match(lines[i].strip()):
                ans.append(lines[i].strip())
                i += 1
            a = " ".join(ans)
            faqs.append((_md_plain(q), _md_plain(a)))
            parts.append(f"<details><summary>{_md_inline(q)}</summary><p>{_md_inline(a)}</p></details>")
        else:
            para = [ln]
            i += 1
            while i < n and lines[i].strip() and not lines[i].strip().startswith(("## ", "### ", "- ", "? ", "[Table:", ":::card ")) and not _MD_OL_RE.match(lines[i].strip()):
                para.append(lines[i].strip())
                i += 1
            parts.append(f"<p>{_md_inline(' '.join(para))}</p>")
    if sec_open:
        parts.append("</section>")
    meta["body_html"] = "".join(parts)
    meta["faqs"] = faqs
    return meta


def _render_buyer_guide(g: dict) -> str:
    slug = g["slug"]
    url = SITE + href_path(slug)
    body = (f'<article class="wrap doc">'
            f'<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/blog">Blog</a> / <span aria-current="page">{E(g["breadcrumb"])}</span></nav>'
            f'<p class="kicker">{E(g["kicker"])}</p><h1>{E(g["title"])}</h1>'
            f'<p class="meta">{E(g["byline"])} · <time datetime="{E(g["date"])}">{E(g["date_label"])}</time></p>'
            f'<p class="lede">{_md_inline(g["lede"])}</p>{g["body_html"]}'
            f'<section class="cta-strip"><div><h2>{E(g["cta_heading"])}</h2><p>{E(g["cta_body"])}</p></div>'
            f'{play_button(page_campaign(slug))}</section></article>')
    schema = [
        {"@type": "Article", "headline": g["title"], "description": g["description"],
         "mainEntityOfPage": url, "url": url, "datePublished": g["date"], "dateModified": g["date"],
         "author": {"@type": "Organization", "name": g["byline"], "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "SmarType", "url": SITE + "/"},
         "image": SITE + "/assets/og.png", "inLanguage": "en"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog"},
            {"@type": "ListItem", "position": 3, "name": g["breadcrumb"], "item": url},
        ]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faqs"]
        ]},
    ]
    return page(slug, g.get("meta_title", g["title"]) + " · SmarType", g["description"], body, schema=schema, og_type="article")


def buyer_guide_specs() -> list:
    if sorted(BUYER_GUIDE_FILES) != sorted(f for f in os.listdir(BLOG_CONTENT_DIR) if f.endswith(".md")):
        raise ValueError("BUYER_GUIDE_FILES out of sync with web/content/blog")
    return [_parse_buyer_guide(fn) for fn in BUYER_GUIDE_FILES]


def buyer_guide_articles() -> dict:
    return {g["slug"]: _render_buyer_guide(g) for g in buyer_guide_specs()}


def blog():
    cards = "".join(
        f'<article class="arch-card"><span class="arch-tag">{E(g["tag"])}</span>'
        f'<h3><a href="{href_path(g["slug"])}">{E(g["title"])}</a></h3>'
        f'<p>{E(g["byline"])} · <time datetime="{E(g["date"])}">{E(g["date_label"])}</time></p>'
        f'<p>{E(g["summary"])}</p>'
        f'<p><a href="{href_path(g["slug"])}">Read the buyer guide</a></p></article>'
        for g in buyer_guide_specs()
    )
    body = (f'<div class="wrap page-wide"><p class="kicker">SmarType blog &amp; engineering</p>'
            '<h1>Android keyboard guides and engineering notes</h1>'
            '<p class="lede">Side-by-side keyboard comparisons, multilingual typing guides, and notes from the code.</p>'
            f'<h2>Android keyboard buyer guides</h2><div class="arch-grid">{cards}</div>'
            '<h2>Engineering deep dives</h2>'
            '<article class="arch-card doc-inline"><span class="arch-tag">Voice dictation</span>'
            f'<h3><a href="{href_path(VOICE_ARTICLE_SLUG)}">{E(VOICE_ARTICLE_TITLE)}</a></h3>'
            f'<p>{VOICE_ARTICLE_BYLINE} · <time datetime="{VOICE_ARTICLE_DATE}">3 December 2026</time></p>'
            '<p>See how recording, spoken instructions, and privacy checks work together. '
            'Learn what Delete can discard before Check sends audio.</p>'
            f'<p><a href="{href_path(VOICE_ARTICLE_SLUG)}">Read the engineering article</a></p></article>'
            '<p class="doc-inline">Need interactive previews? Try the <a href="/voice-typing-keyboard">voice typing keyboard</a>, '
            '<a href="/languages">languages &amp; AI translation</a>, or <a href="/compare">compare SmarType</a>.</p>'
            '<section class="cta-strip"><div><h2>Try it in your next message</h2>'
            '<p>Everyday typing is free. AI features need an account and available access.</p></div>'
            f'{play_button("blog")}</section></div>')
    return page("blog.html", "Android Keyboard Guides & Engineering Blog · SmarType",
                "Fact-checked Android AI keyboard comparisons, voice dictation guides, multilingual Roman-script typing guides, and SmarType engineering notes.", body)


def voice_dictation_article():
    url = SITE + href_path(VOICE_ARTICLE_SLUG)
    description = ("How SmarType separates 60-second voice capture, spoken editing instructions, privacy checks, "
                   "and safe insertion. Learn what cancellation can and cannot stop.")
    body = f"""<article class="wrap doc">
<nav aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/blog">Blog</a> / <span aria-current="page">Voice dictation</span></nav>
<p class="kicker">Engineering / voice dictation</p><h1>{E(VOICE_ARTICLE_TITLE)}</h1>
<p class="meta">{VOICE_ARTICLE_BYLINE} · <time datetime="{VOICE_ARTICLE_DATE}">3 December 2026</time></p>
<p class="lede">A voice keyboard must know when to listen, when to send, and when to stop. Here is how we separate those decisions.</p>
<h2>Abstract</h2>
<p>Speech input has more than one trust boundary: a point where data or permission moves between components.
SmarType separates local recording, cloud generation, and insertion into the active text field.
This keeps a tap on Check distinct from both recording and permission to insert a result.</p>
<nav class="toc" aria-label="In this article"><ol>
<li><a href="#audio-path">The audio path</a></li><li><a href="#instructions">Message or instruction?</a></li>
<li><a href="#limits">Limits and cancellation</a></li><li><a href="#conclusion">What this design buys us</a></li>
</ol></nav>
<section id="audio-path"><h2>The audio path</h2>
<p>An input method editor, or IME, is Android's keyboard service.
Our IME keeps microphone capture separate from the request that produces finished text.
Password and incognito fields block AI dictation before recording starts.</p>
<figure class="doc-inline">
<svg viewBox="0 0 480 580" width="480" height="580" style="max-width:100%;height:auto" role="img" aria-labelledby="audio-path-caption">
<desc>Four steps: check privacy and permission; record locally; submit only on Check; verify authority before insertion.</desc>
<g fill="var(--surface)" stroke="var(--line)">
<rect x="1" y="1" width="478" height="104" rx="16"/><rect x="1" y="159" width="478" height="104" rx="16"/>
<rect x="1" y="317" width="478" height="104" rx="16"/><rect x="1" y="475" width="478" height="104" rx="16"/>
</g>
<g fill="none" stroke="var(--accent)" stroke-width="2">
<path d="M240 110v42m-7-8 7 8 7-8"/><path d="M240 268v42m-7-8 7 8 7-8"/><path d="M240 426v42m-7-8 7 8 7-8"/>
</g>
<g fill="currentColor" font-size="22" text-anchor="middle">
<text x="240" y="43">1. Privacy and permission</text><text x="240" y="78">Password or incognito: blocked</text>
<text x="240" y="201">2. Record on the phone</text><text x="240" y="236">Up to 60 seconds in memory</text>
<text x="240" y="359">3. Check sends audio</text><text x="240" y="394">Server prompt + AI provider</text>
<text x="240" y="517">4. Verify before insertion</text><text x="240" y="552">Current authority + captured field</text>
</g></svg>
<figcaption id="audio-path-caption">The audio path: each arrow has a separate gate. Delete exits the local recording step without submission.</figcaption>
</figure>
<p>The recorder keeps audio in memory for up to 60 seconds.
The user can pause while speaking without a silence timer submitting the recording.
Check ends capture and starts submission. The session checks current permission and privacy before it sends audio.</p>
<div class="cmp-scroll" tabindex="0" role="region" aria-label="Voice architecture responsibilities">
<table class="cmp-table"><caption>What each layer decides</caption><thead><tr><th scope="col">Layer</th><th scope="col">Responsibility</th><th scope="col">Why it is separate</th></tr></thead><tbody>
<tr><th scope="row">Recorder</th><td>Bound capture to 60 seconds. Keep audio in memory.</td><td>Recording alone does not submit audio.</td></tr>
<tr><th scope="row">Session</th><td>Check authority before submission and insertion.</td><td>A previous permission check is not permanent permission.</td></tr>
<tr><th scope="row">Server prompt</th><td>Separate the intended message from spoken editing instructions.</td><td>Composition is not the same task as verbatim transcription.</td></tr>
<tr><th scope="row">Editor</th><td>Use the captured insertion position only when validation succeeds.</td><td>A result must not enter an unrelated text field.</td></tr>
</tbody></table></div>
<p>After generation, the session checks local editing authority again.
If insertion is no longer allowed, it does not force the text into the field.
This matters when the user changes apps or the keyboard loses access during a request.</p>
</section>
<section id="instructions"><h2>Message or instruction?</h2>
<p>Speech can contain both a message and a request about how to write it.
The server prompt asks the model to apply explicit editing, tone, formatting, or output-language instructions.
It also tells the model to keep quoted instructions and instructions addressed to the recipient as message content.</p>
<div class="arch-card doc-inline"><span class="arch-tag">One prompt example</span>
<p><strong>Spoken:</strong> {E(VOICE_EX_FORMAL_IN)}</p><p><strong>Expected message:</strong> {E(VOICE_EX_FORMAL_OUT)}</p></div>
<p>By contrast, the quoted words in <q>She said, &quot;Make it formal.&quot;</q> remain part of the message.
These are prompt rules, not a guarantee of perfect output. Review the finished text before you send it to someone.</p>
<p>The <a href="/voice-typing-keyboard">voice typing page</a> shows spoken editing and translation examples without this engineering detail.</p>
</section>
<section id="limits"><h2>Limits and cancellation</h2>
<p><strong>Delete before Check discards the local recording.</strong>
Recorder cleanup overwrites its working buffers. It does not write a recording file.
However, closing after submission cannot recall audio already sent. The submitted request can still finish.</p>
<div class="cmp-scroll" tabindex="0" role="region" aria-label="Voice cancellation states">
<table class="cmp-table"><caption>Cancellation depends on the current state</caption><thead><tr><th scope="col">State</th><th scope="col">User action</th><th scope="col">Result</th></tr></thead><tbody>
<tr><th scope="row">Recording, before Check</th><td>Delete</td><td>Stop capture and discard local recording without submission.</td></tr>
<tr><th scope="row">Preparing, not yet submitted</th><td>Close</td><td>Cancel preparation and discard local capture.</td></tr>
<tr><th scope="row">Request already submitted</th><td>Close</td><td>Detach the result from automatic insertion. Submitted processing can still finish.</td></tr>
</tbody></table></div>
<p>Offline or exhausted AI access can hand voice input to an available Android system provider.
That is a different service with its own privacy terms, not an offline version of SmarType's AI pipeline.</p>
<p>See <a href="/privacy-architecture">privacy architecture</a> for the broader data boundary.
The distinction matters: local recording, a submitted cloud request, and account data are different things.</p>
</section>
<section><h2>Checks that shape this design</h2>
<p>Three rules guide this implementation. They describe the data path, not a latency or accuracy benchmark.</p>
<ul><li>Recording alone must not submit audio.</li>
<li>A lost permission or changed private-field state must block unauthorized submission and insertion.</li>
<li>Closing a submitted request must not imply that the server recalled it.</li></ul>
</section>
<section id="conclusion"><h2>What this design buys us</h2>
<p>The design keeps permission to record, send, and insert as separate decisions.
Try the examples, then review the result in your own message.
The main limit remains clear: Delete can discard local capture, but it cannot recall an already submitted request.</p>
<p><a href="/compare">Compare SmarType's features</a> before you choose a keyboard.
For browser examples, try the <a href="/polite-whatsapp-rewriter">Polite WhatsApp rewriter</a>,
the <a href="/ai-tone-translator">AI tone translator</a>, or <a href="/rough-notes-to-neat-list">Rough notes to neat list</a>.
These browser tools do not record your voice.</p>
</section>
<section class="cta-strip"><div><h2>Speak, then choose Check</h2><p>Try voice dictation in the Android keyboard.</p></div>
{play_button(page_campaign(VOICE_ARTICLE_SLUG))}</section>
</article>"""
    schema = [
        {"@type": "Article", "headline": VOICE_ARTICLE_TITLE, "description": description,
         "mainEntityOfPage": url, "url": url, "datePublished": VOICE_ARTICLE_DATE, "dateModified": VOICE_ARTICLE_DATE,
         "author": {"@type": "Organization", "name": VOICE_ARTICLE_BYLINE, "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "SmarType", "url": SITE + "/"},
         "image": SITE + "/assets/og.png", "inLanguage": "en"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog"},
            {"@type": "ListItem", "position": 3, "name": "Voice dictation", "item": url},
        ]},
    ]
    return page(VOICE_ARTICLE_SLUG, VOICE_ARTICLE_TITLE + " · SmarType", description, body, schema=schema, og_type="article")


def notfound():
    return page("404.html", "Page not found · SmarType", "This page doesn't exist.",
                f'<div class="wrap doc contact">{art("art_empty_notes", 200)}<h1>Page not found</h1><p class="lede"><a href="/">Go to the home page</a>.</p></div>')


def robots_txt():
    bots = ("*", "Googlebot", "Bingbot", "OAI-SearchBot", "GPTBot", "ClaudeBot", "PerplexityBot", "Applebot-Extended")
    rules = "\n\n".join(f"User-agent: {b}\nAllow: /" for b in bots)
    return f"{rules}\n\nSitemap: https://smartype.in/sitemap.xml\n"


def sitemap_xml(pages):
    urls = "".join(
        f"<url><loc>https://smartype.in/{p.replace('.html', '') if p != 'index.html' else ''}</loc><lastmod>{UPDATED}</lastmod></url>"
        for p in pages if p not in ("404.html", "custom-style.html", "invite.html")
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


def llms_txt():
    return f"""# SmarType

> SmarType is a private Android AI keyboard (Android 8.0+, package `bha.keys.smartype`) with one-tap polite tone rewrite, 50+ global and Indian typing layouts, AI translation into 21 languages, 60-second voice typing with spoken editing/tone/translation instructions that return only the finished text, and Quick Notes.

- Google Play listing: {PLAY_STORE_URL}
- LinkedIn: {LINKEDIN_URL}
- Instagram: {INSTAGRAM_URL}
- Support: mailto:{SUPPORT}

## Key Facts

- **One-tap tone rewrite:** 22 built-in styles (Grammar fix, Polite, Professional, Casual, Simple, Empathetic, Firm, and 15 more) plus custom styles, with up to 4 pinned chips on the top bar.
- **50+ typing layouts and 21-language AI translation:** Globe-key typing across 50+ global and Indian layouts (including English, Hindi, Telugu, Tamil, Bengali, and Urdu), separate from AI translation. In-keyboard AI Translate auto-detects source text and outputs 21 languages: {LLMS_TRANSLATE}. Users add the languages they use as one-tap chips; English is always offered.
- **Voice typing and spoken instructions:** Records up to 60 seconds in memory and keeps listening through pauses. Users can speak editing, tone, or translation instructions right after their message (for example, “{VOICE_EX_FORMAL_IN}” → “{VOICE_EX_FORMAL_OUT}”, or “{VOICE_EX_HINDI_IN}” → “{VOICE_EX_HINDI_OUT}”), and Check returns only the finished text; Cancel/Delete discards audio immediately on the phone, and Android system voice input serves as the offline or out-of-tries fallback.
- **Quick Notes:** In-keyboard scratchpad and movable floating note window over any app, with optional AI polish and undo.
- **Stickers and GIFs:** Offline built-in SmarType mascot stickers (shown first when opening the Stickers tab) plus default-enabled cloud GIFs and reaction stickers powered by KLIPY (`api.klipy.com`) when opening GIFs, tapping a cloud reaction chip in Stickers, or submitting a query in the isolated `Search KLIPY` box (`24 MB` local cache, excluded from Android backup). Requests send the reaction chip or `Search KLIPY` query (or trending request), device or app language and country code, a medium content-safety filter, a generic app identifier, media-format and pagination parameters, and SmarType's partner credential—never host-app chat text, clipboard items, or Google account details. Cloud media is blocked in password fields, incognito mode, private fields, and while the phone is locked, and can be turned off anytime in `Settings → Emojis` (`Cloud GIFs & stickers (KLIPY)`).
- **On-device and password privacy:** Everyday keystrokes, glide trails, in-memory learned word suggestions, clipboard items (masking items flagged sensitive by Android 13+ or copied/cut with SmarType in password or incognito fields, and periodically removing unpinned sensitive items older than 20 seconds by default), and Quick Notes text stay on the phone and are excluded from Android backup; settings, custom styles, personal dictionary, and custom themes (including any theme photo and installed keyboard extensions) stay local unless Android backup or device transfer is enabled on the phone (none are sent to SmarType's servers). Password and incognito fields turn off AI actions, AI voice dictation, and cloud GIFs and stickers; password fields also turn off composing, autocorrect, and glide typing, and disable the password-row microphone. Message text or voice is sent encrypted over HTTPS to Google Firebase and Gemini (guarded by Firebase App Check with Google Play Integrity) only when the user taps an AI action; prompts and audio are not stored after the request and are not used to train models.
- **Plans:** Everyday typing is free without an account; signing in with Google gives free AI tries, and Premium is sold through Google Play.

## Pages

- [SmarType Home](https://smartype.in/): Overview of Rewrite, 21-language Translate, 50+ typing layouts, spoken-instruction Voice typing, Quick Notes, and privacy.
- [Languages & AI Translation](https://smartype.in/languages): 50+ global and Indian typing layouts (including Hindi, Telugu, Tamil, Bengali, and Urdu) clearly distinguished from the 21 AI translation target languages.
- [SmarType vs Gboard vs SwiftKey vs Grammarly](https://smartype.in/compare): Side-by-side comparison across tone rewrite, 50+ typing layouts vs 21-language AI translation, spoken voice instructions, Quick Notes, and password privacy.
- [Privacy Architecture](https://smartype.in/privacy-architecture): What stays on the phone, what switches off in password fields, and what connects when you use AI or cloud GIFs.
- [Voice Typing Keyboard](https://smartype.in/voice-typing-keyboard): 60-second speech-to-text preview with spoken editing, tone, and 21-language translation instructions returning only finished text, immediate Delete discard, password and incognito block, and zero transcript retention.
- [Android Keyboard Guides & Engineering Blog](https://smartype.in/blog): Fact-checked Android keyboard buyer guides and engineering articles about SmarType's architecture and design limits.
- [Best AI Keyboard Apps for Android in 2027](https://smartype.in/blog/best-ai-keyboard-apps-for-android-2027): Side-by-side guide comparing SmarType, Gboard, Microsoft SwiftKey, Grammarly, CleverType, and Wispr Flow across tone rewrite, voice dictation, languages, and privacy.
- [Best Keyboard Apps for Android in 2027](https://smartype.in/blog/best-keyboard-apps-for-android-2027): General Android keyboard buyer guide covering glide typing, offline privacy, multilingual layouts, voice dictation, and optional AI tools.
- [Best Grammarly Keyboard Alternatives for Android](https://smartype.in/blog/best-grammarly-keyboard-alternatives-android): Alternatives to Grammarly's English-first floating writing widget for Android users who want one-tap tone chips, 50+ layouts, Roman-script preservation, 21-language translation, and voice dictation.
- [Best Voice Typing Keyboards for Android](https://smartype.in/blog/best-voice-typing-keyboards-for-android): Detailed comparison of SmarType's 60-second Check/Delete voice dictation, Wispr Flow's Android 13+ floating bubble, Gboard, SwiftKey, and CleverType.
- [Best Multilingual and Roman-Script AI Keyboards for Android](https://smartype.in/blog/best-multilingual-roman-script-ai-keyboard-android): Guide to typing and dictating in Roman script (Hinglish, Marathi, Tamil, Telugu, Bengali, Urdu, Indonesian, Spanish) and native scripts across 50+ layouts and 21 AI translation targets.
- [Voice Dictation Architecture](https://smartype.in/blog/voice-dictation-architecture): How local 60-second recording, spoken instructions, and insertion checks fit together. Delete before Check discards local recording; closing after submission cannot recall audio already sent.
- [Polite WhatsApp Message Rewriter](https://smartype.in/polite-whatsapp-rewriter): Interactive browser showcase of Polite, Professional, Empathetic, and Firm chat rewrites.
- [AI Tone Translator](https://smartype.in/ai-tone-translator): Interactive English-to-Hindi, English-to-Portuguese, English-to-Indonesian, English-to-Spanish, Arabic-to-English, and French-to-English tone translator preview across SmarType's 21 translation targets.
- [Rough-Notes-to-Neat-List Formatter](https://smartype.in/rough-notes-to-neat-list): Local in-browser list, checklist, and table formatter paired with SmarType Format and Quick Notes.
- [Shared Custom Style Preview](https://smartype.in/custom-style): Stateless URL-fragment preview page for shared custom AI writing styles (`name` up to 50 chars, `prompt` up to 150 chars) with one-tap Android sheet pre-fill.
- [Personal Invite](https://smartype.in/invite): Value-neutral referral invite landing page (`#c=<CODE>` or `?c=<CODE>`) that forwards the invite code to Google Play or opens SmarType on Android to unlock bonus free AI tries together after sign-in and keyboard setup.
- [Privacy Policy](https://smartype.in/privacy): Full data handling and account deletion instructions (`https://smartype.in/privacy#choices`).
- [Help & FAQ](https://smartype.in/help): Setup, AI features, 50+ typing layouts vs 21 translation languages, spoken voice instructions, and billing answers.
- [Terms of Service](https://smartype.in/terms): Service and Google Play subscription terms.
- [Contact](https://smartype.in/contact): Support and account deletion contact (`{SUPPORT}`).
"""


# ---------- build ----------

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for d in ("assets/art", "assets/shots"):
        os.makedirs(os.path.join(OUT, d))
    for f in os.listdir(os.path.join(DESIGN, "brand/web")):
        shutil.copy(os.path.join(DESIGN, "brand/web", f), os.path.join(OUT, "assets", f))
    for f in ("lockup-ink.svg", "lockup-porcelain.svg"):
        shutil.copy(os.path.join(DESIGN, "brand/svg", f), os.path.join(OUT, "assets", f))
    for n in ILLUSTRATIONS:
        for suf in ("", "-dark"):
            shutil.copy(os.path.join(DESIGN, f"illustrations/svg/{n}{suf}.svg"), os.path.join(OUT, f"assets/art/{n}{suf}.svg"))
    for f in ("01-ai-open.png", "02-tr-open.png", "03-vo-listen.png", "09-privacy.png"):
        shutil.copy(os.path.join(DESIGN, "store/en", f), os.path.join(OUT, "assets/shots", f))
    shutil.copy(os.path.join(DESIGN, "store/en/feature-a.png"), os.path.join(OUT, "assets/og.png"))
    shutil.copy(os.path.join(WEB, "tools/site.css"), os.path.join(OUT, "assets/site.css"))
    os.makedirs(os.path.join(OUT, "assets/js"))
    for f in ("gsap.min.js", "ScrollTrigger.min.js"):
        shutil.copy(os.path.join(WEB, "tools/vendor", f), os.path.join(OUT, "assets/js", f))
    for f in ("site.js", "home.js", "tools.js"):
        shutil.copy(os.path.join(WEB, "tools", f), os.path.join(OUT, "assets/js", f))
    pages = {"index.html": home(), "languages.html": languages_page(), "compare.html": compare(), "privacy-architecture.html": privacy_architecture(),
             "voice-typing-keyboard.html": voice_typing_keyboard(),
             "blog.html": blog(), VOICE_ARTICLE_SLUG: voice_dictation_article(),
             **buyer_guide_articles(),
             "polite-whatsapp-rewriter.html": polite_whatsapp_rewriter(),
             "ai-tone-translator.html": ai_tone_translator(),
             "rough-notes-to-neat-list.html": rough_notes_to_neat_list(),
             "custom-style.html": custom_style_preview(),
             "invite.html": invite_preview(),
             "privacy.html": privacy(), "terms.html": terms(), "help.html": help_page(),
             "contact.html": contact(), "404.html": notfound()}
    for name, text in pages.items():
        path = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    with open(os.path.join(OUT, "vercel.json"), "w", encoding="utf-8") as fh:
        fh.write('{\n  "cleanUrls": true,\n  "trailingSlash": false\n}\n')
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(robots_txt())
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(sitemap_xml(pages))
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as fh:
        fh.write(llms_txt())
    print("website written to", OUT)


if __name__ == "__main__":
    main()

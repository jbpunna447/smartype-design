"""Verification tests for web/tools/build.py and generated web/site/ output."""
import html
import json
import os
import re
import subprocess
import sys
import unittest
import urllib.parse
import xml.etree.ElementTree as ET

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.dirname(TOOLS_DIR)
REPO_DIR = os.path.dirname(WEB_DIR)
SITE_DIR = os.path.join(WEB_DIR, "site")
FASTLANE_ANDROID_DIR = os.path.join(REPO_DIR, "fastlane", "metadata", "android")

BANNED_PUBLIC_TERMS = (
    "florisboard",
    "patrickgold",
    "byok",
    "bring your own key",
    "own key",
    "personal key",
    "personal api key",
    "api key",
    "translate to telugu",
    "translate into telugu",
    "translate to tamil",
    "translate into tamil",
    "skipping sensitive",
    "skipping items android marks",
    "skipping android sensitive",
    "skips content android marks",
    "auto-cleans unpinned ones",
    "word learning",
    "शब्द सीखना",
    "పద అభ్యాసం",
    "சொல் கற்றல்",
    "password and incognito fields turn off composing",
    "turns off ai, voice dictation, autocorrect",
    "password and incognito fields automatically turn off ai, voice dictation, autocorrect",
)

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import build  # noqa: E402

VERIFIED_VOICE_FORMAL = "Tell the team I need the updated figures by Friday. Make it formal."
VERIFIED_VOICE_HINDI = "The meeting starts at ten. Write it in Hindi."
BUYER_GUIDE_SLUGS = (
    "blog/best-ai-keyboard-apps-for-android-2027.html",
    "blog/best-keyboard-apps-for-android-2027.html",
    "blog/best-grammarly-keyboard-alternatives-android.html",
    "blog/best-voice-typing-keyboards-for-android.html",
    "blog/best-multilingual-roman-script-ai-keyboard-android.html",
)


def load_backend_translation_targets():
    ts_path = os.path.join(REPO_DIR, "functions", "src", "translationTargets.ts")
    with open(ts_path, encoding="utf-8") as fh:
        ts_text = fh.read()
    pairs = re.findall(r'\[\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\]', ts_text)
    return [name for _, name in pairs]


class WebBuildPrivacyTests(unittest.TestCase):
    def test_privacy_page_has_no_draft_banner_and_discloses_ephemeral_voice_dictation(self):
        html_text = build.privacy()
        self.assertNotIn('class="draft"', html_text)
        self.assertIn("Last updated: 25 December 2026", html_text)
        self.assertIn("AI feature actions and stage response times", html_text)
        self.assertIn("AI feature analytics are not recorded in incognito mode, private fields or password fields", html_text)
        self.assertIn("analytics never receive what you type, copy, save or dictate", html_text)
        self.assertNotIn("speech is turned into text on your phone", html_text.lower())
        self.assertIn("60 seconds", html_text)
        self.assertIn("Check", html_text)
        self.assertIn("Google Firebase", html_text)
        self.assertIn("Gemini", html_text)
        self.assertIn("deleted immediately", html_text)
        self.assertIn("don't store them after the request", html_text)
        self.assertIn("don't use them to train models", html_text)
        self.assertIn("system voice input when available", html_text)
        self.assertIn("own privacy terms", html_text)

    def test_privacy_choices_anchor_satisfies_play_account_deletion_disclosure(self):
        html_text = build.privacy()
        m = re.search(r'<section id="choices">.*?</section>', html_text, flags=re.DOTALL)
        self.assertIsNotNone(m, "Missing #choices section required by Play Delete account URL")
        choices = m.group(0)
        self.assertIn("SmarType", choices)
        self.assertIn("mailto:contact@smartype.in", choices)
        self.assertIn("30 days", choices)
        for required_term in (
            "account ID",
            "name",
            "email address",
            "profile photo",
            "sign-in dates",
            "AI usage",
            "subscription status",
            "Google Play",
            "phone",
        ):
            self.assertIn(required_term, choices)
        self.assertNotIn("typing, suggestions and voice still work", choices.lower())

    def test_privacy_architecture_help_and_llms_disclose_klipy_cloud_media_and_opt_out(self):
        privacy_html = build.privacy()
        arch_html = build.privacy_architecture()
        help_html = build.help_page()
        compare_html = build.compare()
        llms_text = build.llms_txt()

        self.assertIn('href="#media"', privacy_html)
        media_match = re.search(r'<section id="media">.*?</section>', privacy_html, flags=re.DOTALL)
        self.assertIsNotNone(media_match, "Missing #media section in privacy()")
        media_section = media_match.group(0)
        for required_term in (
            "<h2>Stickers and GIFs</h2>",
            "offline",
            "KLIPY",
            "api.klipy.com",
            "Search KLIPY",
            "device or app language and country code",
            "media-format",
            "24 MB",
            "Android backup",
            "password fields",
            "incognito mode",
            "private fields",
            "locked",
            "Cloud GIFs &amp; stickers (KLIPY)",
            "Settings → Emojis",
        ):
            self.assertIn(required_term, media_section)

        sharing_match = re.search(r'<section id="sharing">.*?</section>', privacy_html, flags=re.DOTALL)
        self.assertIsNotNone(sharing_match)
        self.assertIn("KLIPY", sharing_match.group(0))

        choices_match = re.search(r'<section id="choices">.*?</section>', privacy_html, flags=re.DOTALL)
        self.assertIsNotNone(choices_match)
        self.assertIn("Cloud GIFs &amp; stickers (KLIPY)", choices_match.group(0))
        self.assertIn("Settings → Emojis", choices_match.group(0))

        for required_arch in ("KLIPY", "Search KLIPY", "Settings → Emojis", "cloud GIFs"):
            self.assertIn(required_arch, arch_html)
        self.assertNotIn("When you tap an AI button", arch_html)
        self.assertNotIn("text is sent only when you tap AI", arch_html)

        self.assertNotIn("nothing is sent unless you tap an AI button", compare_html)
        self.assertIn("cloud GIFs", compare_html)

        self.assertNotIn("sending only the reaction chip or Search KLIPY query", help_html)
        for required_help in (
            "KLIPY",
            "Search KLIPY",
            "device or app language and country code",
            "content-safety filter",
            "generic app identifier",
            "media-format",
            "Cloud GIFs &amp; stickers (KLIPY)",
            "Settings → Emojis",
        ):
            self.assertIn(required_help, help_html)
        for required_llms in ("KLIPY", "api.klipy.com", "Search KLIPY", "Cloud GIFs & stickers (KLIPY)", "Settings → Emojis"):
            self.assertIn(required_llms, llms_text)

        for surface in (privacy_html, arch_html, help_html, llms_text):
            self.assertNotIn("when you open Stickers", surface)
            self.assertNotIn("open the Stickers or GIFs tabs", surface)
            self.assertNotIn("Settings → Media", surface)
            self.assertNotIn("Settings -> Media", surface)
            self.assertNotIn("api key", surface.lower())

    def test_help_home_and_terms_align_with_cloud_voice_and_signin(self):
        help_html = build.help_page()
        home_html = build.home()
        terms_html = build.terms()

        self.assertNotIn("speech is turned into text on your phone", help_html.lower())
        self.assertIn("SmarType sends audio only when you use SmarType AI voice typing and tap Check", help_html)
        self.assertIn("60 seconds", help_html)
        self.assertIn("system voice input when available", help_html)
        self.assertIn("own privacy terms", help_html)
        self.assertNotIn("typing, suggestions and voice work without one", help_html.lower())
        self.assertNotIn("speech becomes text on your phone", home_html.lower())
        self.assertNotIn("speech to text on your phone", home_html.lower())
        self.assertNotIn("typing, suggestions and voice work without an account", home_html.lower())
        self.assertIn("Typing and suggestions work without an account.", home_html)
        self.assertIn("system voice", home_html.lower())
        self.assertIn("home.js", home_html)
        self.assertIn("site.js", home_html)
        self.assertNotIn('class="draft"', terms_html)
        self.assertIn("Last updated: 18 November 2026", terms_html)
        self.assertIn("text or voice audio", terms_html.lower())

    def test_play_buttons_link_to_play_store_without_coming_soon(self):
        self.assertTrue(hasattr(build, "voice_typing_keyboard"), "Missing voice_typing_keyboard() in build.py")
        self.assertTrue(hasattr(build, "buyer_guide_articles"), "Missing buyer_guide_articles() in build.py")
        canonical_play_url = "https://play.google.com/store/apps/details?id=bha.keys.smartype"
        pages = {
            "index.html": (build.home(), 4),
            "compare.html": (build.compare(), 4),
            "languages.html": (build.languages_page(), 4),
            "privacy-architecture.html": (build.privacy_architecture(), 4),
            "polite-whatsapp-rewriter.html": (build.polite_whatsapp_rewriter(), 4),
            "ai-tone-translator.html": (build.ai_tone_translator(), 4),
            "rough-notes-to-neat-list.html": (build.rough_notes_to_neat_list(), 4),
            "voice-typing-keyboard.html": (build.voice_typing_keyboard(), 4),
            "blog.html": (build.blog(), 3),
            "blog/voice-dictation-architecture.html": (build.voice_dictation_article(), 3),
            **{slug: (doc, 3) for slug, doc in build.buyer_guide_articles().items()},
            "custom-style.html": (build.custom_style_preview(), 4),
            "invite.html": (build.invite_preview(), 4),
            "privacy.html": (build.privacy(), 2),
            "terms.html": (build.terms(), 2),
            "help.html": (build.help_page(), 2),
            "contact.html": (build.contact(), 2),
            "404.html": (build.notfound(), 2),
        }
        anchor_re = re.compile(
            r'<a\s+class="(?P<cls>btn key[^"]*)"\s+href="(?P<href>[^"]+)"[^>]*>(?P<body>.*?)</a>',
            flags=re.DOTALL,
        )
        for name, (html_text, expected_count) in pages.items():
            with self.subTest(page=name):
                campaign = "home" if name == "index.html" else name[:-5]
                expected_ref = urllib.parse.quote(
                    f"utm_source=smartype_web&utm_medium=cta&utm_campaign={campaign}",
                    safe="",
                )
                expected_url = f"{canonical_play_url}&referrer={expected_ref}"
                # Google Play is live: no Play button may say "coming soon". Only the iPhone badge (not a link) may.
                without_iphone_badge = re.sub(r'<span class="btn soon".*?</span></span>', "", html_text, flags=re.DOTALL)
                self.assertNotIn("coming soon", without_iphone_badge.lower(), f"Unexpected 'coming soon' in {name}")
                for badge in re.findall(r'<span class="btn soon".*?</span></span>', html_text, flags=re.DOTALL):
                    self.assertIn("App Store for iPhone", badge)
                    self.assertNotIn("href", badge)
                self.assertNotIn("aria-disabled", html_text.lower(), f"Unexpected 'aria-disabled' in {name}")
                matches = [m for m in anchor_re.finditer(html_text) if "play-chip" in m.group("body")]
                self.assertEqual(len(matches), expected_count)
                for m in matches:
                    self.assertEqual(html.unescape(m.group("href")), expected_url)
                self.assertEqual(build.page_campaign(name), campaign)
                self.assertEqual(build.play_store_cta_url(campaign), expected_url)
                labels = [re.sub(r"<[^>]+>", "", m.group("body")).strip() for m in matches]
                self.assertEqual(labels[0], "Google Play")
                for full_label in labels[1:]:
                    self.assertEqual(full_label, "Get it on Google Play")

        ld_blocks = [
            json.loads(raw)
            for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', pages["index.html"][0])
        ]
        app_ld = next(obj for obj in ld_blocks if obj.get("@type") == "MobileApplication")
        org_ld = next(obj for obj in ld_blocks if obj.get("@type") == "Organization")
        self.assertEqual(app_ld["downloadUrl"], canonical_play_url)
        self.assertEqual(app_ld["installUrl"], canonical_play_url)
        self.assertEqual(
            org_ld["sameAs"],
            [
                canonical_play_url,
                "https://www.linkedin.com/company/smartype-ai",
                "https://www.instagram.com/_smartype",
            ],
        )
        self.assertIn(f"- Google Play listing: {canonical_play_url}\n", build.llms_txt())

    def test_no_internal_html_hrefs_remain(self):
        html_files = sorted(
            os.path.relpath(os.path.join(root, f), SITE_DIR)
            for root, _, files in os.walk(SITE_DIR) for f in files if f.endswith(".html")
        )
        self.assertGreaterEqual(len(html_files), 13)
        for fname in html_files:
            with open(os.path.join(SITE_DIR, fname), encoding="utf-8") as fh:
                content = fh.read()
            internal_hrefs = re.findall(r'href="(/[^"]*)"', content)
            self.assertTrue(internal_hrefs, f"Expected internal hrefs in {fname}")
            for href in internal_hrefs:
                self.assertNotIn(".html", href, f"Internal .html href {href!r} remained in {fname}")
        with open(os.path.join(SITE_DIR, "llms.txt"), encoding="utf-8") as fh:
            llms_text = fh.read()
        self.assertNotIn(".html", llms_text)
        self.assertNotIn("31", llms_text)
        self.assertIn("21 languages", llms_text)
        self.assertEqual(build.href_path("index.html"), "/")
        self.assertEqual(build.href_path("compare.html"), "/compare")

    def test_active_nav_marks_clean_url_current(self):
        compare_html = build.compare()
        help_html = build.help_page()
        home_html = build.home()
        self.assertIn('<a href="/compare" class="on" aria-current="page">Compare</a>', compare_html)
        self.assertNotIn('aria-current="page">Help</a>', compare_html)
        self.assertIn('<a href="/help" class="on" aria-current="page">Help</a>', help_html)
        self.assertNotIn('aria-current="page"', home_html)

    def test_vercel_insights_and_url_sanitizer_in_head(self):
        html_files = sorted(
            os.path.relpath(os.path.join(root, f), SITE_DIR)
            for root, _, files in os.walk(SITE_DIR) for f in files if f.endswith(".html")
        )
        self.assertIn(os.path.join("blog", "voice-dictation-architecture.html"), html_files)
        sanitizer_script = None
        for fname in html_files:
            with open(os.path.join(SITE_DIR, fname), encoding="utf-8") as fh:
                content = fh.read()
            head_match = re.search(r"<head>(.*?)</head>", content, flags=re.DOTALL)
            self.assertIsNotNone(head_match, f"Missing <head> in {fname}")
            head = head_match.group(1)
            insights_tag = '<script defer src="/_vercel/insights/script.js"></script>'
            self.assertIn(insights_tag, head, f"Missing Vercel Insights script in {fname}")
            va_match = re.search(
                r"<script>(window\.va=.*?beforeSend.*?)</script>\s*" + re.escape(insights_tag),
                head,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(va_match, f"Missing beforeSend URL sanitizer before Vercel Insights in {fname}")
            sanitizer_script = va_match.group(1)

        probe = r"""
const vm = require("vm");
const code = process.argv[1];
const sandbox = { window: {}, location: { origin: "https://smartype.in" }, URL, Object, Array };
vm.runInNewContext(code, sandbox);
const entry = (sandbox.window.vaq || []).find((args) => args[0] === "beforeSend");
if (!entry || typeof entry[1] !== "function") {
  throw new Error("beforeSend hook not registered on window.vaq");
}
const fn = entry[1];
const out = {
  styleHash: fn({ type: "pageview", url: "https://smartype.in/custom-style#n=MyStyle&p=SecretPrompt" }),
  styleQuery: fn({ type: "pageview", url: "https://smartype.in/custom-style?n=MyStyle&p=SecretPrompt&utm_source=share" }),
  styleSlash: fn({ type: "pageview", url: "https://smartype.in/custom-style/?n=MyStyle&p=SecretPrompt" }),
  styleLegacyHtml: fn({ type: "pageview", url: "https://smartype.in/custom-style.html?n=MyStyle&p=SecretPrompt" }),
  inviteHash: fn({ type: "pageview", url: "https://smartype.in/invite#c=K7P4M9X2" }),
  inviteQuery: fn({ type: "pageview", url: "https://smartype.in/invite?c=K7P4M9X2&utm_source=whatsapp" }),
  inviteSlash: fn({ type: "pageview", url: "https://smartype.in/invite/?c=K7P4M9X2" }),
  inviteLegacyHtml: fn({ type: "pageview", url: "https://smartype.in/invite.html?c=K7P4M9X2&utm_medium=share_sheet" }),
  utmKeptOtherStripped: fn({ type: "pageview", url: "https://smartype.in/compare?utm_source=gsc&utm_campaign=seo&q=private+text#pricing" }),
  malformedDropped: fn({ type: "pageview", url: "http://[::1" }),
};
process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(["node", "-e", probe, sanitizer_script], check=True, capture_output=True, text=True)
        res = json.loads(proc.stdout)
        self.assertEqual(res["styleHash"]["url"], "https://smartype.in/custom-style")
        self.assertEqual(res["styleQuery"]["url"], "https://smartype.in/custom-style")
        self.assertEqual(res["styleSlash"]["url"], "https://smartype.in/custom-style/")
        self.assertEqual(res["styleLegacyHtml"]["url"], "https://smartype.in/custom-style.html")
        self.assertEqual(res["inviteHash"]["url"], "https://smartype.in/invite")
        self.assertEqual(res["inviteQuery"]["url"], "https://smartype.in/invite")
        self.assertEqual(res["inviteSlash"]["url"], "https://smartype.in/invite/")
        self.assertEqual(res["inviteLegacyHtml"]["url"], "https://smartype.in/invite.html")
        self.assertEqual(
            res["utmKeptOtherStripped"]["url"],
            "https://smartype.in/compare?utm_source=gsc&utm_campaign=seo",
        )
        self.assertIsNone(res["malformedDropped"])

    def test_mobile_menu_nav_link_selector_excludes_play_button(self):
        with open(os.path.join(TOOLS_DIR, "site.css"), encoding="utf-8") as css_fh:
            css_text = css_fh.read()
        self.assertIn(".menu a:not(.btn)", css_text)
        self.assertNotRegex(css_text, r"\.menu\s+a\s*\{")

    def test_shared_footer_includes_official_social_links(self):
        linkedin_url = "https://www.linkedin.com/company/smartype-ai"
        instagram_url = "https://www.instagram.com/_smartype"
        html_files = sorted(
            os.path.relpath(os.path.join(root, f), SITE_DIR)
            for root, _, files in os.walk(SITE_DIR)
            for f in files
            if f.endswith(".html")
        )
        self.assertEqual(len(html_files), 22)
        foot_nav_re = re.compile(
            r'<footer class="foot">.*?<nav class="foot-links" aria-label="Footer">(.*?)</nav>.*?</footer>',
            flags=re.DOTALL,
        )
        for fname in html_files:
            with open(os.path.join(SITE_DIR, fname), encoding="utf-8") as fh:
                content = fh.read()
            nav_match = foot_nav_re.search(content)
            self.assertIsNotNone(nav_match, f"Missing footer nav in {fname}")
            nav_html = nav_match.group(1)
            headings = [html.unescape(h) for h in re.findall(r"<h2>(.*?)</h2>", nav_html)]
            self.assertEqual(
                headings,
                ["Product", "Free tools", "Privacy & legal", "Social"],
                f"Unexpected footer column headings in {fname}: {headings}",
            )
            self.assertIn(
                f'<div><h2>Social</h2><a href="{linkedin_url}" rel="noopener noreferrer">LinkedIn</a>'
                f'<a href="{instagram_url}" rel="noopener noreferrer">Instagram</a></div>',
                nav_html,
                f"Missing Social links block in {fname}",
            )
        with open(os.path.join(TOOLS_DIR, "site.css"), encoding="utf-8") as css_fh:
            css_text = css_fh.read()
        self.assertIn("grid-template-columns: repeat(4, auto);", css_text)
        self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr));", css_text)

    def test_generated_site_matches_builder_and_contains_only_smartype_emails(self):
        self.assertTrue(hasattr(build, "voice_typing_keyboard"), "Missing voice_typing_keyboard() in build.py")
        self.assertTrue(hasattr(build, "buyer_guide_articles"), "Missing buyer_guide_articles() in build.py")
        expected_pages = {
            "index.html": build.home(),
            "compare.html": build.compare(),
            "languages.html": build.languages_page(),
            "privacy-architecture.html": build.privacy_architecture(),
            "polite-whatsapp-rewriter.html": build.polite_whatsapp_rewriter(),
            "ai-tone-translator.html": build.ai_tone_translator(),
            "rough-notes-to-neat-list.html": build.rough_notes_to_neat_list(),
            "voice-typing-keyboard.html": build.voice_typing_keyboard(),
            "blog.html": build.blog(),
            "blog/voice-dictation-architecture.html": build.voice_dictation_article(),
            **build.buyer_guide_articles(),
            "custom-style.html": build.custom_style_preview(),
            "invite.html": build.invite_preview(),
            "privacy.html": build.privacy(),
            "terms.html": build.terms(),
            "help.html": build.help_page(),
            "contact.html": build.contact(),
            "404.html": build.notfound(),
        }
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for filename, expected in expected_pages.items():
            disk_path = os.path.join(SITE_DIR, filename)
            with open(disk_path, encoding="utf-8") as fh:
                actual = fh.read()
            self.assertEqual(actual, expected, f"{filename} on disk is out of sync with build.py")
            for match in email_re.findall(actual):
                self.assertTrue(match.endswith("@smartype.in"), f"Disallowed email {match} in {filename}")
        with open(os.path.join(SITE_DIR, "assets", "site.css"), encoding="utf-8") as css_fh:
            css_text = css_fh.read()
        with open(os.path.join(TOOLS_DIR, "site.css"), encoding="utf-8") as src_css_fh:
            src_css_text = src_css_fh.read()
        self.assertEqual(css_text, src_css_text)
        self.assertIn("scroll-margin-top:", css_text)
        for js_name in ("site.js", "home.js", "tools.js"):
            with open(os.path.join(SITE_DIR, "assets", "js", js_name), encoding="utf-8") as dst_fh, open(
                os.path.join(TOOLS_DIR, js_name), encoding="utf-8"
            ) as src_fh:
                self.assertEqual(dst_fh.read(), src_fh.read(), f"{js_name} on disk is out of sync")
        with open(os.path.join(SITE_DIR, "vercel.json"), encoding="utf-8") as vercel_fh:
            self.assertEqual(vercel_fh.read(), '{\n  "cleanUrls": true,\n  "trailingSlash": false\n}\n')
        for filename, content in expected_pages.items():
            levels = [int(m) for m in re.findall(r"<h([1-6])\b", content)]
            self.assertTrue(levels and levels[0] == 1, f"{filename} must start headings at <h1>, got {levels}")
            for prev_lvl, next_lvl in zip(levels, levels[1:]):
                self.assertLessEqual(
                    next_lvl - prev_lvl, 1,
                    f"{filename} skips heading level from h{prev_lvl} to h{next_lvl}: {levels}",
                )
            for href in re.findall(r'href="(/[^"]*)"', content):
                self.assertFalse(href.startswith("//"), f"Protocol-relative URL {href} disallowed in {filename}")
                if href.startswith("/assets/"):
                    asset_disk = os.path.join(SITE_DIR, href.lstrip("/").split("?", 1)[0])
                    self.assertTrue(os.path.isfile(asset_disk), f"Broken asset {href} in {filename}")
                    continue
                path_part, _, frag = href.partition("#")
                self.assertFalse(path_part.endswith(".html"), f"Expected clean URL without .html, got {href} in {filename}")
                target_name = "index.html" if path_part in ("/", "") else f"{path_part.lstrip('/')}.html"
                self.assertIn(target_name, expected_pages, f"Broken internal link {href} in {filename}")
                if frag:
                    self.assertIn(
                        f'id="{frag}"', expected_pages[target_name],
                        f"Missing anchor #{frag} in {target_name} (linked from {filename})",
                    )
        for root, _, files in os.walk(WEB_DIR):
            for fname in files:
                fpath = os.path.join(root, fname)
                with open(fpath, "rb") as bin_fh:
                    raw = bin_fh.read()
                if b"\x00" in raw:
                    continue
                text = raw.decode("utf-8", errors="ignore")
                for match in email_re.findall(text):
                    if re.search(r"@[0-9]+x\.(png|webp|jpg)$", match, flags=re.IGNORECASE):
                        continue
                    self.assertTrue(match.endswith("@smartype.in"), f"Disallowed email {match} in {fpath}")

    def test_no_byok_or_personal_key_mentions(self):
        for root, _, files in os.walk(SITE_DIR):
            for fname in files:
                fpath = os.path.join(root, fname)
                with open(fpath, "rb") as bin_fh:
                    raw = bin_fh.read()
                if b"\x00" in raw:
                    continue
                lowered = html.unescape(raw.decode("utf-8", errors="ignore")).lower()
                for banned in BANNED_PUBLIC_TERMS:
                    self.assertNotIn(banned, lowered, f"Banned term {banned!r} found in {fpath}")

    def test_comparison_page_covers_five_dimensions(self):
        html_text = build.compare()
        self.assertIn('<link rel="canonical" href="https://smartype.in/compare">', html_text)
        self.assertIn('<meta property="og:url" content="https://smartype.in/compare">', html_text)
        self.assertIn(
            '<div class="cmp-scroll" tabindex="0" role="region" aria-label="Android keyboard comparison">',
            html_text,
        )
        self.assertIn('<th scope="col"', html_text)
        self.assertIn('<th scope="row">', html_text)
        self.assertIn("SmarType vs Gboard vs SwiftKey vs Grammarly", html_text)
        self.assertIn('<th scope="col">Grammarly Android assistant</th>', html_text)
        self.assertIn("existing keyboard", html_text)
        self.assertNotIn("no indic keyboard layouts", html_text.lower())
        for competitor in ("Gboard", "SwiftKey", "Grammarly"):
            self.assertIn(competitor, html_text)
        for term in (
            "Polite",
            "22",
            "Hindi",
            "Telugu",
            "Tamil",
            "21",
            "60 seconds",
            "Check",
            "Quick Notes",
            "floating",
            "password",
            "incognito",
            "/privacy-architecture",
        ):
            self.assertIn(term, html_text)
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, html_text.lower())

    def test_privacy_architecture_page_explains_on_device_boundary(self):
        html_text = build.privacy_architecture()
        privacy_html = build.privacy()
        llms_text = build.llms_txt()
        self.assertIn('<link rel="canonical" href="https://smartype.in/privacy-architecture">', html_text)
        self.assertIn('<meta property="og:url" content="https://smartype.in/privacy-architecture">', html_text)
        self.assertIn("periodically removing unpinned sensitive items older than 20 seconds by default", html_text)
        self.assertIn("periodically removes unpinned sensitive items older than 20 seconds by default", privacy_html)
        self.assertIn(
            "AI feature analytics are not recorded in incognito mode, private fields or password fields, "
            "and analytics never receive what you type, copy, save or dictate.",
            privacy_html,
        )
        self.assertNotIn("It is turned off in incognito mode", privacy_html)
        self.assertIn("periodically removing unpinned sensitive items older than 20 seconds by default", llms_text)
        repo_root = os.path.dirname(WEB_DIR)
        backup_v23 = ET.parse(os.path.join(repo_root, "app/src/main/res/xml/backup_rules.xml")).getroot()
        backup_v31 = ET.parse(os.path.join(repo_root, "app/src/main/res/xml-v31/backup_rules.xml")).getroot()
        expected_backup_set = {
            ("root", "jetpref_datastore"),
            ("file", "ime"),
            ("database", "floris_user_dictionary"),
        }
        v23_set = {(el.attrib["domain"], el.attrib["path"]) for el in backup_v23.findall("include")}
        self.assertEqual(v23_set, expected_backup_set)
        for section in ("cloud-backup", "device-transfer"):
            sec_el = backup_v31.find(section)
            self.assertIsNotNone(sec_el)
            sec_set = {(el.attrib["domain"], el.attrib["path"]) for el in sec_el.findall("include")}
            self.assertEqual(sec_set, expected_backup_set)
        for doc_text in (html_text, privacy_html, llms_text):
            self.assertNotIn("after 20 seconds", doc_text)
            self.assertIn("Android backup", doc_text)
            for backed_up_item in ("settings", "custom styles", "personal dictionary", "custom themes"):
                self.assertIn(backed_up_item, doc_text)
            self.assertNotIn("learned word suggestions, custom styles and settings also stay local unless", doc_text)
            self.assertNotIn("learned words, custom styles, and settings stay local unless", doc_text)
        self.assertIn("What stays on your phone", html_text)
        for term in (
            "keystrokes",
            "clipboard",
            "Quick Notes",
            "without an account",
            "password",
            "incognito",
            "Rewrite",
            "Translate",
            "Format",
            "60 seconds",
            "Check",
            "App Check",
            "Gemini",
            "do not store",
            "train models",
            "/privacy#choices",
        ):
            self.assertIn(term, html_text)
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, html_text.lower())

    def test_citation_files_robots_sitemap_and_llms(self):
        with open(os.path.join(SITE_DIR, "sitemap.xml"), encoding="utf-8") as fh:
            sitemap_disk = fh.read()
        sitemap_root = ET.fromstring(sitemap_disk)
        self.assertEqual(len(sitemap_root), 19)
        buyer_guide_urls = tuple(f"https://smartype.in/{slug[:-5]}" for slug in BUYER_GUIDE_SLUGS)
        for loc in (
            "https://smartype.in/",
            "https://smartype.in/compare",
            "https://smartype.in/languages",
            "https://smartype.in/privacy-architecture",
            "https://smartype.in/polite-whatsapp-rewriter",
            "https://smartype.in/ai-tone-translator",
            "https://smartype.in/rough-notes-to-neat-list",
            "https://smartype.in/voice-typing-keyboard",
            "https://smartype.in/blog",
            "https://smartype.in/blog/voice-dictation-architecture",
            *buyer_guide_urls,
            "https://smartype.in/privacy",
            "https://smartype.in/terms",
            "https://smartype.in/help",
            "https://smartype.in/contact",
        ):
            self.assertIn(f"<loc>{loc}</loc>", sitemap_disk)
        self.assertNotIn("404", sitemap_disk)
        self.assertNotIn("custom-style", sitemap_disk)
        self.assertNotIn("invite", sitemap_disk)

        robots_expected = build.robots_txt()
        with open(os.path.join(SITE_DIR, "robots.txt"), encoding="utf-8") as fh:
            robots_disk = fh.read()
        self.assertEqual(robots_disk, robots_expected)
        for bot in ("Googlebot", "OAI-SearchBot", "GPTBot", "ClaudeBot", "PerplexityBot"):
            self.assertIn(f"User-agent: {bot}", robots_disk)
        self.assertIn("Allow: /", robots_disk)
        self.assertIn("Sitemap: https://smartype.in/sitemap.xml", robots_disk)

        llms_expected = build.llms_txt()
        with open(os.path.join(SITE_DIR, "llms.txt"), encoding="utf-8") as fh:
            llms_disk = fh.read()
        self.assertEqual(llms_disk, llms_expected)
        self.assertTrue(llms_disk.startswith("# SmarType\n"))
        for required in (
            "https://play.google.com/store/apps/details?id=bha.keys.smartype",
            "- LinkedIn: https://www.linkedin.com/company/smartype-ai\n",
            "- Instagram: https://www.instagram.com/_smartype\n",
            "https://smartype.in/compare",
            "https://smartype.in/privacy-architecture",
            "https://smartype.in/polite-whatsapp-rewriter",
            "https://smartype.in/ai-tone-translator",
            "https://smartype.in/rough-notes-to-neat-list",
            "https://smartype.in/voice-typing-keyboard",
            "https://smartype.in/blog",
            "https://smartype.in/blog/voice-dictation-architecture",
            *(f"https://smartype.in/{slug[:-5]}" for slug in BUYER_GUIDE_SLUGS),
            "https://smartype.in/custom-style",
            "https://smartype.in/invite",
            "https://smartype.in/privacy",
            "22 built-in",
            "21 languages",
            "50+",
            "60 seconds",
            "Quick Notes",
            "password",
            VERIFIED_VOICE_FORMAL,
            VERIFIED_VOICE_HINDI,
        ):
            self.assertIn(required, llms_disk)
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, llms_disk.lower())
        translate_line = next(line for line in llms_disk.splitlines() if "In-keyboard AI Translate" in line)
        translate_outputs = translate_line.split("outputs 21 languages: ", 1)[1]
        backend_targets = load_backend_translation_targets()
        self.assertEqual(len(backend_targets), 21)
        for lang in backend_targets:
            self.assertIn(lang, translate_outputs)
        for non_target in (
            "Telugu", "Tamil", "Kannada", "Malayalam", "Marathi", "Bengali",
            "Gujarati", "Punjabi", "Odia", "Urdu", "Ukrainian", "Nepali", "Sinhala",
        ):
            self.assertNotIn(non_target, translate_outputs)

    def test_shipped_translation_targets_match_backend_and_distinguish_50_plus_layouts(self):
        backend_targets = load_backend_translation_targets()
        self.assertEqual(len(backend_targets), 21)
        self.assertTrue(hasattr(build, "SHIPPED_TRANSLATE"), "Missing SHIPPED_TRANSLATE in build.py")
        expected_order = [
            "English", "Spanish", "French", "German", "Chinese (Simplified)", "Japanese", "Korean",
            "Arabic", "Portuguese", "Russian", "Italian", "Dutch", "Turkish", "Polish", "Swedish",
            "Vietnamese", "Thai", "Indonesian", "Greek", "Hebrew", "Hindi",
        ]
        self.assertEqual(build.SHIPPED_TRANSLATE, expected_order)
        self.assertEqual(set(build.SHIPPED_TRANSLATE), set(backend_targets))

        home_html = build.home()
        compare_html = build.compare()
        languages_html = build.languages_page()
        help_html = build.help_page()
        voice_html = build.voice_typing_keyboard()
        translator_html = build.ai_tone_translator()
        invite_html = build.invite_preview()
        llms_text = build.llms_txt()

        for surface_name, content in (
            ("index.html", home_html),
            ("compare.html", compare_html),
            ("languages.html", languages_html),
            ("help.html", help_html),
            ("voice-typing-keyboard.html", voice_html),
            ("ai-tone-translator.html", translator_html),
            ("invite.html", invite_html),
            ("llms.txt", llms_text),
        ):
            for stale in ("31 languages", "31-language", "31 translation", "28 more", "27 more", "11 indian languages", "10 other indian"):
                self.assertNotIn(stale, content.lower(), f"Stale translation claim {stale!r} in {surface_name}")

        # Full 21-language list in detail/disclosure/reference surfaces
        for lang in expected_order:
            self.assertIn(lang, languages_html, f"Missing {lang} in /languages")
            self.assertIn(lang, help_html, f"Missing {lang} in /help FAQ")
            self.assertIn(lang, llms_text, f"Missing {lang} in llms.txt")

        # 50+ typing layouts clearly distinguished from 21 AI translation targets
        for surface_name, content in (
            ("index.html", home_html),
            ("compare.html", compare_html),
            ("languages.html", languages_html),
            ("help.html", help_html),
            ("voice-typing-keyboard.html", voice_html),
            ("llms.txt", llms_text),
        ):
            self.assertIn("50+", content, f"Expected 50+ typing layouts distinction in {surface_name}")
            self.assertIn("21", content, f"Expected 21 AI translation count in {surface_name}")

        # Phone mockup ip-tr panel must not show unshipped Telugu/Tamil/Bengali chips
        ip_tr = re.search(r'<div class="ime-panel ip-tr">.*?</div></div></div>', home_html, flags=re.DOTALL)
        self.assertIsNotNone(ip_tr)
        for unshipped_chip in ("తెలుగు", "தமிழ்", "বাংলা"):
            self.assertNotIn(unshipped_chip, ip_tr.group(0))

        # Descriptive links to /languages from summary surfaces (visible on both desktop and mobile, never raw plain-text route strings)
        for cross_page in (home_html, compare_html, voice_html):
            self.assertIn('href="/languages"', cross_page)
        self.assertNotIn("on /languages", voice_html)
        home_without_step_detail = re.sub(r'<div class="step-detail">.*?</div>', "", home_html, flags=re.DOTALL)
        self.assertIn('href="/languages"', home_without_step_detail)
        self.assertIn('href="/voice-typing-keyboard"', home_without_step_detail)
        accordion_match = re.search(r'<ol class="accordion">(.*?)</ol>', home_html, flags=re.DOTALL)
        self.assertIsNotNone(accordion_match)
        self.assertNotIn("<a ", accordion_match.group(1), "Home .accordion must not trap links behind stacked mobile .acc-body cells")
        story_match = re.search(r'<section class="story" id="how">(.*?)</section>', home_html, flags=re.DOTALL)
        self.assertIsNotNone(story_match)
        self.assertIn('href="/languages"', story_match.group(1))
        self.assertIn('href="/voice-typing-keyboard"', story_match.group(1))
        for detail_html in re.findall(r'<div class="step-detail">(.*?)</div>', home_html, flags=re.DOTALL):
            visible_detail = html.unescape(re.sub(r"<[^>]+>", " ", detail_html))
            visible_detail = re.sub(r"\s+", " ", visible_detail).strip()
            self.assertLessEqual(len(visible_detail), 65, f"Home .step-detail too wide for 108px accordion budget: {visible_detail!r}")
        for page_name, page_html in (("index.html", home_html), ("languages.html", languages_html), ("voice-typing-keyboard.html", voice_html)):
            self.assertNotIn('<a href="/languages">Indian languages</a>', page_html, f"Inconsistent footer nav label in {page_name}")
            self.assertEqual(
                len(re.findall(r'<a href="/languages"(?: class="on" aria-current="page")?>Languages</a>', page_html)),
                3,
                f"Expected consistent top-nav, menu, and footer Languages links in {page_name}",
            )

    def test_voice_instruction_claims_and_concise_placement_policy(self):
        home_html = build.home()
        compare_html = build.compare()
        voice_html = build.voice_typing_keyboard()
        help_html = build.help_page()
        llms_text = build.llms_txt()

        # Dedicated detail, collapsed FAQ disclosure, and llms.txt hold BOTH verified examples
        for name, content in (
            ("voice-typing-keyboard.html", voice_html),
            ("help.html", help_html),
            ("llms.txt", llms_text),
        ):
            self.assertIn(VERIFIED_VOICE_FORMAL, content, f"Missing formal voice example in {name}")
            self.assertIn(VERIFIED_VOICE_HINDI, content, f"Missing Hindi voice example in {name}")
            self.assertIn("finished text", content.lower(), f"Missing finished-text voice claim in {name}")

        # Summary surfaces (Home and /compare) explain spoken edit/tone/translation instructions returning only finished text,
        # keep at most one compact example (never repeating both long examples), and link descriptively to /voice-typing-keyboard
        for name, content in (("index.html", home_html), ("compare.html", compare_html)):
            lowered = html.unescape(content).lower()
            self.assertIn("finished text", lowered, f"Missing finished-text claim in {name}")
            self.assertIn("instruction", lowered, f"Missing spoken instruction claim in {name}")
            self.assertIn('href="/voice-typing-keyboard"', content)
            both_present = (VERIFIED_VOICE_FORMAL in html.unescape(content)) and (VERIFIED_VOICE_HINDI in html.unescape(content))
            self.assertFalse(both_present, f"Summary surface {name} must stay concise and not repeat both long voice examples")

        # Accessible <details> FAQ disclosures preserved on /help and /voice-typing-keyboard, with lang="hi" on Devanagari output
        self.assertGreaterEqual(len(re.findall(r"<details><summary>", help_html)), 11)
        self.assertGreaterEqual(len(re.findall(r"<details><summary>", voice_html)), 4)
        self.assertIn(f'<span lang="hi">{html.escape(build.VOICE_EX_HINDI_OUT)}</span>', help_html)
        for ld_blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', help_html, flags=re.DOTALL):
            self.assertNotIn("<span", ld_blob)


class WebBlogTests(unittest.TestCase):
    def test_blog_index_links_to_original_article_and_shared_footer(self):
        self.assertTrue(hasattr(build, "blog"), "Missing blog()")
        page = build.blog()
        main = re.search(r'<main id="main">(.*?)</main>', page, re.DOTALL).group(1)
        self.assertIn('href="/blog/voice-dictation-architecture"', main)
        self.assertIn("How SmarType turns 60 seconds of speech into a finished message", main)
        self.assertIn('datetime="2026-12-03"', main)
        for slug in BUYER_GUIDE_SLUGS:
            self.assertIn(f'href="/{slug[:-5]}"', main)
        self.assertIn('href="/blog"', build.home())
        self.assertIn('<link rel="canonical" href="https://smartype.in/blog">', page)

    def test_buyer_guides_schema_tables_and_faq_parity(self):
        self.assertTrue(hasattr(build, "buyer_guide_articles"), "Missing buyer_guide_articles()")
        guides = build.buyer_guide_articles()
        self.assertEqual(set(guides.keys()), set(BUYER_GUIDE_SLUGS))
        tool_hrefs = (
            "/voice-typing-keyboard",
            "/polite-whatsapp-rewriter",
            "/ai-tone-translator",
            "/rough-notes-to-neat-list",
        )
        for slug, page_html in guides.items():
            with self.subTest(slug=slug):
                clean_path = "/" + slug[:-5]
                url = f"https://smartype.in{clean_path}"
                self.assertIn(f'<link rel="canonical" href="{url}">', page_html)
                self.assertIn(f'<meta property="og:url" content="{url}">', page_html)
                self.assertIn('<meta property="og:type" content="article">', page_html)
                raw_lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page_html, flags=re.DOTALL)
                for ld_blob in raw_lds:
                    self.assertNotIn("<", ld_blob, f"Raw HTML tag leaked into JSON-LD in {slug}")
                blocks = [json.loads(raw) for raw in raw_lds]
                article_ld = next(obj for obj in blocks if obj["@type"] == "Article")
                crumbs_ld = next(obj for obj in blocks if obj["@type"] == "BreadcrumbList")
                faq_ld = next(obj for obj in blocks if obj["@type"] == "FAQPage")

                headline = html.unescape(re.search(r"<h1>(.*?)</h1>", page_html).group(1))
                self.assertEqual(article_ld["headline"], headline)
                self.assertEqual(article_ld["mainEntityOfPage"], url)
                self.assertEqual(article_ld["datePublished"], "2026-12-28")
                self.assertEqual(
                    [(i["position"], i["item"]) for i in crumbs_ld["itemListElement"]],
                    [(1, "https://smartype.in/"), (2, "https://smartype.in/blog"), (3, url)],
                )

                article_body = re.search(r'<article\b[^>]*>(.*?)</article>', page_html, re.DOTALL).group(1)
                self.assertNotIn("`", article_body, f"Unrendered Markdown backtick in {slug}")
                self.assertNotIn("**", article_body, f"Unrendered Markdown bold token in {slug}")
                self.assertNotIn(":::", article_body, f"Unrendered :::card marker in {slug}")
                self.assertNotIn("[Table:", article_body, f"Unrendered [Table:] marker in {slug}")
                self.assertIsNone(re.search(r"<p>[^<]*\b2\.\s", article_body), f"Collapsed numbered list in {slug}")
                for em_tag in re.findall(r"<em\b[^>]*>", article_body):
                    self.assertIn("color:inherit", em_tag, f"Prose <em> must preserve readable text color in {slug}")
                self.assertGreaterEqual(article_body.count("<table"), 2, f"Expected >=2 tables in {slug}")
                self.assertEqual(
                    article_body.count("<table"),
                    article_body.count('class="cmp-scroll" tabindex="0" role="region"'),
                    f"Every table in {slug} must sit inside a focusable .cmp-scroll region",
                )
                first_table = re.search(r'<table class="cmp-table">(.*?)</table>', article_body, re.DOTALL).group(1)
                self.assertIn("<caption>", first_table)
                self.assertIn('<th scope="col">Best for</th>', first_table)
                self.assertIn('<th scope="col">App</th>', first_table)
                self.assertIn('<th scope="row">', first_table)

                toc_match = re.search(r'<nav class="toc"[^>]*>(.*?)</nav>', article_body, re.DOTALL)
                self.assertIsNotNone(toc_match, f"Missing <nav class='toc'> in {slug}")
                toc_frags = re.findall(r'href="#([^"]+)"', toc_match.group(1))
                self.assertGreaterEqual(len(toc_frags), 4)
                for frag in toc_frags:
                    self.assertIn(f'<section id="{frag}">', article_body)

                details_pairs = re.findall(
                    r"<details><summary>(.*?)</summary><p>(.*?)</p></details>",
                    article_body,
                    flags=re.DOTALL,
                )
                self.assertGreaterEqual(len(details_pairs), 4, f"Expected >=4 FAQs in {slug}")
                self.assertEqual(len(faq_ld["mainEntity"]), len(details_pairs))
                for (vis_q, vis_a), entity in zip(details_pairs, faq_ld["mainEntity"]):
                    clean_q = html.unescape(re.sub(r"<[^>]+>", "", vis_q)).strip()
                    clean_a = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", vis_a))).strip()
                    self.assertEqual(entity["name"], clean_q)
                    self.assertEqual(entity["acceptedAnswer"]["text"], clean_a)
                    self.assertNotIn("<span", entity["name"])
                    self.assertNotIn("<span", entity["acceptedAnswer"]["text"])

                for core_link in ("/compare", "/languages", "/privacy-architecture", "/blog/voice-dictation-architecture"):
                    self.assertIn(f'href="{core_link}"', article_body, f"Missing {core_link} in {slug}")
                linked_tools = [t for t in tool_hrefs if f'href="{t}"' in article_body]
                self.assertGreaterEqual(len(linked_tools), 2, f"Expected >=2 browser tool links in {slug}")

    def test_buyer_guides_wispr_voice_multilingual_and_guardrails(self):
        self.assertTrue(hasattr(build, "buyer_guide_articles"), "Missing buyer_guide_articles()")
        guides = build.buyer_guide_articles()
        banned_cliches = (
            "hence,",
            "consequently,",
            "furthermore,",
            "moreover,",
            "in today's fast-paced",
            "snygg",
            "31 languages",
            "11 indian languages",
            "smartype pro",
            "still listening",
            "when voice language is set to auto",
            "in auto-detect voice mode",
            "in auto mode",
            "english is always one tap away",
            "keeps english one tap away",
            "on first launch alongside english",
            "zero internet permission",
            "free / open-source",
            "english-only",
            "english only",
            "only write in english",
            "exclusively in english",
            "standard timeout",
            "depends on prompt",
            "prompt-dependent",
            "depends on custom prompt",
        )
        for slug in (
            "blog/best-grammarly-keyboard-alternatives-android.html",
            "blog/best-keyboard-apps-for-android-2027.html",
            "blog/best-multilingual-roman-script-ai-keyboard-android.html",
        ):
            self.assertIn("<ol><li>", guides[slug], f"Expected <ol><li> in {slug}")
        multi_html = guides["blog/best-multilingual-roman-script-ai-keyboard-android.html"]
        for expected_span in (
            'lang="hi"',
            'lang="te"',
            'lang="ta"',
            'lang="bn"',
            'lang="ur" dir="rtl"',
            'lang="ar" dir="rtl"',
        ):
            self.assertIn(expected_span, multi_html, f"Missing {expected_span} in multilingual guide")
        self.assertIn('lang="hi"', guides["blog/best-voice-typing-keyboards-for-android.html"])
        for slug, page_html in guides.items():
            plain = html.unescape(re.sub(r"<[^>]+>", " ", page_html))
            lowered = plain.lower()
            self.assertIn("december 2026", lowered, f"Missing competitor check date in {slug}")
            self.assertNotIn("github.com/", page_html.lower())
            for cliche in banned_cliches:
                self.assertNotIn(cliche, lowered, f"Disallowed term/cliche {cliche!r} in {slug}")
            self.assertIsNone(
                re.search(r"\b\d{2,3}(?:\.\d+)?%\s*(?:accuracy|accurate|faster)", lowered),
                f"Invented accuracy/speed percentage found in {slug}",
            )

        for voice_slug in (
            "blog/best-voice-typing-keyboards-for-android.html",
            "blog/best-ai-keyboard-apps-for-android-2027.html",
        ):
            text = html.unescape(re.sub(r"<[^>]+>", " ", guides[voice_slug])).lower()
            for term in (
                "wispr flow",
                "android 13",
                "accessibility",
                "floating",
                "existing keyboard",
                "60 seconds",
                "check",
                "delete",
                "password",
                "incognito",
            ):
                self.assertIn(term, text, f"Missing {term!r} in {voice_slug}")

        voice_text = html.unescape(
            re.sub(r"<[^>]+>", " ", guides["blog/best-voice-typing-keyboards-for-android.html"])
        ).lower()
        self.assertIn("source-available", voice_text)

        for grammarly_slug in (
            "blog/best-grammarly-keyboard-alternatives-android.html",
            "blog/best-ai-keyboard-apps-for-android-2027.html",
        ):
            g_text = html.unescape(re.sub(r"<[^>]+>", " ", guides[grammarly_slug])).lower()
            self.assertIn("english-first", g_text, f"Missing 'english-first' positioning in {grammarly_slug}")
            self.assertIn("beta", g_text, f"Missing 'beta' multilingual nuance in {grammarly_slug}")
        self.assertIn("futo source first license 1.0", voice_text)
        self.assertIn("120-second", voice_text)
        self.assertIn("google voice", voice_text)
        for clevertype_slug in (
            "blog/best-ai-keyboard-apps-for-android-2027.html",
            "blog/best-grammarly-keyboard-alternatives-android.html",
        ):
            ct_text = html.unescape(re.sub(r"<[^>]+>", " ", guides[clevertype_slug])).lower()
            self.assertIn("120", ct_text, f"Missing CleverType 120s clip nuance in {clevertype_slug}")
            self.assertIn("google voice", ct_text, f"Missing CleverType Google voice fallback in {clevertype_slug}")

        multi_text = html.unescape(
            re.sub(r"<[^>]+>", " ", guides["blog/best-multilingual-roman-script-ai-keyboard-android.html"])
        )
        multi_lower = multi_text.lower()
        self.assertIn("cycles through", multi_lower)
        for term in (
            "roman script",
            "latin",
            "hinglish",
            "hindi",
            "marathi",
            "tamil",
            "telugu",
            "bengali",
            "urdu",
            "spanish",
            "indonesian",
            "arabic",
            "50+",
            "21",
            "22",
        ):
            self.assertIn(term, multi_lower, f"Missing {term!r} in multilingual Roman-script guide")

    def test_buyer_guide_parser_fails_closed_on_malformed_links_and_blocks(self):
        md_files = sorted(f for f in os.listdir(build.BLOG_CONTENT_DIR) if f.endswith(".md"))
        self.assertEqual(sorted(build.BUYER_GUIDE_FILES), md_files)
        for bad_href in ("javascript:alert(1)", "data:text/html,hi", "http://example.com", "//evil.example/x"):
            with self.assertRaises(ValueError, msg=f"Expected ValueError for {bad_href}"):
                build._md_inline(f"[Click]({bad_href})")
        escaped = build._md_inline("Safe <script>alert(1)</script> and **bold `x<y`**")
        self.assertNotIn("<script>", escaped)
        self.assertIn("&lt;script&gt;", escaped)
        self.assertIn("<code>x&lt;y</code>", escaped)

        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            unclosed = os.path.join(tmp, "unclosed.md")
            with open(unclosed, "w", encoding="utf-8") as fh:
                fh.write("---\nslug: blog/x.html\n---\n:::card Note\nMissing closing fence\n## Next {#next}\nBody\n")
            bad_table = os.path.join(tmp, "bad_table.md")
            with open(bad_table, "w", encoding="utf-8") as fh:
                fh.write("---\nslug: blog/x.html\n---\n[Table: Cap]\n| A | B |\n| --- | --- |\n| only-one |\n")
            orig_dir = build.BLOG_CONTENT_DIR
            try:
                build.BLOG_CONTENT_DIR = tmp
                with self.assertRaises(ValueError):
                    build._parse_buyer_guide("unclosed.md")
                with self.assertRaises(ValueError):
                    build._parse_buyer_guide("bad_table.md")
            finally:
                build.BLOG_CONTENT_DIR = orig_dir

    def test_article_metadata_matches_visible_content_and_nested_route(self):
        self.assertTrue(hasattr(build, "voice_dictation_article"), "Missing voice_dictation_article()")
        page = build.voice_dictation_article()
        url = "https://smartype.in/blog/voice-dictation-architecture"
        self.assertIn(f'<link rel="canonical" href="{url}">', page)
        self.assertIn(f'<meta property="og:url" content="{url}">', page)
        self.assertIn('<meta property="og:type" content="article">', page)
        blocks = [json.loads(raw) for raw in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', page
        )]
        article = next(obj for obj in blocks if obj["@type"] == "Article")
        headline = html.unescape(re.search(r"<h1>(.*?)</h1>", page).group(1))
        self.assertEqual(article["headline"], headline)
        self.assertEqual(article["mainEntityOfPage"], url)
        self.assertEqual(article["datePublished"], "2026-12-03")
        self.assertEqual(article["dateModified"], "2026-12-03")
        self.assertIn(f'datetime="{article["datePublished"]}"', page)
        self.assertEqual(article["author"], {
            "@type": "Organization", "name": "SmarType engineering team", "url": "https://smartype.in/",
        })
        self.assertIn(article["author"]["name"], page)
        self.assertEqual(article["publisher"]["name"], "SmarType")
        crumbs = next(obj for obj in blocks if obj["@type"] == "BreadcrumbList")
        self.assertEqual([(i["position"], i["item"]) for i in crumbs["itemListElement"]], [
            (1, "https://smartype.in/"), (2, "https://smartype.in/blog"), (3, url),
        ])
        for item in crumbs["itemListElement"]:
            self.assertIn(html.escape(item["name"]), page)
        with open(os.path.join(SITE_DIR, "blog", "voice-dictation-architecture.html"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), page)

    def test_article_diagram_tables_limits_and_contextual_links(self):
        self.assertTrue(hasattr(build, "voice_dictation_article"), "Missing voice_dictation_article()")
        page = build.voice_dictation_article()
        article = re.search(r'<article\b[^>]*>(.*?)</article>', page, re.DOTALL).group(1)
        self.assertIn("<figure", article)
        self.assertIn("<figcaption", article)
        self.assertIn('aria-labelledby="audio-path-caption"', article)
        self.assertGreaterEqual(article.count("<table"), 2)
        self.assertGreaterEqual(article.count('tabindex="0" role="region"'), 2)
        self.assertIn('scope="col"', article)
        self.assertIn('scope="row"', article)
        for required in ("60 seconds", "password", "incognito", "Delete before Check",
                         "cannot recall audio already sent", "can still finish",
                         "quoted", "not a guarantee"):
            self.assertIn(required.lower(), html.unescape(article).lower())
        for target in ("/voice-typing-keyboard", "/compare", "/polite-whatsapp-rewriter",
                       "/ai-tone-translator", "/rough-notes-to-neat-list"):
            self.assertIn(f'href="{target}"', article)
        for fragment in re.findall(r'href="#([^"]+)"', article):
            self.assertIn(f'id="{fragment}"', article)
        self.assertNotIn("github.com/", article, "Article must not link to repository sources")
        self.assertNotIn("guest AI", article)


class FastlaneMetadataTests(unittest.TestCase):
    EXPECTED_LOCALES = ("en-GB", "en-US", "hi-IN", "id", "pt-BR", "ta-IN", "te-IN")
    INDIAN_ENGLISH_LOCALES = ("en-GB", "en-US", "hi-IN", "ta-IN", "te-IN")
    EXPECTED_EN_SHORT = "Private AI keyboard: rewrite tone, voice dictate & translate in 21 languages."
    ASO_PHRASES = (
        "polite message rewrite keyboard",
        "voice typing punctuation keyboard",
        "private android ai keyboard",
    )

    def test_locales_and_character_limits(self):
        self.assertEqual(set(os.listdir(FASTLANE_ANDROID_DIR)), set(self.EXPECTED_LOCALES))

        for locale in self.EXPECTED_LOCALES:
            with self.subTest(locale=locale):
                locale_dir = os.path.join(FASTLANE_ANDROID_DIR, locale)
                expected_entries = {"title.txt", "short_description.txt", "full_description.txt"}
                if locale == "en-GB":
                    expected_entries.add("images")
                self.assertEqual(set(os.listdir(locale_dir)), expected_entries)
                with open(os.path.join(locale_dir, "title.txt"), encoding="utf-8") as fh:
                    title = fh.read().rstrip("\r\n")
                with open(os.path.join(locale_dir, "short_description.txt"), encoding="utf-8") as fh:
                    short_desc = fh.read().rstrip("\r\n")
                with open(os.path.join(locale_dir, "full_description.txt"), encoding="utf-8") as fh:
                    full_desc = fh.read().rstrip("\r\n")

                self.assertNotIn("\n", title)
                self.assertTrue(1 <= len(title) <= 30, f"{locale} title length {len(title)} > 30: {title!r}")
                self.assertIn("SmarType", title)

                self.assertNotIn("\n", short_desc)
                self.assertTrue(1 <= len(short_desc) <= 80, f"{locale} short_desc length {len(short_desc)} > 80")

                self.assertTrue(200 <= len(full_desc) <= 4000, f"{locale} full_desc length {len(full_desc)} out of bounds")
                for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
                    self.assertNotIn(unshipped, full_desc.lower(), f"Unshipped term {unshipped!r} in {locale}")

    def test_listings_target_aso_phrases_and_ban_legacy_byok_or_hindi_only_terms(self):
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for root, _, files in os.walk(FASTLANE_ANDROID_DIR):
            for fname in files:
                if not fname.endswith(".txt"):
                    continue
                fpath = os.path.join(root, fname)
                with open(fpath, encoding="utf-8") as fh:
                    content = fh.read()
                lowered = content.lower()
                for banned in BANNED_PUBLIC_TERMS:
                    self.assertNotIn(banned, lowered, f"Banned term {banned!r} found in {fpath}")
                self.assertNotRegex(lowered, r"english[- ]to[- ]hindi", f"Restrictive English-to-Hindi framing in {fpath}")
                for match in email_re.findall(content):
                    self.assertTrue(match.endswith("@smartype.in"), f"Disallowed email {match} in {fpath}")

        for en_locale in ("en-GB", "en-US"):
            with open(os.path.join(FASTLANE_ANDROID_DIR, en_locale, "short_description.txt"), encoding="utf-8") as fh:
                self.assertEqual(fh.read().rstrip("\r\n"), self.EXPECTED_EN_SHORT)

        for locale in self.INDIAN_ENGLISH_LOCALES:
            with self.subTest(locale=locale):
                locale_dir = os.path.join(FASTLANE_ANDROID_DIR, locale)
                combined = ""
                for fname in ("title.txt", "short_description.txt", "full_description.txt"):
                    with open(os.path.join(locale_dir, fname), encoding="utf-8") as fh:
                        combined += "\n" + fh.read().lower()
                for phrase in self.ASO_PHRASES:
                    self.assertIn(phrase, combined, f"{locale} missing ASO phrase {phrase!r}")

        for locale in self.EXPECTED_LOCALES:
            with self.subTest(locale=locale):
                full_path = os.path.join(FASTLANE_ANDROID_DIR, locale, "full_description.txt")
                with open(full_path, encoding="utf-8") as fh:
                    full_desc = fh.read()
                self.assertIn("21", full_desc, f"{locale} must state 21 AI translation targets")
                self.assertIn("50+", full_desc, f"{locale} must distinguish 50+ typing layouts")
                self.assertNotRegex(full_desc, r"\b31\b", f"{locale} must not claim 31 translation languages")
                self.assertNotRegex(full_desc, r"(?i)\bios\b", f"{locale} Play metadata must not mention iOS")
                for qa_label in ("verified voice examples:", "contoh terverifikasi:", "exemplos verificados:"):
                    self.assertNotIn(qa_label, full_desc.lower(), f"{locale} must not use QA label {qa_label!r}")
                both_examples = (VERIFIED_VOICE_FORMAL in full_desc) and (VERIFIED_VOICE_HINDI in full_desc)
                self.assertFalse(both_examples, f"{locale} Play listing must stay concise with at most 1 voice example")
                if locale == "hi-IN":
                    self.assertIn(VERIFIED_VOICE_HINDI, full_desc, f"{locale} missing Hindi voice example")
                    self.assertIn(build.VOICE_EX_HINDI_OUT, full_desc, f"{locale} missing Hindi voice output")
                else:
                    self.assertIn(VERIFIED_VOICE_FORMAL, full_desc, f"{locale} missing formal voice example")
                    self.assertIn(build.VOICE_EX_FORMAL_OUT, full_desc, f"{locale} missing formal voice output")
                    self.assertNotIn(build.VOICE_EX_HINDI_OUT, full_desc, f"{locale} must not use Hindi voice output")

        backend_targets = load_backend_translation_targets()
        for en_locale in ("en-US", "en-GB"):
            with open(os.path.join(FASTLANE_ANDROID_DIR, en_locale, "full_description.txt"), encoding="utf-8") as fh:
                en_full = fh.read()
            self.assertIn("finished text", en_full.lower())
            for lang in backend_targets:
                self.assertIn(lang, en_full, f"{en_locale} missing translation target {lang}")

        localized_21_targets = {
            "id": (
                "Inggris", "Spanyol", "Prancis", "Jerman", "Mandarin (Sederhana)", "Jepang", "Korea",
                "Arab", "Portugis", "Rusia", "Italia", "Belanda", "Turki", "Polandia", "Swedia",
                "Vietnam", "Thai", "Bahasa Indonesia", "Yunani", "Ibrani", "Hindi",
            ),
            "pt-BR": (
                "Inglês", "Espanhol", "Francês", "Alemão", "Chinês (Simplificado)", "Japonês", "Coreano",
                "Árabe", "Português", "Russo", "Italiano", "Holandês", "Turco", "Polonês", "Sueco",
                "Vietnamita", "Tailandês", "Indonésio", "Grego", "Hebraico", "Hindi",
            ),
        }
        for loc, targets in localized_21_targets.items():
            self.assertEqual(len(targets), 21)
            with open(os.path.join(FASTLANE_ANDROID_DIR, loc, "full_description.txt"), encoding="utf-8") as fh:
                loc_full = fh.read()
            for target_name in targets:
                self.assertIn(target_name, loc_full, f"{loc} missing localized translation target {target_name!r}")

    def test_en_gb_default_store_graphics_match_design_assets(self):
        en_images = os.path.join(FASTLANE_ANDROID_DIR, "en-GB", "images")
        design_brand = os.path.join(REPO_DIR, "design", "assets", "brand", "png", "play-store-icon-512.png")
        design_feature = os.path.join(REPO_DIR, "design", "assets", "store", "en", "feature-a.png")
        with open(os.path.join(en_images, "icon.png"), "rb") as actual_fh, open(design_brand, "rb") as expected_fh:
            self.assertEqual(actual_fh.read(), expected_fh.read())
        with open(os.path.join(en_images, "featureGraphic.png"), "rb") as actual_fh, open(design_feature, "rb") as expected_fh:
            self.assertEqual(actual_fh.read(), expected_fh.read())
        screenshots_dir = os.path.join(en_images, "phoneScreenshots")
        expected_shots = [
            "01-ai-open.png",
            "02-tr-open.png",
            "03-vo-listen.png",
            "05-nt-changed.png",
            "06-cb-open.png",
            "07-lg-globe.png",
            "08-themes.png",
            "09-privacy.png",
        ]
        self.assertEqual(sorted(os.listdir(screenshots_dir)), expected_shots)
        for fname in expected_shots:
            src = os.path.join(REPO_DIR, "design", "assets", "store", "en", fname)
            dst = os.path.join(screenshots_dir, fname)
            with open(dst, "rb") as dst_fh, open(src, "rb") as src_fh:
                self.assertEqual(dst_fh.read(), src_fh.read(), f"Mismatch in {fname}")


class MicroToolRuntimeTests(unittest.TestCase):
    def test_format_rough_notes_modes_and_edge_cases(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        self.assertTrue(os.path.isfile(tools_js), "Missing web/tools/tools.js")
        probe = r"""
const { formatRoughNotes } = require(process.argv[1]);
const out = {
  bullets: formatRoughNotes("book flight, 2 nights hotel, 5kg basmati rice", "bullets"),
  numbered: formatRoughNotes("1. tickets\n- passport\n[x] charger", "numbered"),
  commaMarkers: formatRoughNotes("1. tickets, 2. passport; [ ] visa", "bullets"),
  indented: formatRoughNotes("  - apples\n  - bananas,", "bullets"),
  thousands: formatRoughNotes("budget 1,000 INR, taxi 250 INR", "bullets"),
  checklist: formatRoughNotes("milk; eggs; bread", "checklist"),
  inlineDash: formatRoughNotes("basmati rice 5kg - paneer 200g - ginger & coriander", "bullets"),
  table: formatRoughNotes("Flight: AI-102 9am\nHotel - 2 nights near metro\nMeet Priya at 7:30 PM\nhttps://smartype.in", "table"),
  empty: formatRoughNotes("   \n , ;  ", "bullets"),
  bareMarkers: formatRoughNotes(" - \n 1. \n [ ] , ", "bullets"),
  xss: formatRoughNotes("<script>alert(1)</script>, a & b", "bullets"),
};
process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(
            ["node", "-e", probe, tools_js],
            check=True,
            capture_output=True,
            text=True,
        )
        res = json.loads(proc.stdout)
        self.assertEqual(
            res["bullets"],
            {"text": "• Book flight\n• 2 nights hotel\n• 5kg basmati rice", "empty": False},
        )
        self.assertEqual(
            res["numbered"],
            {"text": "1. Tickets\n2. Passport\n3. Charger", "empty": False},
        )
        self.assertEqual(
            res["commaMarkers"],
            {"text": "• Tickets\n• Passport\n• Visa", "empty": False},
        )
        self.assertEqual(
            res["indented"],
            {"text": "• Apples\n• Bananas", "empty": False},
        )
        self.assertEqual(
            res["thousands"],
            {"text": "• Budget 1,000 INR\n• Taxi 250 INR", "empty": False},
        )
        self.assertEqual(
            res["checklist"],
            {"text": "☐ Milk\n☐ Eggs\n☐ Bread", "empty": False},
        )
        self.assertEqual(
            res["inlineDash"],
            {"text": "• Basmati rice 5kg\n• Paneer 200g\n• Ginger & coriander", "empty": False},
        )
        self.assertEqual(
            res["table"],
            {
                "text": "Item | Details\n--- | ---\nFlight | AI-102 9am\nHotel | 2 nights near metro\nMeet Priya at 7:30 PM | —\nhttps://smartype.in | —",
                "empty": False,
            },
        )
        self.assertEqual(
            res["empty"],
            {"text": "Paste or type comma-separated or line-separated notes above.", "empty": True},
        )
        self.assertEqual(
            res["bareMarkers"],
            {"text": "Paste or type comma-separated or line-separated notes above.", "empty": True},
        )
        self.assertEqual(
            res["xss"],
            {"text": "• <script>alert(1)</script>\n• A & b", "empty": False},
        )

    def test_dom_runtime_rtl_lang_focus_and_copy_cleanup(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        probe = r"""
const path = process.argv[1];
function makeEl(tag, attrs = {}) {
  const listeners = {};
  const el = {
    tagName: tag.toUpperCase(),
    dataset: Object.assign({}, attrs.dataset || {}),
    attributes: {},
    children: [],
    style: {},
    className: "",
    textContent: attrs.textContent || "",
    value: attrs.value || "",
    disabled: false,
    hidden: false,
    dir: "ltr",
    lang: "en",
    onclick: null,
    parentNode: null,
    classList: {
      toggle(c, on) {
        const parts = new Set(el.className.split(/\s+/).filter(Boolean));
        if (on) parts.add(c); else parts.delete(c);
        el.className = [...parts].join(" ");
      }
    },
    setAttribute(k, v) { el.attributes[k] = String(v); },
    getAttribute(k) { return el.attributes[k]; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger(ev) {
      if (ev === "click" && typeof el.onclick === "function") el.onclick();
      (listeners[ev] || []).forEach((fn) => fn());
    },
    appendChild(ch) { ch.parentNode = el; el.children.push(ch); return ch; },
    removeChild(ch) { el.children = el.children.filter((x) => x !== ch); ch.parentNode = null; },
    remove() { if (el.parentNode) el.parentNode.removeChild(el); },
    replaceChildren(...kids) {
      el.children.forEach((c) => { if (global.document.activeElement === c) global.document.activeElement = global.document.body; c.parentNode = null; });
      el.children = [];
      kids.forEach((k) => el.appendChild(k));
    },
    contains(target) { return target === el || el.children.includes(target); },
    focus() { global.document.activeElement = el; },
    select() { global.document.activeElement = el; },
  };
  return el;
}

function ssrRow(items) {
  const row = makeEl("div");
  items.forEach((lbl) => row.appendChild(makeEl("button", { textContent: lbl })));
  return row;
}

function runScenario(mode, cfg, initialValue = "") {
  const body = makeEl("body");
  const root = makeEl("div", { dataset: { tool: mode } });
  const g0 = (cfg.groups || [{ presets: cfg.presets || [] }])[0];
  const p0 = (g0.presets || [{ tones: [] }])[0];
  const map = {
    "[data-group-row]": ssrRow((cfg.groups || []).map((g) => g.label)),
    "[data-preset-row]": ssrRow((g0.presets || []).map((p) => p.label)),
    "[data-tone-row]": ssrRow((p0.tones || []).map((t) => t.name)),
    "[data-mode-row]": ssrRow((cfg.modes || []).map((m) => m.name)),
    "[data-source]": makeEl("div"),
    "[data-badge]": makeEl("span"),
    "[data-output]": makeEl("p"),
    "[data-sub]": makeEl("p"),
    "[data-copy]": makeEl("button"),
    "[data-copy-label]": makeEl("span", { textContent: "Copy" }),
    "[data-notes-input]": makeEl("textarea", { value: initialValue }),
  };
  root.querySelector = (sel) => map[sel] || null;
  const dataEl = makeEl("script", { textContent: JSON.stringify(cfg) });
  global.document = {
    readyState: "complete",
    body,
    activeElement: body,
    createElement: (t) => makeEl(t),
    querySelector: (sel) => (sel === "[data-tool]" ? root : null),
    getElementById: (id) => (id === "tool-data" ? dataEl : null),
    execCommand: () => { throw new Error("CopyBlocked"); },
  };
  global.navigator = {};
  delete require.cache[require.resolve(path)];
  require(path);
  return { body, map };
}

const pScene = runScenario("presets", {
  groups: [
    { label: "EN-HI", dir: "ltr", lang: "en", outLang: "hi", presets: [
      { label: "P1", raw: "Hello", tones: [{ name: "Respectful", out: "नमस्ते", sub: "Namaste" }, { name: "Warm", out: "हाय", sub: "Hi" }] },
      { label: "P1b", raw: "Thanks", tones: [{ name: "Respectful", out: "धन्यवाद", sub: "Dhanyavaad" }] },
    ] },
    { label: "AR-EN", dir: "rtl", lang: "ar", outLang: "en", presets: [{ label: "P2", raw: "مرحبا", tones: [{ name: "Polite", out: "Hello", sub: "" }] }] },
  ],
});
pScene.map["[data-tone-row]"].children[1].trigger("click");
const afterTone = pScene.map["[data-output]"].textContent;
pScene.map["[data-preset-row]"].children[1].focus();
pScene.map["[data-preset-row]"].children[1].trigger("click");
const afterPreset = pScene.map["[data-output]"].textContent;
const gBtns = pScene.map["[data-group-row]"].children;
gBtns[1].focus();
gBtns[1].trigger("click");
const afterAr = {
  srcDir: pScene.map["[data-source]"].dir,
  srcLang: pScene.map["[data-source]"].lang,
  outLang: pScene.map["[data-output]"].lang,
  focusKept: global.document.activeElement === pScene.map["[data-group-row]"].children[1],
};
pScene.map["[data-group-row]"].children[0].trigger("click");
const afterHi = {
  srcDir: pScene.map["[data-source]"].dir,
  outLang: pScene.map["[data-output]"].lang,
};

const nScene = runScenario("notes", {
  presets: [{ label: "Trip", raw: "tickets, hotel" }],
  modes: [{ id: "bullets", name: "Bullets" }, { id: "table", name: "Table" }],
}, "custom note");
const initialPresetPressed = nScene.map["[data-preset-row]"].children[0].getAttribute("aria-pressed");
const copyBtn = nScene.map["[data-copy]"];
copyBtn.focus();
copyBtn.trigger("click");
const leakedChildren = nScene.body.children.length;
const copyFocusRestored = global.document.activeElement === copyBtn;
global.document.execCommand = () => true;
copyBtn.trigger("click");
const copiedShown = nScene.map["[data-copy-label]"].textContent === "Copied";
nScene.map["[data-notes-input]"].value = "   ";
nScene.map["[data-notes-input]"].trigger("input");
const copiedReset = nScene.map["[data-copy-label]"].textContent === "Copy";
const emptyDisabled = copyBtn.disabled && nScene.map["[data-output]"].dataset.empty === "true";
nScene.map["[data-preset-row]"].children[0].trigger("click");
nScene.map["[data-mode-row]"].children[1].trigger("click");
const presetRestored = nScene.map["[data-notes-input]"].value === "tickets, hotel" && !copyBtn.disabled && nScene.map["[data-output]"].textContent.includes("Item | Details");

process.stdout.write(JSON.stringify({ afterTone, afterPreset, afterAr, afterHi, initialPresetPressed, leakedChildren, copyFocusRestored, copiedShown, copiedReset, emptyDisabled, presetRestored }));
"""
        proc = subprocess.run(["node", "-e", probe, tools_js], check=True, capture_output=True, text=True)
        res = json.loads(proc.stdout)
        self.assertEqual(res["afterTone"], "हाय")
        self.assertEqual(res["afterPreset"], "धन्यवाद")
        self.assertEqual(res["afterAr"], {"srcDir": "rtl", "srcLang": "ar", "outLang": "en", "focusKept": True})
        self.assertEqual(res["afterHi"], {"srcDir": "ltr", "outLang": "hi"})
        self.assertEqual(res["initialPresetPressed"], "false")
        self.assertEqual(res["leakedChildren"], 0)
        self.assertTrue(res["copyFocusRestored"])
        self.assertTrue(res["copiedShown"])
        self.assertTrue(res["copiedReset"])
        self.assertTrue(res["emptyDisabled"])
        self.assertTrue(res["presetRestored"])

    def test_dom_runtime_real_translator_and_voice_page_configs(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        translator_cfg = re.search(
            r'<script id="tool-data" type="application/json">(.*?)</script>',
            build.ai_tone_translator(),
            flags=re.DOTALL,
        )
        voice_cfg = re.search(
            r'<script id="tool-data" type="application/json">(.*?)</script>',
            build.voice_typing_keyboard(),
            flags=re.DOTALL,
        )
        self.assertIsNotNone(translator_cfg)
        self.assertIsNotNone(voice_cfg)
        probe = r"""
const [path, trRaw, voRaw] = process.argv.slice(1);
function makeEl(tag, attrs = {}) {
  const listeners = {};
  const el = {
    tagName: tag.toUpperCase(),
    dataset: Object.assign({}, attrs.dataset || {}),
    attributes: {},
    children: [],
    style: {},
    className: "",
    textContent: attrs.textContent || "",
    value: attrs.value || "",
    disabled: false,
    hidden: false,
    dir: "ltr",
    lang: "en",
    onclick: null,
    parentNode: null,
    classList: {
      toggle(c, on) {
        const parts = new Set(el.className.split(/\s+/).filter(Boolean));
        if (on) parts.add(c); else parts.delete(c);
        el.className = [...parts].join(" ");
      }
    },
    setAttribute(k, v) { el.attributes[k] = String(v); },
    getAttribute(k) { return el.attributes[k]; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger(ev) {
      if (ev === "click" && typeof el.onclick === "function") el.onclick();
      (listeners[ev] || []).forEach((fn) => fn());
    },
    appendChild(ch) { ch.parentNode = el; el.children.push(ch); return ch; },
    removeChild(ch) { el.children = el.children.filter((x) => x !== ch); ch.parentNode = null; },
    remove() { if (el.parentNode) el.parentNode.removeChild(el); },
    replaceChildren(...kids) {
      el.children.forEach((c) => { c.parentNode = null; });
      el.children = [];
      kids.forEach((k) => el.appendChild(k));
    },
    contains(target) { return target === el || el.children.includes(target); },
    focus() { global.document.activeElement = el; },
    select() { global.document.activeElement = el; },
  };
  return el;
}
function ssrRow(items) {
  const row = makeEl("div");
  items.forEach((lbl) => row.appendChild(makeEl("button", { textContent: lbl })));
  return row;
}
function mountPresets(cfg) {
  const body = makeEl("body");
  const root = makeEl("div", { dataset: { tool: "presets" } });
  const g0 = (cfg.groups || [{ presets: cfg.presets || [] }])[0];
  const p0 = (g0.presets || [{ tones: [] }])[0];
  const map = {
    "[data-group-row]": cfg.groups ? ssrRow(cfg.groups.map((g) => g.label)) : null,
    "[data-preset-row]": ssrRow((g0.presets || []).map((p) => p.label)),
    "[data-tone-row]": ssrRow((p0.tones || []).map((t) => t.name)),
    "[data-mode-row]": null,
    "[data-source]": makeEl("div"),
    "[data-badge]": makeEl("span"),
    "[data-output]": makeEl("p"),
    "[data-sub]": makeEl("p"),
    "[data-copy]": makeEl("button"),
    "[data-copy-label]": makeEl("span", { textContent: "Copy" }),
    "[data-notes-input]": null,
  };
  root.querySelector = (sel) => map[sel] || null;
  const dataEl = makeEl("script", { textContent: JSON.stringify(cfg) });
  global.document = {
    readyState: "complete",
    body,
    activeElement: body,
    createElement: (t) => makeEl(t),
    querySelector: (sel) => (sel === "[data-tool]" ? root : null),
    getElementById: (id) => (id === "tool-data" ? dataEl : null),
    execCommand: () => true,
  };
  global.navigator = {};
  delete require.cache[require.resolve(path)];
  require(path);
  return map;
}
const trCfg = JSON.parse(trRaw);
const trMap = mountPresets(trCfg);
const ptIdx = trCfg.groups.findIndex((g) => g.outLang === "pt");
trMap["[data-group-row]"].children[ptIdx].trigger("click");
const ptLang = trMap["[data-output]"].lang;
const ptText = trMap["[data-output]"].textContent;
const idIdx = trCfg.groups.findIndex((g) => g.outLang === "id");
trMap["[data-group-row]"].children[idIdx].trigger("click");
const idLang = trMap["[data-output]"].lang;
const idText = trMap["[data-output]"].textContent;
const frIdx = trCfg.groups.findIndex((g) => g.lang === "fr");
trMap["[data-group-row]"].children[frIdx].trigger("click");
const frPresetCount = trMap["[data-preset-row]"].children.length;

const voCfg = JSON.parse(voRaw);
const voMap = mountPresets(voCfg);
const voPresets = voCfg.groups ? voCfg.groups[0].presets : voCfg.presets;
const hiPresetIdx = voPresets.findIndex((p) => p.outLang === "hi" || (p.tones[0] && p.tones[0].lang === "hi"));
voMap["[data-preset-row]"].children[hiPresetIdx].trigger("click");
const voHiLang = voMap["[data-output]"].lang;
const voHiText = voMap["[data-output]"].textContent;
process.stdout.write(JSON.stringify({ ptLang, ptText, idLang, idText, frPresetCount, voHiLang, voHiText }));
"""
        proc = subprocess.run(
            ["node", "-e", probe, tools_js, translator_cfg.group(1), voice_cfg.group(1)],
            check=True,
            capture_output=True,
            text=True,
        )
        res = json.loads(proc.stdout)
        self.assertEqual(res["ptLang"], "pt")
        self.assertTrue(len(res["ptText"]) > 10)
        self.assertEqual(res["idLang"], "id")
        self.assertTrue(len(res["idText"]) > 10)
        self.assertEqual(res["frPresetCount"], 1)
        self.assertEqual(res["voHiLang"], "hi")
        self.assertEqual(res["voHiText"], build.VOICE_EX_HINDI_OUT)

    def test_tools_js_and_css_are_purely_local_and_safe(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        self.assertTrue(os.path.isfile(tools_js), "Missing web/tools/tools.js")
        with open(tools_js, encoding="utf-8") as fh:
            js_text = fh.read()
        for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage"):
            self.assertNotIn(forbidden, js_text)
        with open(os.path.join(TOOLS_DIR, "site.css"), encoding="utf-8") as css_fh:
            css_text = css_fh.read()
        for selector in (".tool-card", ".tool-dock", ".tool-chip", ".tool-res", ".style-actions", ".invite-code-box"):
            self.assertIn(selector, css_text)
        self.assertIn("overflow-wrap: anywhere", css_text)

    def test_custom_style_hash_query_xss_and_dom_preview(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        probe = r"""
const path = process.argv[1];
const {
  encodeShareComponent,
  truncateUtf16Safe,
  parseSharedStyleLocation,
  buildAddStyleDeepLink,
} = require(path);

const emoji51 = "A".repeat(49) + "🔥";
const emoji151 = "B".repeat(149) + "🙏";
const encodedDot = encodeShareComponent("Keep dates exact.");
const hashWins = parseSharedStyleLocation("#n=Polite%20Hinglish&p=Keep%20dates%20exact%2E", "?n=Ignored&p=Ignored");
const queryFallback = parseSharedStyleLocation("", "?n=" + encodeURIComponent(emoji51) + "&p=" + encodeURIComponent(emoji151));
const malformed = parseSharedStyleLocation("#n=%E0%A4%A&p=Clean%20output", "");
const blankRejected = parseSharedStyleLocation("#n=%20%0A%09&p=Prompt", "");
const bidiStripped = parseSharedStyleLocation("#n=" + encodeURIComponent("Polite\u202E\u0085\u2066") + "&p=" + encodeURIComponent("Clean\u202D prompt\u200F"), "");
const xssLink = buildAddStyleDeepLink("javascript:alert(1)", "<img src=x onerror=alert(1)>");

function makeNode(tag, attrs = {}) {
  const listeners = {};
  const el = {
    tagName: tag.toUpperCase(),
    dataset: Object.assign({}, attrs.dataset || {}),
    attributes: {},
    children: [],
    style: {},
    textContent: attrs.textContent || "",
    href: attrs.href || "",
    hidden: Boolean(attrs.hidden),
    disabled: false,
    scrolled: false,
    hasAttribute(k) { return Object.prototype.hasOwnProperty.call(el.attributes, k); },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger(ev, eventObj = {}) { (listeners[ev] || []).forEach((fn) => fn(eventObj)); },
    setAttribute(k, v) { el.attributes[k] = String(v); if (k === "href") el.href = String(v); },
    getAttribute(k) { return el.attributes[k]; },
    appendChild(ch) { ch.children = ch.children || []; el.children.push(ch); return ch; },
    remove() {},
    focus() { if (global.document) global.document.activeElement = el; },
    scrollIntoView() { el.scrolled = true; },
    select() {},
  };
  return el;
}

function runPreview(hash, search) {
  const root = makeNode("div", { dataset: { tool: "custom-style" } });
  const skipEl = makeNode("a", { href: "#main" });
  const mainEl = makeNode("main");
  const map = {
    "[data-style-valid]": makeNode("div", { hidden: true }),
    "[data-style-empty]": makeNode("div", { hidden: false }),
    "[data-style-name]": makeNode("h2"),
    "[data-style-name-count]": makeNode("span"),
    "[data-output]": makeNode("p"),
    "[data-style-prompt-count]": makeNode("span"),
    "[data-add-style]": makeNode("a", { href: "ui://smartype/custom-style" }),
    "[data-copy]": makeNode("button"),
    "[data-copy-label]": makeNode("span", { textContent: "Copy" }),
  };
  root.querySelector = (sel) => map[sel] || null;
  const winListeners = {};
  global.window = {
    location: { hash, search },
    addEventListener: (ev, fn) => { winListeners[ev] = fn; },
  };
  global.document = {
    readyState: "complete",
    body: makeNode("body"),
    activeElement: null,
    createElement: (t) => makeNode(t),
    querySelector: (sel) => {
      if (sel === "[data-tool]") return root;
      if (sel === 'a.skip[href="#main"]') return skipEl;
      return null;
    },
    getElementById: (id) => (id === "main" ? mainEl : null),
    execCommand: () => true,
  };
  global.navigator = {};
  delete require.cache[require.resolve(path)];
  require(path);
  return { map, winListeners, win: global.window, skipEl, mainEl, doc: global.document };
}

const validScene = runPreview("#n=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E&p=Line%201%0D%0ALine%202.", "");
const validDom = validScene.map;
const emptyDom = runPreview("", "").map;

const skipScene = runPreview("#n=First&p=One", "");
const skipEv = { defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
skipScene.skipEl.trigger("click", skipEv);
if (!skipEv.defaultPrevented) {
  skipScene.win.location.hash = "#main";
  if (skipScene.winListeners.hashchange) skipScene.winListeners.hashchange();
}
const afterSkip = {
  defaultPrevented: skipEv.defaultPrevented,
  hash: skipScene.win.location.hash,
  focusedMain: skipScene.doc.activeElement === skipScene.mainEl,
  tabIndex: skipScene.mainEl.getAttribute("tabindex"),
  scrolled: skipScene.mainEl.scrolled,
  validShown: !skipScene.map["[data-style-valid]"].hidden && skipScene.map["[data-style-empty]"].hidden,
  copyEnabled: !skipScene.map["[data-copy]"].disabled,
};

const hashScene = runPreview("#n=First&p=One", "");
hashScene.win.location.hash = "#n=Second&p=Two";
hashScene.winListeners.hashchange();
const afterSecond = {
  validShown: !hashScene.map["[data-style-valid]"].hidden && hashScene.map["[data-style-empty]"].hidden,
  name: hashScene.map["[data-style-name]"].textContent,
  prompt: hashScene.map["[data-output]"].textContent,
  copyEnabled: !hashScene.map["[data-copy]"].disabled,
};
hashScene.win.location.hash = "#n=OnlyName";
hashScene.winListeners.hashchange();
const afterInvalid = {
  emptyShown: hashScene.map["[data-style-valid]"].hidden && !hashScene.map["[data-style-empty]"].hidden,
  copyDisabled: Boolean(hashScene.map["[data-copy]"].disabled),
};

process.stdout.write(JSON.stringify({
  trunc49: truncateUtf16Safe(emoji51, 50),
  trunc149: truncateUtf16Safe(emoji151, 150),
  encodedDotEndsWith2E: encodedDot.endsWith("%2E"),
  hashWins,
  queryNameLen: queryFallback.name.length,
  queryPromptLen: queryFallback.prompt.length,
  malformedValid: malformed.valid,
  blankValid: blankRejected.valid,
  bidiStripped,
  xssLink,
  validShown: !validDom["[data-style-valid]"].hidden && validDom["[data-style-empty]"].hidden,
  validName: validDom["[data-style-name]"].textContent,
  validNameCount: validDom["[data-style-name-count]"].textContent,
  validPrompt: validDom["[data-output]"].textContent,
  validHref: validDom["[data-add-style]"].href,
  emptyShown: validDom !== emptyDom && emptyDom["[data-style-valid]"].hidden && !emptyDom["[data-style-empty]"].hidden,
  afterSecond,
  afterInvalid,
  afterSkip,
}));
"""
        proc = subprocess.run(["node", "-e", probe, tools_js], check=True, capture_output=True, text=True)
        res = json.loads(proc.stdout)
        self.assertEqual(res["trunc49"], "A" * 49)
        self.assertEqual(res["trunc149"], "B" * 149)
        self.assertTrue(res["encodedDotEndsWith2E"])
        self.assertEqual(res["hashWins"], {"valid": True, "name": "Polite Hinglish", "prompt": "Keep dates exact."})
        self.assertEqual(res["queryNameLen"], 49)
        self.assertEqual(res["queryPromptLen"], 149)
        self.assertTrue(res["malformedValid"])
        self.assertFalse(res["blankValid"])
        self.assertEqual(res["bidiStripped"], {"valid": True, "name": "Polite", "prompt": "Clean prompt"})
        self.assertTrue(res["xssLink"].startswith("ui://smartype/custom-style?name="))
        self.assertNotIn("javascript:alert", res["xssLink"])
        self.assertTrue(res["validShown"])
        self.assertEqual(res["validName"], "<img src=x onerror=alert(1)>")
        self.assertEqual(res["validNameCount"], "28 / 50")
        self.assertEqual(res["validPrompt"], "Line 1\nLine 2.")
        self.assertTrue(res["validHref"].startswith("ui://smartype/custom-style?name="))
        self.assertTrue(res["emptyShown"])
        self.assertEqual(res["afterSecond"], {"validShown": True, "name": "Second", "prompt": "Two", "copyEnabled": True})
        self.assertEqual(res["afterInvalid"], {"emptyShown": True, "copyDisabled": True})
        self.assertEqual(
            res["afterSkip"],
            {
                "defaultPrevented": True,
                "hash": "#n=First&p=One",
                "focusedMain": True,
                "tabIndex": "-1",
                "scrolled": True,
                "validShown": True,
                "copyEnabled": True,
            },
        )

    def test_invite_hash_query_referrer_copy_and_skip_link(self):
        tools_js = os.path.join(TOOLS_DIR, "tools.js")
        default_play = build.play_store_cta_url("invite")
        probe = r"""
const path = process.argv[1];
const defaultPlay = process.argv[2];
const {
  parseInviteLocation,
  buildInvitePlayUrl,
  buildOpenInviteDeepLink,
} = require(path);

const unit = {
  hashLower: parseInviteLocation("#c=k7p4m9x2", ""),
  queryValid: parseInviteLocation("", "?c=K7P4M9X2"),
  mainHashFallsBackToQuery: parseInviteLocation("#main", "?c=K7P4M9X2"),
  hashWinsOverQuery: parseInviteLocation("#c=k7p4m9x2", "?c=BBBB2222"),
  explicitBadHashOverridesQuery: parseInviteLocation("#c=BAD", "?c=BBBB2222"),
  ignoresCredits: parseInviteLocation("#c=k7p4m9x2&credits=999", "?credits=999"),
  rejectZero: parseInviteLocation("#c=K7P4M9X0", ""),
  rejectOne: parseInviteLocation("#c=K7P4M9X1", ""),
  rejectI: parseInviteLocation("#c=K7P4M9XI", ""),
  rejectO: parseInviteLocation("#c=K7P4M9XO", ""),
  rejectShort: parseInviteLocation("#c=K7P4M9X", ""),
  rejectLong: parseInviteLocation("#c=K7P4M9X22", ""),
  rejectXss: parseInviteLocation("#c=%3Cscript%3Ealert(1)%3C%2Fscript%3E", ""),
  rejectEmptyHash: parseInviteLocation("#", ""),
  playUrlValid: buildInvitePlayUrl("k7p4m9x2", defaultPlay),
  playUrlInvalid: buildInvitePlayUrl("BAD", defaultPlay),
  deepLinkValid: buildOpenInviteDeepLink("k7p4m9x2"),
  deepLinkInvalid: buildOpenInviteDeepLink("<script>alert(1)</script>"),
};

function makeNode(tag, attrs = {}) {
  const listeners = {};
  const el = {
    tagName: tag.toUpperCase(),
    dataset: Object.assign({}, attrs.dataset || {}),
    attributes: attrs.href ? { href: String(attrs.href) } : {},
    children: [],
    style: {},
    textContent: attrs.textContent || "",
    href: attrs.href || "",
    hidden: Boolean(attrs.hidden),
    disabled: false,
    scrolled: false,
    hasAttribute(k) { return Object.prototype.hasOwnProperty.call(el.attributes, k); },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger(ev, eventObj = {}) { (listeners[ev] || []).forEach((fn) => fn(eventObj)); },
    setAttribute(k, v) { el.attributes[k] = String(v); if (k === "href") el.href = String(v); },
    getAttribute(k) { return el.attributes[k]; },
    appendChild(ch) { ch.children = ch.children || []; el.children.push(ch); return ch; },
    remove() {},
    focus() { if (global.document) global.document.activeElement = el; },
    scrollIntoView() { el.scrolled = true; },
    select() {},
  };
  return el;
}

function runInvite(hash, search, clipboardMode) {
  const root = makeNode("div", { dataset: { tool: "invite" } });
  const skipEl = makeNode("a", { href: "#main" });
  const mainEl = makeNode("main");
  const headerPlay = makeNode("a", { href: defaultPlay });
  const menuPlay = makeNode("a", { href: defaultPlay });
  const dockPlay = makeNode("a", { href: defaultPlay });
  const stripPlay = makeNode("a", { href: defaultPlay });
  const allPlayLinks = [headerPlay, menuPlay, dockPlay, stripPlay];
  const map = {
    "[data-invite-valid]": makeNode("div", { hidden: true }),
    "[data-invite-fallback]": makeNode("div", { hidden: false }),
    "[data-invite-code]": makeNode("code", { textContent: "--------" }),
    "[data-copy-invite-code]": makeNode("button"),
    "[data-copy-label]": makeNode("span", { textContent: "Copy code" }),
    "[data-invite-play]": dockPlay,
    "[data-open-invite]": makeNode("a", { href: "ui://smartype/invite" }),
  };
  root.querySelector = (sel) => map[sel] || null;
  const winListeners = {};
  global.window = {
    location: { hash, search },
    addEventListener: (ev, fn) => { winListeners[ev] = fn; },
  };
  let execCalls = 0;
  let execResult = true;
  global.document = {
    readyState: "complete",
    body: makeNode("body"),
    activeElement: null,
    createElement: (t) => makeNode(t),
    querySelector: (sel) => {
      if (sel === "[data-tool]") return root;
      if (sel === 'a.skip[href="#main"]') return skipEl;
      return null;
    },
    querySelectorAll: (sel) => {
      if (sel === 'a[href^="https://play.google.com/store/apps/details?id=bha.keys.smartype"]') return allPlayLinks;
      return [];
    },
    getElementById: (id) => (id === "main" ? mainEl : null),
    execCommand: () => { execCalls += 1; return execResult; },
  };
  Object.defineProperty(global, "navigator", {
    value: Array.isArray(clipboardMode)
      ? { clipboard: { writeText: (txt) => { clipboardMode.push(txt); return Promise.resolve(); } } }
      : clipboardMode === "reject"
      ? { clipboard: { writeText: () => Promise.reject(new Error("denied")) } }
      : {},
    configurable: true,
    writable: true,
  });
  delete require.cache[require.resolve(path)];
  require(path);
  return {
    map,
    allPlayLinks,
    winListeners,
    win: global.window,
    skipEl,
    mainEl,
    doc: global.document,
    getExecCalls: () => execCalls,
    setExecResult: (val) => { execResult = val; },
  };
}

(async () => {
  const copied = [];
  const validScene = runInvite("#c=k7p4m9x2&credits=999", "", copied);
  validScene.map["[data-copy-invite-code]"].trigger("click");
  await Promise.resolve();
  const afterCopyLabel = validScene.map["[data-copy-label]"].textContent;

  const rejectScene = runInvite("#c=K7P4M9X2", "", "reject");
  rejectScene.map["[data-copy-invite-code]"].trigger("click");
  await Promise.resolve();
  await Promise.resolve();
  const rejectFallback = {
    execCallsAfterSuccess: rejectScene.getExecCalls(),
    labelAfterSuccess: rejectScene.map["[data-copy-label]"].textContent,
  };
  rejectScene.map["[data-copy-label]"].textContent = "Copy code";
  rejectScene.setExecResult(false);
  rejectScene.map["[data-copy-invite-code]"].trigger("click");
  await Promise.resolve();
  await Promise.resolve();
  rejectFallback.execCallsAfterFail = rejectScene.getExecCalls();
  rejectFallback.labelAfterFail = rejectScene.map["[data-copy-label]"].textContent;

  const queryScene = runInvite("", "?c=K7P4M9X2");
  const invalidScene = runInvite("#c=%3Cscript%3Ealert(1)%3C%2Fscript%3E&credits=999", "");

  const skipScene = runInvite("#c=K7P4M9X2", "");
  const skipEv = { defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
  skipScene.skipEl.trigger("click", skipEv);
  if (!skipEv.defaultPrevented) {
    skipScene.win.location.hash = "#main";
    if (skipScene.winListeners.hashchange) skipScene.winListeners.hashchange();
  }
  const afterSkip = {
    defaultPrevented: skipEv.defaultPrevented,
    hash: skipScene.win.location.hash,
    focusedMain: skipScene.doc.activeElement === skipScene.mainEl,
    tabIndex: skipScene.mainEl.getAttribute("tabindex"),
    scrolled: skipScene.mainEl.scrolled,
    validShown: !skipScene.map["[data-invite-valid]"].hidden && skipScene.map["[data-invite-fallback]"].hidden,
  };

  const hashCopied = [];
  const hashScene = runInvite("#c=K7P4M9X2", "", hashCopied);
  hashScene.map["[data-copy-invite-code]"].trigger("click");
  await Promise.resolve();
  hashScene.win.location.hash = "#c=w3r8t6y4";
  hashScene.winListeners.hashchange();
  const afterSecondHash = {
    code: hashScene.map["[data-invite-code]"].textContent,
    allPlayHrefs: hashScene.allPlayLinks.map((a) => a.href),
    openHref: hashScene.map["[data-open-invite]"].href,
    validShown: !hashScene.map["[data-invite-valid]"].hidden && hashScene.map["[data-invite-fallback]"].hidden,
    copyLabelReset: hashScene.map["[data-copy-label]"].textContent,
  };
  hashScene.win.location.hash = "#c=INVALID0";
  hashScene.winListeners.hashchange();
  const afterInvalidHash = {
    code: hashScene.map["[data-invite-code]"].textContent,
    allPlayHrefs: hashScene.allPlayLinks.map((a) => a.href),
    openHref: hashScene.map["[data-open-invite]"].href,
    fallbackShown: hashScene.map["[data-invite-valid]"].hidden && !hashScene.map["[data-invite-fallback]"].hidden,
    copyDisabled: Boolean(hashScene.map["[data-copy-invite-code]"].disabled),
  };
  hashScene.win.location.hash = "#c=m3n4p5q6";
  hashScene.winListeners.hashchange();
  hashScene.map["[data-copy-invite-code]"].trigger("click");
  await Promise.resolve();
  const afterRecoveredHash = {
    code: hashScene.map["[data-invite-code]"].textContent,
    copyDisabled: Boolean(hashScene.map["[data-copy-invite-code]"].disabled),
    copied: hashCopied,
  };

  process.stdout.write(JSON.stringify({
    unit,
    validDom: {
      validShown: !validScene.map["[data-invite-valid]"].hidden && validScene.map["[data-invite-fallback]"].hidden,
      code: validScene.map["[data-invite-code]"].textContent,
      allPlayHrefs: validScene.allPlayLinks.map((a) => a.href),
      openHref: validScene.map["[data-open-invite]"].href,
      copied,
      afterCopyLabel,
    },
    rejectFallback,
    queryDom: {
      validShown: !queryScene.map["[data-invite-valid]"].hidden && queryScene.map["[data-invite-fallback]"].hidden,
      code: queryScene.map["[data-invite-code]"].textContent,
      allPlayHrefs: queryScene.allPlayLinks.map((a) => a.href),
    },
    invalidDom: {
      fallbackShown: invalidScene.map["[data-invite-valid]"].hidden && !invalidScene.map["[data-invite-fallback]"].hidden,
      allPlayHrefs: invalidScene.allPlayLinks.map((a) => a.href),
      openHref: invalidScene.map["[data-open-invite]"].href,
      code: invalidScene.map["[data-invite-code]"].textContent,
    },
    afterSkip,
    afterSecondHash,
    afterInvalidHash,
    afterRecoveredHash,
  }));
})();
"""
        proc = subprocess.run(["node", "-e", probe, tools_js, default_play], check=True, capture_output=True, text=True)
        res = json.loads(proc.stdout)
        expected_ref_play = (
            "https://play.google.com/store/apps/details?id=bha.keys.smartype"
            "&referrer=utm_source%3Din_app_referral%26utm_medium%3Dshare_sheet%26st_ref%3DK7P4M9X2"
        )
        self.assertEqual(res["unit"]["hashLower"], {"valid": True, "code": "K7P4M9X2"})
        self.assertEqual(res["unit"]["queryValid"], {"valid": True, "code": "K7P4M9X2"})
        self.assertEqual(res["unit"]["mainHashFallsBackToQuery"], {"valid": True, "code": "K7P4M9X2"})
        self.assertEqual(res["unit"]["hashWinsOverQuery"], {"valid": True, "code": "K7P4M9X2"})
        self.assertEqual(res["unit"]["explicitBadHashOverridesQuery"], {"valid": False, "code": ""})
        self.assertEqual(res["unit"]["ignoresCredits"], {"valid": True, "code": "K7P4M9X2"})
        for bad_key in ("rejectZero", "rejectOne", "rejectI", "rejectO", "rejectShort", "rejectLong", "rejectXss", "rejectEmptyHash"):
            self.assertEqual(res["unit"][bad_key], {"valid": False, "code": ""}, bad_key)
        self.assertEqual(res["unit"]["playUrlValid"], expected_ref_play)
        self.assertNotIn("%25", res["unit"]["playUrlValid"])
        self.assertEqual(res["unit"]["playUrlInvalid"], default_play)
        self.assertEqual(res["unit"]["deepLinkValid"], "ui://smartype/invite?code=K7P4M9X2")
        self.assertEqual(res["unit"]["deepLinkInvalid"], "ui://smartype/invite")

        self.assertEqual(
            res["validDom"],
            {
                "validShown": True,
                "code": "K7P4M9X2",
                "allPlayHrefs": [expected_ref_play] * 4,
                "openHref": "ui://smartype/invite?code=K7P4M9X2",
                "copied": ["K7P4M9X2"],
                "afterCopyLabel": "Copied",
            },
        )
        self.assertEqual(
            res["rejectFallback"],
            {
                "execCallsAfterSuccess": 1,
                "labelAfterSuccess": "Copied",
                "execCallsAfterFail": 2,
                "labelAfterFail": "Copy code",
            },
        )
        self.assertEqual(
            res["queryDom"],
            {
                "validShown": True,
                "code": "K7P4M9X2",
                "allPlayHrefs": [expected_ref_play] * 4,
            },
        )
        self.assertEqual(
            res["invalidDom"],
            {
                "fallbackShown": True,
                "allPlayHrefs": [default_play] * 4,
                "openHref": "ui://smartype/invite",
                "code": "--------",
            },
        )
        self.assertEqual(
            res["afterSkip"],
            {
                "defaultPrevented": True,
                "hash": "#c=K7P4M9X2",
                "focusedMain": True,
                "tabIndex": "-1",
                "scrolled": True,
                "validShown": True,
            },
        )
        expected_second_play = (
            "https://play.google.com/store/apps/details?id=bha.keys.smartype"
            "&referrer=utm_source%3Din_app_referral%26utm_medium%3Dshare_sheet%26st_ref%3DW3R8T6Y4"
        )
        self.assertEqual(
            res["afterSecondHash"],
            {
                "code": "W3R8T6Y4",
                "allPlayHrefs": [expected_second_play] * 4,
                "openHref": "ui://smartype/invite?code=W3R8T6Y4",
                "validShown": True,
                "copyLabelReset": "Copy code",
            },
        )
        self.assertEqual(
            res["afterInvalidHash"],
            {
                "code": "--------",
                "allPlayHrefs": [default_play] * 4,
                "openHref": "ui://smartype/invite",
                "fallbackShown": True,
                "copyDisabled": True,
            },
        )
        self.assertEqual(
            res["afterRecoveredHash"],
            {
                "code": "M3N4P5Q6",
                "copyDisabled": False,
                "copied": ["K7P4M9X2", "M3N4P5Q6"],
            },
        )


class WebMicroToolsTests(unittest.TestCase):
    def _assert_common_tool_contract(self, slug, html_text):
        self.assertIn(f'<link rel="canonical" href="https://smartype.in/{slug}">', html_text)
        self.assertIn(f'<meta property="og:url" content="https://smartype.in/{slug}">', html_text)
        self.assertIn("tools.js", html_text)
        self.assertRegex(
            html_text,
            re.compile(r'<div class="tool-res"[^>]*>.*?</div>\s*<div class="tool-dock">.*?play-chip.*?Get it on Google Play', re.DOTALL),
        )
        m = re.search(r'<script id="tool-data" type="application/json">(.*?)</script>', html_text, flags=re.DOTALL)
        self.assertIsNotNone(m, f"Missing #tool-data JSON on {slug}")
        payload = json.loads(m.group(1))
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, html_text.lower())
        return payload

    def test_polite_whatsapp_rewriter_page(self):
        html_text = build.polite_whatsapp_rewriter()
        payload = self._assert_common_tool_contract("polite-whatsapp-rewriter", html_text)
        self.assertIn("Polite WhatsApp message rewriter", html_text)
        self.assertGreaterEqual(len(payload["presets"]), 4)
        for style_name in ("Polite", "Professional", "Empathetic", "Firm"):
            self.assertIn(style_name, html_text)

    def test_ai_tone_translator_multilanguage_page(self):
        html_text = build.ai_tone_translator()
        payload = self._assert_common_tool_contract("ai-tone-translator", html_text)
        self.assertIn("English-to-Hindi", html_text)
        group_labels = [g["label"] for g in payload["groups"]]
        for expected_pair in (
            "English → Hindi",
            "English → Portuguese",
            "English → Indonesian",
            "English → Spanish",
            "Arabic → English",
            "French → English",
        ):
            self.assertTrue(
                any(expected_pair in label for label in group_labels),
                f"Missing {expected_pair} in {group_labels}",
            )
        for unshipped_pair in ("Telugu", "Tamil"):
            self.assertFalse(any(unshipped_pair in label for label in group_labels))
        arabic_group = next(g for g in payload["groups"] if "Arabic → English" in g["label"])
        self.assertEqual(arabic_group.get("dir"), "rtl")
        self.assertEqual(arabic_group.get("lang"), "ar")
        self.assertEqual(arabic_group.get("outLang"), "en")
        hindi_group = next(g for g in payload["groups"] if "English → Hindi" in g["label"])
        self.assertEqual(hindi_group.get("outLang"), "hi")
        self.assertIn('data-output lang="hi"', html_text)
        self.assertIn('role="group" aria-label="1. Choose a language pair"', html_text)
        self.assertIn("21 languages", html_text)
        self.assertNotRegex(html_text, r"\b31(?:\s+|[-\s])(?:language|translation)")

    def test_ai_tone_translator_includes_portuguese_and_indonesian_presets(self):
        html_text = build.ai_tone_translator()
        payload = self._assert_common_tool_contract("ai-tone-translator", html_text)
        groups_by_label = {g["label"]: g for g in payload["groups"]}
        self.assertIn("English → Portuguese (Português)", groups_by_label)
        self.assertIn("English → Indonesian (Bahasa Indonesia)", groups_by_label)

        pt_group = groups_by_label["English → Portuguese (Português)"]
        self.assertEqual(pt_group.get("outLang"), "pt")
        self.assertGreaterEqual(len(pt_group["presets"]), 2)
        for preset in pt_group["presets"]:
            tone_names = [t["name"] for t in preset["tones"]]
            self.assertTrue(any("Polite" in n for n in tone_names), f"Missing Polite in {tone_names}")
            self.assertTrue(any("Casual" in n for n in tone_names), f"Missing Casual in {tone_names}")

        id_group = groups_by_label["English → Indonesian (Bahasa Indonesia)"]
        self.assertEqual(id_group.get("outLang"), "id")
        self.assertGreaterEqual(len(id_group["presets"]), 2)
        for preset in id_group["presets"]:
            tone_names = [t["name"] for t in preset["tones"]]
            self.assertTrue(any("Polite" in n for n in tone_names), f"Missing Polite in {tone_names}")
            self.assertTrue(any("Casual" in n for n in tone_names), f"Missing Casual in {tone_names}")

    def test_voice_typing_keyboard_page_covers_60s_spoken_instructions_21_languages_and_privacy(self):
        self.assertTrue(hasattr(build, "voice_typing_keyboard"), "Missing voice_typing_keyboard() in build.py")
        html_text = build.voice_typing_keyboard()
        payload = self._assert_common_tool_contract("voice-typing-keyboard", html_text)
        self.assertEqual(len(re.findall(r"<h1\b", html_text)), 1)
        self.assertIn('data-tool="presets"', html_text)
        self.assertIn("speech to text", html_text.lower())
        self.assertIn("voice typing", html_text.lower())
        for term in (
            "60",
            "21",
            "50+",
            "finished text",
            "password",
            "incognito",
            "system voice input",
            "utm_campaign%3Dvoice-typing-keyboard",
        ):
            self.assertIn(term, html_text)
        self.assertNotRegex(html_text, r"\b31(?:\s+|[-\s])(?:language|translation)")
        lowered = html_text.lower()
        self.assertTrue("do not store" in lowered or "not stored" in lowered)
        self.assertIn("train models", lowered)
        for wrong_on_device_claim in (
            "speech becomes text on your phone",
            "speech to text on your phone",
            "speech is turned into text on your phone",
        ):
            self.assertNotIn(wrong_on_device_claim, lowered)

        groups = payload.get("groups") or [{"presets": payload.get("presets", [])}]
        all_raws = [p.get("raw", "") for g in groups for p in g.get("presets", [])]
        self.assertIn(VERIFIED_VOICE_FORMAL, all_raws)
        self.assertIn(VERIFIED_VOICE_HINDI, all_raws)
        all_outputs = " ".join(
            t["out"] for g in groups for p in g.get("presets", []) for t in p.get("tones", [])
        )
        self.assertRegex(all_outputs, r"[\u0900-\u097F]", "Expected Devanagari Hindi voice output")
        self.assertNotRegex(all_outputs, r"[\u0C00-\u0C7F]", "Must not claim Telugu AI voice translation")
        self.assertNotRegex(all_outputs, r"[\u0B80-\u0BFF]", "Must not claim Tamil AI voice translation")

        for cross_page in (build.home(), build.compare(), build.languages_page(), build.ai_tone_translator()):
            self.assertIn('href="/voice-typing-keyboard"', cross_page)

    def test_rough_notes_to_neat_list_page(self):
        html_text = build.rough_notes_to_neat_list()
        payload = self._assert_common_tool_contract("rough-notes-to-neat-list", html_text)
        self.assertIn("Rough-notes-to-neat-list formatter", html_text)
        self.assertIn("<textarea", html_text)
        self.assertIn('maxlength="2000"', html_text)
        self.assertIn('role="group" aria-label="Output format"', html_text)
        mode_ids = [m["id"] for m in payload["modes"]]
        self.assertEqual(mode_ids, ["bullets", "numbered", "checklist", "table"])
        escaped = build.micro_tool_page("t.html", "T", "D", "K", "H", "L", "<div></div>", "S", "P", {"x": "</script>"})
        self.assertIn(r"<\/script>", escaped)

    def test_custom_style_preview_page_and_play_fallback(self):
        html_text = build.custom_style_preview()
        self.assertIn('<meta name="robots" content="noindex">', html_text)
        self.assertIn('<meta name="referrer" content="no-referrer">', html_text)
        self.assertNotIn('<link rel="canonical"', html_text)
        self.assertIn('data-tool="custom-style"', html_text)
        self.assertIn("data-add-style", html_text)
        self.assertIn("Add to SmarType", html_text)
        self.assertIn("ui://smartype/custom-style", html_text)
        self.assertIn("New style", html_text)
        self.assertIn("tools.js", html_text)
        self.assertRegex(
            html_text,
            re.compile(r'<div aria-live="polite">\s*<div data-style-valid hidden>.*<div class="style-empty" data-style-empty>', re.DOTALL),
        )
        self.assertNotIn("up to 20 custom styles", html_text.lower())
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, html_text.lower())

    def test_invite_preview_page_is_value_neutral_noindex_and_accessible(self):
        html_text = build.invite_preview()
        self.assertIn('<meta name="robots" content="noindex,nofollow">', html_text)
        self.assertIn('<meta name="referrer" content="no-referrer">', html_text)
        self.assertNotIn('<link rel="canonical"', html_text)
        self.assertNotIn("hreflang=", html_text)
        self.assertNotIn('property="og:url"', html_text)
        self.assertNotIn("BreadcrumbList", html_text)
        self.assertNotIn("aria-disabled", html_text.lower())
        self.assertIn("tools.js", html_text)
        for hook in (
            'data-tool="invite"',
            "data-invite-valid",
            "data-invite-fallback",
            "data-invite-code",
            "data-copy-invite-code",
            "data-copy-label",
            "data-invite-play",
            "data-open-invite",
        ):
            self.assertIn(hook, html_text)
        self.assertIn("ui://smartype/invite", html_text)
        expected_play = html.escape(build.play_store_cta_url("invite"), quote=True)
        self.assertIn(f'href="{expected_play}" data-invite-play', html_text)
        self.assertRegex(
            html_text,
            re.compile(r'<div aria-live="polite">\s*<div[^>]*data-invite-valid[^>]*hidden>.*<div[^>]*data-invite-fallback[^>]*>', re.DOTALL),
        )
        body_no_svg = re.sub(r"<head>.*?</head>", " ", html_text, flags=re.DOTALL)
        body_no_svg = re.sub(r"<svg\b.*?</svg>", " ", body_no_svg, flags=re.DOTALL)
        visible_text = re.sub(r"<[^>]+>", " ", body_no_svg)
        self.assertNotIn("50", visible_text)
        invite_llms_line = next(line for line in build.llms_txt().splitlines() if "https://smartype.in/invite" in line)
        self.assertNotIn("50", invite_llms_line)
        for unshipped in ("friendly", "concise", "emoji search", "smartype pro"):
            self.assertNotIn(unshipped, html_text.lower())
        with open(os.path.join(REPO_DIR, "web", "tools", "site.css"), encoding="utf-8") as fh:
            css_text = fh.read()
        self.assertIn(".page-wide .style-name", css_text)
        self.assertIn(".style-actions .btn { padding: 10px 20px;", css_text)


if __name__ == "__main__":
    unittest.main()

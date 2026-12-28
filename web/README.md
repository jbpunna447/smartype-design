# SmarType website

The keyboard's website: product pages, four browser tools, Android keyboard buyer guides, the engineering blog, Privacy policy, Terms, Help, and Contact. Static HTML and CSS, no framework.

- Build: `python3 web/tools/build.py` writes `web/site`. Edit `web/tools/build.py` (pages), `web/content/blog/*.md` (buyer guides), and `web/tools/site.css`, never `web/site` by hand.
- Brand marks, favicons, illustrations, and the store screenshots come from `design/assets`, so rebuild after changing those.
- Vercel serves `web/site` (root directory `web/site` in the website's Vercel project), published through the mirror to `jbpunna447/smartype-design`.
- The privacy policy and terms pages reflect how the app works today and are published for Google Play.
- The blog index lives at `/blog`. It hosts five Android keyboard buyer guides from `web/content/blog/*.md` and the engineering article at `/blog/voice-dictation-architecture`.
- Nested article files use clean URLs. The builder creates their parent directories.
- Verify the site with `python3 -m unittest discover -s web/tools -p 'test_*.py'`.

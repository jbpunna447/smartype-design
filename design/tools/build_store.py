"""Renders the Play Store screenshots (site/store/frame-*.html, written by build_site.py) to 1080 × 1920 PNGs
without transparency, into assets/store/en. Run build_site.py first, then this, then build_site.py again.

    python tools/build_store.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import store  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = os.path.join(ROOT, "assets", "store", "en")


def _chrome_env():
    import tempfile
    home = tempfile.mkdtemp(prefix="smartype-chrome-")
    os.chmod(home, 0o700)
    os.makedirs(os.path.join(home, "Library", "Caches"), exist_ok=True)
    os.makedirs(os.path.join(home, "Library", "Application Support"), exist_ok=True)
    env = dict(os.environ, HOME=home)
    return home, env


def _shot(page, png, w, h, env):
    from PIL import Image
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--no-crashpad", "--disable-breakpad", "--use-mock-keychain",
                    "--virtual-time-budget=3000", f"--window-size={w},{h}", f"--screenshot={png}", "file://" + page],
                   check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Play wants a 24-bit PNG with no alpha.
    Image.open(png).convert("RGB").save(png, optimize=True)


def main():
    import shutil
    only = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    home, env = _chrome_env()
    try:
        for i, f in enumerate(store.FRAMES):
            sid = f["sid"]
            name = f"{i + 1:02d}-{sid}"
            if only and name not in only and sid not in only and f"{i + 1:02d}" not in only:
                continue
            page = os.path.join(ROOT, "site", "store", f"frame-{i + 1:02d}.html")
            png = os.path.join(OUT, f"{name}.png")
            _shot(page, png, store.W, store.H, env)
        for key, title, desc, fn, alt in store.FEATURES:
            name = f"feature-{key}"
            if only and name not in only:
                continue
            page = os.path.join(ROOT, "site", "store", f"feature-{key}.html")
            png = os.path.join(OUT, f"{name}.png")
            _shot(page, png, store.FW, store.FH, env)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    with open(os.path.join(OUT, "alt-text.txt"), "w") as fh:
        fh.write("".join(f"{i + 1:02d}-{f['sid']}.png\t{f['alt']}\n" for i, f in enumerate(store.FRAMES)))
        fh.write("".join(f"feature-{key}.png\t{alt}\n" for key, title, desc, fn, alt in store.FEATURES))
    print("screenshots written to", OUT)


if __name__ == "__main__":
    main()

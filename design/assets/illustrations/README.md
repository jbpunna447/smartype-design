# SmarType illustrations

The brand key as a character, in 12 moments. Built by `tools/build_illustrations.py` from `src/illustration_set.py`; don't edit the files by hand.

| File | What it is |
| --- | --- |
| `svg/<name>.svg`, `svg/<name>-dark.svg` | Animated (CSS), for light and dark surfaces |
| `still/<name>.svg`, `still/<name>-dark.svg` | Frozen at the key moment: use when the phone's "Remove animations" is on |
| `png/<name>@3x.png`, `png/<name>-dark@3x.png` | The still at 3x (600 px for heroes, 480 px for empty states), transparent background |

| Name | Screen | Size |
| --- | --- | --- |
| `art_welcome` | Setup, first page | 200 dp |
| `art_signin` | Setup, sign in | 200 dp |
| `art_done` | Setup, You're all set | 200 dp |
| `art_premium` | Premium | 200 dp |
| `art_ai` | SmarType AI settings | 200 dp |
| `art_empty_notes` | Notes, no notes yet | 160 dp |
| `art_empty_styles` | Writing styles, none yet | 160 dp |
| `art_empty_search` | Add language, no results | 160 dp |
| `art_empty_languages` | Keyboard languages, none | 160 dp |
| `art_empty_themes` | Themes, no custom themes | 160 dp |
| `art_empty_dictionary` | User dictionary, empty | 160 dp |
| `art_extension` | Extension not found | 160 dp |

## In the app

- Android splash and onboarding use static PNG resources. They need no runtime SVG renderer, animation library, or font download.
- Light and dark: use the `-dark` files on dark surfaces. In them, ink drawn straight onto the background turns light (`#E3EEF0`) and the spark uses the AI gradient.
- Do not bake translated text into Android artwork. Keep captions as live app text below the drawing.
- Never inside the keyboard. Empty states keep their words and button under the art.

## Offline Android export

Run `python3 design/tools/build_illustrations.py --android-only` from the repository root.
The exporter writes light/dark welcome, AI, and theme drawings to `android/`, at 600 px on a transparent square.
It uses the same source geometry and frozen moments as the web drawings.
It removes the welcome's two text nodes and omits the external font import.
Chrome renders with an isolated profile and blocked host resolution.
The empty speech bubble remains part of the drawing.

Run `java scripts/GenerateSignatureAssets.java` with JDK 21 to copy these exports into Android resources.
Run it again with `--check` to verify every Android output.
The Android generator also produces the padded native splash and the onboarding header vector.
It preserves the approved launcher variants.

The native splash shows the complete normal app icon at 128 dp in a 288 dp canvas.
Onboarding shows the welcome, AI, and theme drawings at 200 dp.
The welcome card's live caption uses `setup__welcome_illustration__caption`: `Sorry, running late!`.
Keep the caption outside the drawing so translations can wrap and scale.

# 🎄 3D ASCII Christmas Tree — Red Theme

A **rotating 3D** Christmas tree made **only from text characters** —
`* # % @ &` for the red branches, `o` for ornaments, `• ✦` for string
lights and a glowing `★` on top, in a **red, white and black** theme.

Every character is a point on a cone in 3D space. My own small
projection maths (no 3D library) rotates it with perspective and
depth shading — near branches are bigger and brighter, far branches
darker. It grows step by step: trunk → branches → snow → lights →
ornaments → gift boxes → star, under red aurora ribbons, shooting
stars, falling snow and a starry black sky.

![3D red ASCII Christmas tree preview](assets/preview.png)

![The tree growing and rotating](assets/preview.gif)

## ▶ Live demo

**https://abusufian777.github.io/ascii-christmas-tree/**

- **Drag** the tree with mouse or finger to spin it yourself
  (it also rotates slowly by itself), and move the mouse for
  a gentle **parallax** lean
- **Click / tap the sky** for an ASCII **firework** burst
- **Replay** grows a brand-new tree (new random decorations)
- **Snow: On/Off** toggles the falling snow
- **Pause / Play** freezes the animation
- **✨ Lights** cycles the light pattern: twinkle → steady → chase
  (a bright wave running up the tree)
- **🔔 Sound** plays a soft chime melody generated with WebAudio
  (off by default, no audio files)
- **🔗 Share** shares or copies the link, **⛶ Fullscreen** fills
  the screen
- A typing **greeting** and a live **Christmas countdown** sit
  above the tree
- **Keyboard:** ← → ↑ ↓ spin, R replay, S snow, L lights,
  F fullscreen, Space pause
- On slow devices a small performance guard automatically draws
  fewer points, snowflakes and stars, then recovers when it can

Pure HTML, CSS and JavaScript on a `<canvas>`. No libraries,
no tracking, works offline after loading. People who prefer
reduced motion get a still, finished tree.

## 🐍 Terminal version (Python)

The classic flat tree in your terminal, with ANSI colours
(the 3D rotating version is the web one above):

```bash
python3 christmas_tree.py              # animated, Ctrl+C to stop
python3 christmas_tree.py --seed 7     # a different tree
python3 christmas_tree.py --no-animate # print the finished tree once
python3 christmas_tree.py --no-colour  # plain text, no colour codes
```

Only the Python standard library is needed (Python 3.8+).

## 🌐 Run the web version locally

```bash
# any static server works, for example:
python3 -m http.server 8000
# then open http://localhost:8000
```

Or just open `index.html` in a browser.

## 🧪 Tests

```bash
python3 -m unittest discover tests   # Python logic tests
node tests/tree.test.js              # JavaScript logic tests
```

The tests check the 3D cone shape, the star position, seeded
randomness (same seed = same tree), the growth-stage order,
perspective projection, rotation, depth shading, snow movement,
gift boxes, light patterns, shooting stars, fireworks, the
Christmas countdown and the performance guard.

## How it works

- The tree is about 1,400 points in 3D. Each point sits on a
  three-tier cone surface and has a character and a "kind"
  (leaf, snow, light, ornament, trunk, star).
- Each frame every point is rotated around the Y axis (spin),
  tilted around X, then projected with a simple perspective
  formula: `scale = focal / (focal - z)`.
- Points are drawn far-to-near (painter's algorithm), and depth
  controls size, brightness and transparency — that is what
  makes it look 3D.
- A small seeded random generator places the decorations, so
  every seed grows a slightly different tree.
- Growth is one `progress` value from 0 to 1; each kind of point
  appears at its own stage, and the branches grow bottom-up.
- Lights cycle through red, gold and white, so the string twinkles.
- Gift boxes are small 3D cubes of characters on the snow, so they
  rotate together with the tree. Aurora ribbons, shooting stars
  and click fireworks are drawn on the same canvas.
- The chime melody is my own little pentatonic tune, generated
  note by note with WebAudio — nothing is downloaded.

## Project structure

```
index.html          web page
style.css           page style (red / white / black theme)
app.js              web animation (3D canvas)
christmas_tree.py   terminal animation (ANSI colours)
tests/              Python + JavaScript tests
assets/             preview image and GIF
```

## Author

Made by [Abu Sufian](https://github.com/AbuSufian777) —
CSE Student | Open Learner, Dhaka, Bangladesh.
Inspired by creative-coding ASCII art; all code here is original.

## License

MIT — see [LICENSE](LICENSE).

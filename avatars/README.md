# Avatars

The code that draws the characters and shirts. LifeXP doesn't need it to run,
because the finished pictures are already in `web/src/avatars`. Use it to change a
character or add a shirt or an animal.

| File | What it does |
|---|---|
| `shapes.py` | Builds smooth solid shapes out of simple ones |
| `anime.py`, `animals.py` | The people and their clothes, and the wolf |
| `face.js` | Draws the two flat faces, `face-man.png` and `face-woman.png` |
| `cel.py` | Lights a figure and turns it into flat anime tones with outlines |
| `draw_all.py` | Draws every figure and saves the pictures for the app |

It needs its own packages, which are large:

```
pip install bpy numpy pillow scipy scikit-image OpenImageIO
python avatars/draw_all.py
```

A new item also needs a name and price in `rules/src/rules/shop.py`.

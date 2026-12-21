# Snowman Coffee

![make.fun bounty](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588.svg)
![rank](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588/inikangai14-sys/snowman-coffee-makefun/rank.svg)
![reward](https://make.fun/badge/u-gemsen-one-image-a-snowman-waiting-in-line-for-hot-f65a6588/inikangai14-sys/snowman-coffee-makefun/reward.svg)

One wordless frame: a giant snowman patiently queuing in a warm cafe
for an oversized steaming cup of hot coffee — the very thing that
could melt him. Tiny queue-mates ahead and behind, a barista offering
the cup, heart-shaped steam, and one brave melt drip over a small
puddle at his feet.

## Run

```sh
python3 main.py            # copies artwork.png to $MAKEFUN_OUTPUT_DIR or /output/entry.png
python3 render.py          # optional: re-render artwork.png (needs Pillow)
```

`main.py` is stdlib-only; the finished 1024x1024 `artwork.png` is
bundled in the repo. `render.py` draws it fresh at 3x supersampling
with pale-blue crescent shading on the snow.

MIT licensed.

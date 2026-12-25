# Card pictures

Every public card has its own picture, called a cover. It illustrates the subject of the source. It is not a figure from the source, and positions, counts and heights in it mean nothing.

## What a cover is

One row in [artwork.json](artwork.json) and one file in `media/cards/`.

| Field | Meaning |
|---|---|
| `number` | the cover's own number, never used again for something else |
| `source` | the id of a record in `data/registry.source.json` |
| `caption` | the short name on the card |
| `file`, `sha256` | the picture, a lossy WebP of 960 x 640, and its hash |
| `made` | `procedural`: drawn by code in this repository. `image-model`: made once by an image generator, only the file exists |
| `idea` | one sentence about what the picture shows |
| `prompt` | what the image generator was asked, only for `image-model` |

`src/screens/artwork-index.mjs` tells the app which picture belongs to which public card. It is written from `artwork.json`, never by hand. A record without a public card (only a name is known, or its address is gone) keeps its row and file, but the picture is not published.

## Add or redraw a cover

Drawing needs Pillow, NumPy, SciPy and Numba. Nothing is downloaded: [art_studio.py](../scripts/art_studio.py) builds the shapes and the light, and each scene is a small function.

1. Write a scene in `scripts/covers/cards_<first>_<last>.py`. `@edition` takes the number, the source id, the caption, the idea, the camera and the light. To redraw a cover, change its scene. A scene here also wins over an older one with the same number in `cover_scenes.py` and over an `image-model` picture.
2. Draw it into the ignored folder `.private-artwork/` and look at it, at full size and as small as on a card.

   ```sh
   python scripts/render_cards.py preview 821 822
   ```

3. Put it into the app. This writes the file, the row and the index. If the caption changed, the old file goes. If a rule below would break, nothing is written and the reason is printed.

   ```sh
   python scripts/render_cards.py add 821 822
   ```

`add` uses an existing preview only while its scene is unchanged, so it is safe, and quick, to name covers that need no change. On another machine the same scene can give slightly different bytes. That is fine: the row records the file that was made.

## Without drawing

These two need only Python:

```sh
python scripts/render_cards.py index
python scripts/render_cards.py check
```

Run `index` after the set of public cards changed. If a record got another id, change it in the scene and run `add`; for an `image-model` cover change `source` in `artwork.json` and run `index`. To drop a cover, delete its row and its file and run `index`.

`check` prints one line per problem and exits with 1 when there is any:

- a public card without a cover, or a cover for a record that does not exist
- two covers with the same source, file, picture, caption or idea
- a file in `media/cards/` that no row names, or a row whose file is missing or was changed
- a picture that is not a whole 960 x 640 lossy WebP, or is 2 MiB or larger
- an index that differs from what `index` would write

The tests in `tests/test_artwork.py` run the same check. It cannot see that two pictures merely look alike, so compare a new cover with its neighbours yourself.

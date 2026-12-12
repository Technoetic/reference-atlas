# Reference Atlas card artwork

Each public source has one full-size WebP assigned to its canonical ID. The catalog, image manifest and JavaScript index share that ID. An alias link resolves to the canonical record. Entries with `archivedAliasOf` retain their historical artwork for audit. Only the canonical record appears in the catalog. A new, unassigned ID gets a text cover until it has its own illustration.

## Studio editions

The [artwork manifest](card-artwork-unique-prompts.json) identifies the studio editions with `generationMode` set to `procedural 3D`. Each has its own geometry in [cover_scenes.py](../scripts/cover_scenes.py). Its `EDITIONS` entry gives the source ID, short caption, visual concept, camera orientation and background pigment. The scenes illustrate the cited subjects. Positions, sample counts and heights are illustrative and have no quantitative interpretation.

[art_studio.py](../scripts/art_studio.py) builds the surfaces, renders depth and normals, shades the materials and applies bloom and fine grain. The renderer uses no external textures, meshes or web services. Each master is 1440 × 960 pixels. The manifest records the SHA-256 of the RGB bytes in row-major order and a separate SHA-256 of the delivered 960 × 640 WebP. The `prompt` field for a studio edition is its art direction. Historical image commissions retain their own prompts and provenance.

## Rebuild or extend

The site build and tests use the checked-in files. For optional rendering, the environment used here was Python 3.12.10, NumPy 2.5.2, SciPy 1.18.1, Numba 0.68.1 and Pillow 12.3.0. Numeric libraries and WebP encoders can affect byte-level reproducibility on other machines.

1. For a new edition, choose an unused index and add the source ID, caption and concept in `EDITIONS`. Create an independent composition for the subject in `sculpture()`. Keep previous indices stable.
2. Render one or more previews in the ignored `.private-artwork/` folder. Omit the indices to render the complete studio series.

   ```sh
   python scripts/render_cards.py 414 441
   ```

3. Review the WebPs at full size and at card size. Check the subject against its public evidence and compare nearby cards for accidental visual repetition.
4. Apply only the reviewed editions and verify the assignments.

   ```sh
   python scripts/render_cards.py --apply 414 441
   node --test tests/artwork-uniqueness.test.mjs
   ```

The apply step checks preview identity, concept and file hash before writing the assigned WebPs and updating the manifest and JavaScript index. A citation-only refresh keeps the original `generationEvidenceUrls` and follows the new snapshot in `currentEvidenceUrls` and `evidenceUrls`. No rerender is needed for an evidence refresh.

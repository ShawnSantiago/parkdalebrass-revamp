# More views of the four concept pieces (2026-12-09)

Scene scripts for the side and detail views of The Junction, The Bellwoods, The Brockton and The Lansdowne. The owner asked for them on 2026-12-09 ("make more views for each product"). The change record is [`E-22.md`](../../../changes/E-22.md): **the eight images are reviewed but not yet attached to the products.**

Each script imports the model, material, ground, lights and grade from `../concepts/` (`cmodels.py`, `concepts.py`) and `../../pblib.py`. Only the pose, camera and framing change, so the piece is the same object as in the first view.

## Run

The scripts hold an absolute path `R` from the scratch folder they were written in. Set `R` to a folder that holds `pblib.py` and `scenes/concepts/`, with the paths inside those fixed the same way.

```bash
python <piece>_views.py side|detail --draft    # 600x750 proof
python <piece>_views.py side|detail --final    # 1800x2250, Cycles CPU, OIDN, JPEG quality 88 with sRGB ICC
```

Three detail views need further steps after `--final`. None of them re-renders.

| Output | Steps after `--final` | Why |
| --- | --- | --- |
| `pb-concept-junction-detail.jpg` | `junction_detail_shoulder.py <output.jpg>` | The grade clipped the bottom-edge highlight to white. The script regrades the display PNG with a highlight shoulder above 0.90. |
| `pb-concept-lansdowne-detail.jpg` | `SHOULDER=1 lansdowne_regrade_detail.py`, then `lansdowne_crop_detail.py` | The edge levelling brightened brass that crosses the frame edge, and a sliver of the band's far side cut into the bottom-right corner. The crop keeps the top-left 94% and resamples to 1800x2250. |

In the scratch folder the two Lansdowne scripts were named `regrade_detail.py` and `crop_detail.py`.

## Render times (2 threads, shared CPU)

| View | Time |
| --- | --- |
| Junction side / detail | 11 min / 15 min 39 s |
| Bellwoods side / detail | 10 min / 12 min 24 s |
| Brockton side / detail | 13 min 50 s / 5 min 26 s |
| Lansdowne side / detail | 15 min 54 s / 17 min 15 s |

## Images

No image is kept in this folder. The eight reviewed JPEGs are in [`../../views-2026-12-09-drafts/`](../../views-2026-12-09-drafts/) until they are in Shopify Files.

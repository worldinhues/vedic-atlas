# Vedic place-name atlas

**Where do the Vedic texts say they are?** This project finds every place name in 25 Vedic texts, from the oldest Rigveda hymns to the Dharmasūtras, and maps them across 12 layers of composition.

**[Open the interactive map →](https://worldinhues.github.io/vedic-atlas/)** · [Download it as one file](https://worldinhues.github.io/vedic-atlas/vedic-atlas.html) (works offline: just double-click)

![The map moving through the 12 layers, from the early Rigveda to the Dharmasūtras](docs/atlas.gif)

## What it shows

The horizon starts in the north-west (Afghanistan, Punjab, the Sarasvatī–Kurukṣetra country). It then moves **east along the Gaṅgā plain** (Kuru-Pañcāla, then Kosala, Videha and Magadha in the Brāhmaṇas and Upaniṣads). **Central India and the Deccan appear only at the end**, in the Sūtras and Dharmasūtras, and then as a foreign or impure frontier. The four Saṃhitās name no southern place at all, and the Gaṅgā's own name appears only once in the Rigveda, in the late Book 10.

The full write-up, with the chronology, the counts per layer and the caveats, is in [REPORT.md](REPORT.md).

On the map:
- **Slider / Play:** move through the 12 layers. "Everything up to this layer" accumulates; "This layer only" shows one layer.
- **Ringed dots** are places named for the first time in that layer.
- **Click a place** to read every passage that names it, in Sanskrit.
- **"Include uncertain and indirect names"** adds ambiguous words (*sindhu* "river", *sarasvatī* the goddess, *samudra* "ocean") and indirect references.
- **Share a view:** the address updates as you move, for example `…/#layer=9&place=videha`.

## How it works

No machine learning: Vedic Sanskrit has no capital letters and no reliable name tagger. Instead:

1. **Texts** (Sanskrit, romanised) come from [GRETIL](https://gretil.sub.uni-goettingen.de/). `scripts/download_sources.py` fetches them; they are not stored here.
2. **Gazetteer:** [`data/gazetteer.csv`](data/gazetteer.csv) lists 90 Vedic places with their modern identification, region, coordinates, confidence, and a pattern that matches the Sanskrit forms.
3. **Review:** every match was read in context. False hits and indirect references are recorded, with reasons, in [`data/exclusions.csv`](data/exclusions.csv).
4. **Chronology:** [`data/chronology.csv`](data/chronology.csv) assigns every book of every text to one of 12 layers, with the scholarly basis for each.

The results are in [`outputs/`](outputs/): every mention with its context (`location_mentions.csv`) and counts by text, book and region.

## Improving it

Most improvements are edits to the three CSV files in `data/`, then one rebuild:

| To… | Edit |
|---|---|
| Add a place, or fix its location or identification | `data/gazetteer.csv` (the `pattern` column is a regular expression over the romanised Sanskrit) |
| Remove a false match, or mark a reference as indirect | `data/exclusions.csv` (`exclude` or `indirect`, with a reason) |
| Move a book to a different layer, or try another chronology | `data/chronology.csv` |

Then rebuild (needs Python 3.10+; the first run downloads about 22 MB of texts):

```
py -I -X utf8 build.py
```

On macOS or Linux use `python3` instead of `py`. Check the result locally with `py -I -m http.server 8765 --directory docs` and open http://localhost:8765. Re-record the GIF with `build.py --gif` (needs Microsoft Edge or Chrome, and `pip install pillow`).

Known gaps worth working on:
- Peoples and tribes (Turvaśa, Yadu, Pūru, Bharata…) are not yet included.
- Missing texts: the White Yajurveda Saṃhitā, the Aitareya and Jaiminīya Brāhmaṇas, the Taittirīya texts, and Śatapatha book 12.
- A systematic list of proper names could come from [VedaWeb](https://vedaweb.uni-koeln.de/) and the [Digital Corpus of Sanskrit](http://www.sanskrit-linguistics.org/dcs/).

## Layout

| Path | What |
|---|---|
| `data/` | Gazetteer, exclusions, chronology, and the list of sources |
| `scripts/` | Download, parsing, extraction, map geometry, single-file build, GIF |
| `outputs/` | Extracted mentions and counts (CSV) |
| `docs/` | The website served by GitHub Pages |
| `build.py` | Runs the whole pipeline |

## Sources and credits

- Sanskrit texts: [GRETIL](https://gretil.sub.uni-goettingen.de/), Göttingen Register of Electronic Texts in Indian Languages, and the original digitisers named in each file's header. Each file has its own terms of use, so the texts are downloaded, not redistributed.
- Map: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- Identifications follow Macdonell & Keith's *Vedic Index* and Michael Witzel's work on Vedic geography; the chronology follows Oldenberg, Witzel, Jamison & Brereton, and Olivelle. See [REPORT.md](REPORT.md).

# Vedic geography: place names from the Rigveda to the Dharmasūtras

**Finding:** the place names in the texts move north-west → Kurukṣetra → Gaṅgā plain → east (Videha, Magadha). Central India and the Deccan appear only in the Sūtras and Dharmasūtras, and then as a foreign or impure frontier. The early Rigveda names no place south of the Yamunā–Gaṅgā plain.

Interactive map: `docs/index.html` (served by GitHub Pages); a single-file copy is `docs/vedic-atlas.html`.

## 1. Texts (`data/raw/`, `data/raw/later/`)

All are Sanskrit in IAST transliteration, from GRETIL (Göttingen).

**Saṃhitās** (`data/processed/verses.csv`)

| Veda | Text used | Units |
|---|---|---|
| Rigveda | Śākala Saṃhitā, ed. Aufrecht | 10,552 verses (complete) |
| Samaveda | Kauthuma Saṃhitā | 1,873 of 1,875 verses |
| Yajurveda | Maitrāyaṇī Saṃhitā (Black YV) | 654 sections |
| Atharvaveda | Śaunaka Saṃhitā | 5,577 verses or prose paragraphs |

**Later texts** (`data/processed/verses_later.csv`, about 41,000 units): 21 texts.
- **Brāhmaṇas:** Pañcaviṃśa, Kauṣītaki, Śatapatha (Mādhyandina, books 1–11, 13, 14), Gopatha.
- **Āraṇyaka:** Śāṅkhāyana.
- **Upaniṣads:** Chāndogya (root text only; Śaṅkara's commentary removed), Kaṭha, Śvetāśvatara.
- **Śrautasūtras:** Āśvalāyana, Śāṅkhāyana, Vaitāna.
- **Gṛhyasūtras:** Āśvalāyana, Śāṅkhāyana, Jaiminīya, Kauśika, Mānava, Vārāha.
- **Dharmasūtras:** Āpastamba, Gautama, Baudhāyana, Vasiṣṭha.

**Not freely available as clean text:**
- The White Yajurveda Saṃhitā (Vājasaneyi).
- The Aitareya Brāhmaṇa and Aitareya Āraṇyaka, and the Jaiminīya Brāhmaṇa.
- The Taittirīya texts, and Śatapatha book 12.

The Aitareya 7.18 list of southern peoples is still covered, because the same Śunaḥśepa story is in the Śāṅkhāyana Śrautasūtra (15.26).

sacred-texts.com (Griffith's English translations) blocks automated downloads, so there is no English text.

## 2. How place names are found

No POS tagger or machine learning is used. A POS tagger would not help much here:
- Romanised Sanskrit has no capital letters to mark names.
- Sandhi fuses words together.
- No reliable named-entity tool exists for Vedic Sanskrit.
- A proper-noun tagger would mostly return gods and persons, which would still need sorting by hand.

The method instead:

1. **Gazetteer** (`data/gazetteer.csv`): 90 Vedic place names (rivers, mountains, regions, peoples). Each has its modern identification, region, approximate coordinates and confidence. It was compiled by hand from standard scholarship (Macdonell & Keith's *Vedic Index*, Witzel's work on Vedic geography).
2. **Sanskrit patterns:** one regular expression per name, covering the stem, case endings and sandhi spellings, matched only at the start of a word.
3. **Homonyms:** words that are also ordinary vocabulary get restricted patterns. For example, *gomatī* ("rich in cows") counts only next to Krumu, and plural *sindhavaḥ* ("rivers") is skipped.
4. **Manual review:** every match comes with its context. False hits are removed in `data/exclusions.csv`, and indirect references are flagged there.

**Limit:** only names in the gazetteer are found. Recall is bounded by the list, not by the texts.

## 3. Why the number of places is small

- **The texts genuinely name few places.** They are liturgy and ritual, not geography. The richest Rigveda passage, the Nadīstuti (RV 10.75), names about 19 rivers. 40 Rigveda places is roughly the known inventory.
- **Tribes are left out.** Most Rigvedic "geography" is about peoples, not places. A rough test found about 80 Rigveda passages naming the Turvaśa (22), Yadu (15), Pūru (13), Kṛvi (10), Tṛtsu (9) and others, but most of these groups had no fixed homeland.
- **The gazetteer has gaps**, mostly minor rivers, forests, towns and pilgrimage sites in the prose texts.
- **More complete option:** take every proper name from VedaWeb (a fully annotated Rigveda, linked to Grassmann's dictionary, which marks names) and from the Digital Corpus of Sanskrit, then sort them into places, peoples, gods and persons.

## 4. Chronology (`data/chronology.csv`)

| # | Layer | Texts | Approx. BCE |
|---|---|---|---|
| 1 | Early Ṛgveda | RV family books 2–7 | 1500–1300 |
| 2 | Middle Ṛgveda | RV 8, 9, 1.1–50 | 1300–1200 |
| 3 | Late Ṛgveda | RV 1.51–191 | 1200–1100 |
| 4 | Latest Ṛgveda | RV 10 | 1100–1000 |
| 5 | Atharva & Sāma Saṃhitās | AV Śaunaka 1–18; Sāmaveda | 1200–1000 |
| 6 | Yajus Saṃhitā & AV additions | Maitrāyaṇī Saṃhitā 1–3; AV 19–20 | 1100–900 |
| 7 | Yajus supplement | Maitrāyaṇī Saṃhitā 4 | 1000–900 |
| 8 | Older Brāhmaṇas | Pañcaviṃśa; Śatapatha 6–10 (Śāṇḍilya books) | 900–750 |
| 9 | Younger Brāhmaṇas | Śatapatha 1–5, 11, 13 (Yājñavalkya books); Kauṣītaki | 800–600 |
| 10 | Āraṇyakas & early Upaniṣads | Śatapatha 14 (incl. Bṛhadāraṇyaka); Śāṅkhāyana Āraṇyaka; Chāndogya | 700–500 |
| 11 | Sūtras | Śrauta- and Gṛhyasūtras; Gopatha Br.; Kaṭha, Śvetāśvatara | 600–300 |
| 12 | Dharmasūtras | Āpastamba, Gautama, Baudhāyana, Vasiṣṭha | 300–100 |

How firm each part is:
- **Firm:**
  - Within the Rigveda: family books oldest, then 8–9, with 1 and 10 last. Caveats: Book 9 collects Soma hymns of all ages, and Book 10 contains a few old hymns.
  - The overall sequence: Rigveda → mantra Saṃhitās → Yajus prose → Brāhmaṇas → Upaniṣads → Sūtras → Dharmasūtras. This rests on language change (Oldenberg, Witzel, Jamison & Brereton).
- **Fairly firm:**
  - Śatapatha 6–10 before the Yājñavalkya books.
  - Bṛhadāraṇyaka and Chāndogya before the Buddha; Kaṭha and Śvetāśvatara later (Olivelle).
- **Moderate:** the Dharmasūtra dates (Olivelle 2000).
- **Not settled:** all absolute dates. Indigenous-origin chronologies (Talageri, Kazanas) date the Rigveda much earlier and order its books differently. Swap ranks in `chronology.csv` and rerun to test them.

**Corrected after review:**
- The Atharvaveda is now one layer (books 1–18), plus 19–20 as later additions. Whitney's 1–7 / 8–12 / 13–18 grouping is by hymn length, not age.
- Jaiminīya Gṛhyasūtra 2.9 is excluded. It is a late astrological insertion (planets including Rāhu and Ketu, each assigned a region), and it was the only Sūtra-layer source for Kaliṅga, Vindhya and Saurāṣṭra.
- The early Gaṅgā is flagged as indirect (see section 5).

## 5. Gaṅgā and Yamunā in the Rigveda

| Verse | Layer | Form | Status |
|---|---|---|---|
| RV 10.75.5 | Latest Ṛgveda | *gaṅge* | **The only occurrence of the name** |
| RV 6.45.31 | Early Ṛgveda | *gāṅgyaḥ* | Adjective "of the Gaṅgā" ("like a broad thicket on the Gaṅgā"). Flagged **indirect**; hidden from counts and the map unless "uncertain and indirect names" is switched on. |
| RV 1.116.19, 3.58.6 | Middle/early | *jahnāvī* | The Jahnu clan. Only later legend links Jahnu with the Gaṅgā. Not counted. |

The Yamunā, by contrast, is named in early books (RV 5.52.17, 7.18.19). So the Rigvedic horizon reaches the Yamunā early and the Gaṅgā only at the end.

## 6. Results

Mentions per layer and region. Low-confidence names (Sindhu, Sarasvatī, Samudra, Niṣāda …) and indirect references are excluded.

| Layer | Afghan/NW | Punjab | Haryana | Doab | East | Central & West | South | Himalaya |
|---|---|---|---|---|---|---|---|---|
| 1 Early Ṛgveda | **10** | **9** | 5 | 2 | 1 | 0 | 0 | 0 |
| 2 Middle Ṛgveda | 3 | 5 | 5 | 0 | 0 | 2 | 0 | 0 |
| 3 Late Ṛgveda | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 Latest Ṛgveda | **13** | 7 | 2 | 2 | 0 | 0 | 0 | 1 |
| 5 Atharva & Sāma | 8 | 3 | 2 | 1 | 3 | 0 | 0 | 9 |
| 6 Yajus & AV additions | 3 | 0 | 4 | 1 | 1 | 0 | 0 | 7 |
| 7 Yajus supplement | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| 8 Older Brāhmaṇas | 2 | 1 | **11** | 3 | 1 | 0 | 0 | 0 |
| 9 Younger Brāhmaṇas | 1 | 0 | 7 | 8 | **13** | 0 | 0 | 1 |
| 10 Āraṇyakas & Upaniṣads | 1 | 4 | 6 | 7 | **16** | 0 | 2 | 0 |
| 11 Sūtras | 0 | 1 | **11** | 8 | 10 | 0 | 3 | 6 |
| 12 Dharmasūtras | 0 | 3 | 0 | 5 | 4 | **7** | 1 | 1 |

What the data show:

1. **The early Rigveda is north-western.** It names Afghan and Punjab rivers (Kubhā = Kabul, Paruṣṇī = Ravi, Vipāś and Śutudrī = Beas and Sutlej) and the Sarasvatī–Dṛṣadvatī country. The Yamunā is on the edge; the Gaṅgā is named only in Book 10.
2. **The Saṃhitās barely leave the north.** East appears only as distant names: Kīkaṭa (RV 3.53), Aṅga and Magadha (AV 5.22.14, a far land to banish fever to), and the cows of Videha (MS 2.5.3). Central India is just the Cedis (RV 8.5). The four Saṃhitās contain no Deccan or southern name at all.
3. **The Brāhmaṇas move east.** The Pañcaviṃśa is still a Sarasvatī–Kurukṣetra text. The Śatapatha's Yājñavalkya books centre on Videha, and tell the migration story itself (ŚB 1.4.1: Videgha Māthava carries the fire from the Sarasvatī east to the Sadānīrā/Gandak). The Upaniṣads are set in Kosala, Videha and Kāśi.
4. **The south arrives last, as a frontier.**
   - Śāṅkhāyana Śrautasūtra 15.26 names the Andhras, Puṇḍras, Śabaras and Mūcīpas as outcast "dasyus".
   - Baudhāyana Dharmasūtra 1.1.2.13–15 lists Avanti, Aṅga-Magadha, Surāṣṭra and Dakṣiṇāpatha as lands of mixed people, and requires purification after visiting Kaliṅga.
   - Vasiṣṭha bounds Āryāvarta by the Pāriyātra and Vindhya.
   - The two "south" hits in layer 10 are only a teacher's name (Vidarbhī-Kauṇḍinya) in the Bṛhadāraṇyaka lineage.
5. **The horizon grows rather than moves.** Book 10 (RV 10.75) and AV 5.22 still list north-western rivers and peoples long after the east appears.

Your hypothesis holds in direction and timing: north-west first, the south latest. But the expansion runs east along the Gaṅgā plain well before it turns south, and the Saṃhitās themselves never reach the south.

## 7. Caveats

- **Counts are small.** Many cells are under 10. Read the table as qualitative evidence, not statistics.
- **Dependent texts.** The Sāmaveda and AV book 20 mostly reuse Rigveda verses, so their geography is not independent evidence.
- **Ambiguous words.** *sindhu* (Indus or "river"), *sarasvatī* (river or goddess; in the YV and AV mostly the goddess) and *samudra* (sea or cosmic ocean) are flagged `low`.
- **Disputed identifications.** Sarayu (Harirud or Ghaghara?), Rasā, Kīkaṭa = Magadha, Cedi and Mūtiba are flagged in the gazetteer notes.
- **Possible late insertion.** MS 2.9.1 (a Rudra-gāyatrī list with *gāṅgaucya*) may be late, but it is still counted.

## 8. Files and rebuilding

| File | What it is |
|---|---|
| `data/gazetteer.csv` | The 90 places, patterns and coordinates. Edit to add places. |
| `data/exclusions.csv` | False hits (`exclude`) and indirect references (`indirect`), with reasons. `*` as place = all places in that passage; `TEXT *` as ref = the whole text. |
| `data/chronology.csv` | Layer for every book of every text, with its basis |
| `outputs/location_mentions.csv` | Every mention: text, ref, layer, place, region, indirect flag, Sanskrit context |
| `outputs/locations_by_veda.csv`, `locations_by_text.csv`, `locations_by_book.csv` | Counts |
| `outputs/region_by_layer.csv` | The table in section 6, with and without uncertain names |
| `docs/` | The map (`index.html`, `map_data.json`, `geo.json`), the single-file copy and the GIF |
| `data/sources.csv` | Download address of every text and map layer |

Rebuild everything (downloads missing texts, re-extracts, rebuilds the site):

```
py -I -X utf8 build.py
```

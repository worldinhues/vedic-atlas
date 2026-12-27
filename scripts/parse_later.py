"""Parse later Vedic prose texts (Brahmanas, Aranyakas, Upanisads, Sutras) from GRETIL.

Usage: py -I -X utf8 scripts/parse_later.py <raw_later_dir> <out_csv>

Each text is split at its own reference markers. 'after' means the marker follows the
passage it numbers, 'before' means it precedes it. Output has the same columns as
verses.csv plus text_id and genre; 'book' is the first number of the reference.
"""
import csv
import html
import re
import sys
from pathlib import Path

# text_id, display name, Veda affiliation, genre, file(s), marker regex, position
TEXTS = [
    ("PB", "Pañcaviṃśa Brāhmaṇa", "Samaveda", "Brāhmaṇa", ["sa_paJcaviMzabrAhmaNa.txt"],
     r"\(pb (\d+)\.(\d+)\.(\d+)\)", "after"),
    ("KB", "Kauṣītaki Brāhmaṇa", "Rigveda", "Brāhmaṇa", ["sa_kauSItakibrAhmaNa.txt"],
     r"\(KB_(\d+),(\d+)\.(\d+)\)", "after"),
    ("SB", "Śatapatha Brāhmaṇa (Mādhyandina)", "Yajurveda", "Brāhmaṇa",
     [f"sb_{n}_u.htm" for n in ("01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "13", "14")],
     r"(?<![\d.])(\d+)\.(\d+)\.(\d+)\.\[(\d+)\]", "before"),
    ("GB", "Gopatha Brāhmaṇa", "Atharvaveda", "Brāhmaṇa", ["sa_gopathabrAhmaNa.txt"],
     r"\(gbr_(\d+),(\d+)\.(\d+)[a-z]*\)", "after"),
    ("SA", "Śāṅkhāyana Āraṇyaka", "Rigveda", "Āraṇyaka", ["sa_zaGkhAyana-AraNyaka.txt"],
     r"śā (\d+),(\d+)", "before"),
    ("ChU", "Chāndogya Upaniṣad", "Samaveda", "Upaniṣad", ["sa_chAndogyopaniSad-comm.txt"],
     r"chup(bh)?_(\d+),(\d+)\.(\d+)", "after"),
    ("KaU", "Kaṭha Upaniṣad", "Yajurveda", "Upaniṣad", ["sa_kathopaniSad.txt"],
     r"kau_(\d+)\.(\d+)", "after"),
    ("SvU", "Śvetāśvatara Upaniṣad", "Yajurveda", "Upaniṣad", ["sa_zvetAzvataropaniSad.txt"],
     r"SvetUp_(\d+)\.(\d+)", "after"),
    ("AsvSS", "Āśvalāyana Śrautasūtra", "Rigveda", "Śrautasūtra", ["sa_AzvalAyanazrautasUtra.txt"],
     r"\(AsvSS_(\d+)\.(\d+)(?:-(\d+))?\)", "after"),
    ("SSS", "Śāṅkhāyana Śrautasūtra", "Rigveda", "Śrautasūtra", ["sa_zAGkhAyanazrautasUtra.txt"],
     r"śśs_(\d+)\.(\d+)\.(\d+)[a-z]?:?", "before"),
    ("VaitS", "Vaitāna Sūtra", "Atharvaveda", "Śrautasūtra", ["sa_vaitAnazrautasUtra-vaitAnasUtra.txt"],
     r"<(\d+)\.(\d+)\.(\d+)>", "before"),
    ("AsvGS", "Āśvalāyana Gṛhyasūtra", "Rigveda", "Gṛhyasūtra", ["sa_AzvalAyanagRhyasUtra.txt"],
     r"AsvGS_(\d+)\.(\d+)(?:\.(\d+))?", "after"),
    ("SGS", "Śāṅkhāyana Gṛhyasūtra", "Rigveda", "Gṛhyasūtra", ["sa_zAGkhAyanagRhyasUtra.txt"],
     r"śgs_(\d+)\.(\d+)\.(\d+)[a-z]?", "after"),
    ("JGS", "Jaiminīya Gṛhyasūtra", "Samaveda", "Gṛhyasūtra", ["sa_jaiminIyagRhyasUtra.txt"],
     r"jaimgs_(\d+)\.(\d+)", "after"),
    ("KausS", "Kauśika Sūtra", "Atharvaveda", "Gṛhyasūtra", ["sa_kauzikasUtra.txt"],
     r"\(kauśs_(\d+),(\d+)(?:\[\d+\])?(?:\.(\d+))?\)", "before"),
    ("MGS", "Mānava Gṛhyasūtra", "Yajurveda", "Gṛhyasūtra", ["sa_mAnavagRhyasUtra.txt"],
     r"mangs_(\d+),(\d+)(?:\.(\d+))?", "after"),
    ("VGS", "Vārāha Gṛhyasūtra", "Yajurveda", "Gṛhyasūtra", ["sa_vArAhagRhyasUtra.txt"],
     r"vgrs_(\d+)\.(\d+)[a-z]?", "before"),
    ("ApDS", "Āpastamba Dharmasūtra", "Yajurveda", "Dharmasūtra", ["sa_ApastambadharmasUtra.txt"],
     r"ap(\d)\.(\d+)\.(\d+)\.(\d+)/", "before"),
    ("BDS", "Baudhāyana Dharmasūtra", "Yajurveda", "Dharmasūtra", ["sa_baudhAyanadharmasUtra.txt"],
     r"baudh(\d)\.(\d+)\.(\d+)(?:\.(\d+))?[-\da-z]*/", "before"),
    ("GDS", "Gautama Dharmasūtra", "Samaveda", "Dharmasūtra", ["sa_gautama-dharmasUtra.txt"],
     r"\(GautSt_(\d+)\.(\d+)[^)]*\)", "after"),
    ("VDS", "Vasiṣṭha Dharmasūtra", "Rigveda", "Dharmasūtra", ["sa_vAsiSThadharmasUtra.txt"],
     r"va\.(\d+)\.(\d+)", "before"),
]


def load(path: Path) -> str:
    t = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".htm":
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(t).replace("\xa0", " ")
    return t


def body_start(t: str) -> int:
    """Skip the GRETIL header (it ends with '# Text' in corpustei files)."""
    i = t.find("# Text")
    return i if i >= 0 else 0


def norm(s: str) -> str:
    s = s.replace("ṁ", "ṃ")
    s = re.sub(r"start chup[^\n]*", " ", s)
    s = re.sub(r"\[k:[^\]]*\]", " ", s)                       # BDS variant readings
    s = re.sub(r"\((?:[a-zāīūṛ]+-)+\)", " ", s)                # VDS root glosses '(yāc-)'
    s = re.sub(r"[._^()\[\]{}<>#|/\\=*+]", " ", s)              # word separators / punctuation
    s = re.sub(r"\b\d+\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for tid, name, veda, genre, files, rx, pos in TEXTS:
        pat = re.compile(rx)
        n_before = len(rows)
        for fn in files:
            t = load(raw / fn)
            t = t[body_start(t):]
            hits = list(pat.finditer(t))
            for i, m in enumerate(hits):
                if pos == "after":
                    a = hits[i - 1].end() if i else 0
                    seg = t[a:m.start()]
                    if tid == "ChU":
                        # a root-text block starts with 'start chup x,y'; anything before it
                        # is Śaṅkara's commentary whose end marker is missing
                        k = seg.rfind("start chup")
                        if k >= 0:
                            seg = seg[k:]
                else:
                    b = hits[i + 1].start() if i + 1 < len(hits) else len(t)
                    seg = t[m.end():b]
                if tid == "ChU":
                    if m.group(1):            # 'chupbh' = Śaṅkara's commentary: skip
                        continue
                    g = list(m.groups()[1:])
                else:
                    g = [x for x in m.groups() if x is not None]
                ref_num = ".".join(g)
                txt = norm(seg)
                if not txt:
                    continue
                rows.append(dict(veda=veda, text=name, text_id=tid, genre=genre, book=int(g[0]),
                                 hymn=g[1] if len(g) > 1 else "", verse=".".join(g[2:]),
                                 ref=f"{tid} {ref_num}", sanskrit=txt))
        books = sorted({r["book"] for r in rows[n_before:]})
        print(f"{tid:6s} {name:34s} units={len(rows) - n_before:6d} books={books[:3]}…{books[-3:]}")
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["veda", "text", "text_id", "genre", "book", "hymn", "verse", "ref", "sanskrit"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()

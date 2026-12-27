"""Parse the four GRETIL Samhita files into one verse-level CSV.

Usage: py -I scripts/parse_texts.py <raw_dir> <out_csv>

Output columns: veda, text, book, hymn, verse, ref, sanskrit
  - Rigveda   : book = mandala,  hymn = sukta,    verse = rc
  - Samaveda  : book = arcika (P=Purvarcika incl. Aranyaka/Mahanamni, U=Uttararcika),
                hymn = '', verse = running verse number 1..1875
  - Atharvaveda (Saunaka): book = kanda, hymn = sukta, verse = verse
  - Yajurveda (Maitrayani, Black YV): book = kanda, hymn = prapathaka.anuvaka,
                verse = '' (the unit is the anuvaka section)
"""
import csv
import html
import re
import sys
from pathlib import Path


def strip_html(t: str) -> str:
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t).replace("\xa0", " ")


def clean(s: str) -> str:
    s = re.sub(r"\[Page[^\]]*\]", " ", s)
    s = s.replace("ṁ", "ṃ")  # Aufrecht RV uses ṁ for anusvara; unify with the others
    return re.sub(r"\s+", " ", s).strip()


def parse_rv(path: Path):
    buf = []
    pat = re.compile(r"\|\|\s*RV_(\d+),(\d+)\.(\d+)\s*$")
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pat.search(line)
        if m:
            buf.append(line[: m.start()])
            b, h, v = (int(x) for x in m.groups())
            yield dict(veda="Rigveda", text="RV (Aufrecht)", book=b, hymn=h, verse=v,
                       ref=f"RV {b}.{h}.{v}", sanskrit=clean(" ".join(buf).replace("|", " ")))
            buf = []
        elif line.strip() and not line.startswith("#"):
            buf.append(line)
        else:
            # blank line: verses never contain one, so drop headings like 'maṇḍala 1'
            buf = []


def parse_sv(path: Path):
    t = path.read_text(encoding="utf-8")
    body = t[t.find(" 1 1 1 ") :]  # start of the text proper
    # every verse ends with '.. N' (running number)
    for m in re.finditer(r"(.*?)\.\.\s*(\d+)(?=\s|$)", body, flags=re.S):
        n = int(m.group(2))
        raw = re.sub(r"(?:\b\d\s+){2,4}\d{2,4}[a-z]\b", " ", m.group(1))  # drop refs
        txt = clean(raw.replace(".", " "))
        if not txt:
            continue
        yield dict(veda="Samaveda", text="SV (Kauthuma)", book="P" if n <= 650 else "U",
                   hymn="", verse=n, ref=f"SV {n}", sanskrit=txt)


def parse_av(path: Path):
    t = strip_html(path.read_text(encoding="utf-8"))
    pat = re.compile(r"\(AVŚ_(\d+),(\d+)\.(\d+)([a-z]?)\)")
    hits = list(pat.finditer(t))
    verses = {}
    order = []
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(t)
        seg = t[m.end() : end]
        seg = re.sub(r"\|\|\s*\d+\s*\|\|", " ", seg).replace("|", " ")
        key = tuple(int(x) for x in m.groups()[:3])
        if key not in verses:
            verses[key] = []
            order.append(key)
        verses[key].append(seg)
    for b, h, v in order:
        yield dict(veda="Atharvaveda", text="AVŚ (Śaunaka)", book=b, hymn=h, verse=v,
                   ref=f"AVŚ {b}.{h}.{v}", sanskrit=clean(" ".join(verses[(b, h, v)])))


def parse_ms(path: Path):
    t = strip_html(path.read_text(encoding="utf-8"))
    pat = re.compile(r"//\s*MS_(\d+),(\d+)\.(\d+)\s*//")
    hits = list(pat.finditer(t))
    prev = hits[0].start()
    # text before the first marker: find start of the text (after header)
    first_start = t.rfind("\n\n\n", 0, hits[0].start())
    prev = first_start if first_start > 0 else 0
    for m in hits:
        seg = t[prev : m.start()]
        prev = m.end()
        seg = seg.replace("/", " ")
        k, p, a = (int(x) for x in m.groups())
        yield dict(veda="Yajurveda", text="MS (Maitrāyaṇī, Black YV)", book=k, hymn=f"{p}.{a}",
                   verse="", ref=f"MS {k}.{p}.{a}", sanskrit=clean(seg))


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    rows += list(parse_rv(raw / "rigveda_aufrecht.txt"))
    rows += list(parse_sv(raw / "samaveda_kauthuma.txt"))
    rows += list(parse_av(raw / "atharvaveda_saunaka.htm"))
    rows += list(parse_ms(raw / "yajurveda_maitrayani.htm"))
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["veda", "text", "book", "hymn", "verse", "ref", "sanskrit"])
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter(r["veda"] for r in rows)
    for k, v in c.items():
        books = sorted({r["book"] for r in rows if r["veda"] == k}, key=str)
        print(f"{k:12s} units={v:6d} books={books}")


if __name__ == "__main__":
    main()

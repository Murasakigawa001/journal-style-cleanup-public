#!/usr/bin/env python3
"""Audit a manuscript for traces left by machine translation or AI drafting.

Two modes. Alone, the script lists candidate traces in one file. With
--compare it reports what moved between two versions, so that a style pass
can be checked for damage rather than only for improvement.

The script decides nothing. Every flag is a candidate, and the author's
stated conventions decide what stays.

Usage
    python3 style_audit.py manuscript.docx
    python3 style_audit.py old.docx --compare new.docx
    python3 style_audit.py manuscript.docx --json
"""
import argparse
import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher

ORDINAL = re.compile(
    r"(?:^|[.!?]\s+)(?:The (?:first|second|third|fourth) (?:is|was|explanation|reason|path|dimension|constraint)"
    r"|(?:First|Second|Third|Fourth),\s"
    r"|A (?:second|third|fourth) (?:explanation|reason|path|dimension|constraint)"
    r"|(?:comes|come) (?:first|second|third|last)\b)")
METADISCOURSE = [
    "it is worth noting", "worth stating", "deserves comment", "needs care",
    "due to space", "owing to space", "space limits", "it should be noted",
    "needless to say", "arguably", "to some extent", "we do not claim",
    "it is important to note", "the reasons are worth", "in summary", "in conclusion",
]
CONNECTIVE = re.compile(r"^(Moreover|Furthermore|In addition|Additionally|At the same time)\b")
CJK = re.compile(r"[\u4e00-\u9fff]")
STAT = re.compile(r"\b(?:n\s*=|SE\b|CI\b|SD\b|p\s*[=<>]|df\b|IQR\b|OR\b|HR\b|RR\b)")
REF = re.compile(r"\b(?:Table|Figure|Fig\.|Section|Appendix|Chapter|Panel)\b")
CODE = re.compile(r"\b[A-Z]{2,}[-_]?\d{2,}\b")
NUM = re.compile(r"-?\d+(?:[.,]\d+)*")
FOREIGN_PUNCT = re.compile(r"[：；，。！？（）【】“”‘’—]")


def classify(inner):
    if STAT.search(inner):
        return "statistical"
    if REF.search(inner):
        return "cross-reference"
    if CODE.search(inner):
        return "code"
    letters = re.sub(r"[^A-Za-z]", "", inner)
    if letters and letters.isupper() and len(inner) < 40:
        return "abbreviation"
    if "," in inner or ";" in inner:
        return "enumerative"
    return "discursive"


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(\"])", text)
    return [p.strip() for p in parts if p.strip()]


def superscripts(doc):
    out = set()
    for p in doc.paragraphs:
        for r in p.runs:
            if r.font.superscript and r.text.strip():
                for n in re.findall(r"\d+", r.text):
                    out.add(int(n))
    return out


def load(path):
    from docx import Document
    doc = Document(path)
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return doc, paras


def audit(path):
    doc, paras = load(path)
    text = " ".join(paras)
    report = {
        "file": path,
        "words": len(text.split()),
        "sentences": len(sentences(text)),
        "paragraphs": len(paras),
        "cjk_characters": len(CJK.findall(text)),
        "foreign_punctuation": Counter(m.group(0) for m in FOREIGN_PUNCT.finditer(text)),
        "short_paragraph_openers": [],
        "ordinal_scaffolding": [],
        "metadiscourse": [],
        "machine_connectives": [],
        "uniform_length_runs": 0,
        "parentheses": Counter(),
        "semicolons": [],
        "repeated_phrases": [],
        "numbers": sorted({m.group(0).replace(",", "") for m in NUM.finditer(text)}),
        "superscripts": sorted(superscripts(doc)),
    }
    for para in paras:
        words = para.split()
        if len(words) < 25:
            continue
        sents = sentences(para)
        if len(sents) == 0:
            continue
        if len(sents[0].split()) < 9 and len(words) > 45:
            report["short_paragraph_openers"].append(sents[0])
        if CONNECTIVE.match(para):
            report["machine_connectives"].append(para.split(",")[0])
        for m in ORDINAL.finditer(para):
            report["ordinal_scaffolding"].append(m.group(0).strip())
        for phrase in METADISCOURSE:
            if phrase in para.lower():
                report["metadiscourse"].append(phrase)
        for m in re.finditer(r"\(([^()]{0,120})\)", para):
            report["parentheses"][classify(m.group(1))] += 1
        for m in re.finditer(r";", para):
            report["semicolons"].append(para[max(0, m.start() - 55):m.start() + 55])
        lens = [len(s.split()) for s in sents]
        for i in range(len(lens) - 2):
            trio = lens[i:i + 3]
            if max(trio) <= 1.2 * min(trio) and min(trio) >= 8:
                report["uniform_length_runs"] += 1
    toks = re.findall(r"[a-z]+", text.lower())
    tri = Counter(" ".join(toks[i:i + 3]) for i in range(len(toks) - 2))
    report["repeated_phrases"] = [(k, v) for k, v in tri.most_common(40) if v >= 5]
    report["parentheses"] = dict(report["parentheses"])
    report["foreign_punctuation"] = dict(report["foreign_punctuation"])
    return report


def compare(old_path, new_path):
    old_doc, old = load(old_path)
    new_doc, new = load(new_path)
    a, b = audit(old_path), audit(new_path)
    sm = SequenceMatcher(None, old, new, autojunk=False)
    changed = replaced = inserted = deleted = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace":
            changed += max(i2 - i1, j2 - j1)
            replaced += 1
        elif tag == "insert":
            changed += j2 - j1
            inserted += j2 - j1
        elif tag == "delete":
            changed += i2 - i1
            deleted += i2 - i1
    nums_a = {m.group(0).replace(",", "") for m in NUM.finditer(" ".join(old))}
    nums_b = {m.group(0).replace(",", "") for m in NUM.finditer(" ".join(new))}
    lost = sorted(nums_a - nums_b)
    gained = sorted(nums_b - nums_a)
    cites_a = set(a["superscripts"])
    cites_b = set(b["superscripts"])
    return {
        "old": old_path,
        "new": new_path,
        "words": (a["words"], b["words"], b["words"] - a["words"]),
        "sentences": (a["sentences"], b["sentences"], b["sentences"] - a["sentences"]),
        "paragraphs": (a["paragraphs"], b["paragraphs"], b["paragraphs"] - a["paragraphs"]),
        "paragraphs_touched": changed,
        "blocks_replaced": replaced,
        "blocks_inserted": inserted,
        "blocks_deleted": deleted,
        "numbers_lost": lost,
        "numbers_added": gained,
        "citations_lost": sorted(cites_a - cites_b),
        "citations_added": sorted(cites_b - cites_a),
        "short_openers": (len(a["short_paragraph_openers"]), len(b["short_paragraph_openers"])),
        "ordinals": (len(a["ordinal_scaffolding"]), len(b["ordinal_scaffolding"])),
        "metadiscourse": (len(a["metadiscourse"]), len(b["metadiscourse"])),
        "uniform_runs": (a["uniform_length_runs"], b["uniform_length_runs"]),
        "semicolons": (len(a["semicolons"]), len(b["semicolons"])),
    }


def show(r):
    print(f"FILE {r['file']}")
    print(f"WORDS {r['words']}   SENTENCES {r['sentences']}   PARAGRAPHS {r['paragraphs']}")
    print(f"NON-LATIN SCRIPT {r['cjk_characters']}   FOREIGN PUNCTUATION {sum(r['foreign_punctuation'].values())}")
    print(f"\nSHORT PARAGRAPH OPENERS ({len(r['short_paragraph_openers'])})")
    for s in r["short_paragraph_openers"]:
        print("  -", s)
    print(f"\nORDINAL SCAFFOLDING ({len(r['ordinal_scaffolding'])})")
    for s in r["ordinal_scaffolding"]:
        print("  -", s)
    print(f"\nMETADISCOURSE ({len(r['metadiscourse'])})")
    for s in sorted(set(r["metadiscourse"])):
        print("  -", s)
    print(f"\nMACHINE CONNECTIVES ({len(r['machine_connectives'])})")
    for s in r["machine_connectives"]:
        print("  -", s)
    print(f"UNIFORM SENTENCE-LENGTH RUNS {r['uniform_length_runs']}")
    print("\nPARENTHESES BY KIND")
    for k, v in sorted(r["parentheses"].items()):
        print(f"  {k}: {v}")
    print(f"\nSEMICOLONS ({len(r['semicolons'])})")
    for s in r["semicolons"]:
        print("  - ...", s.replace("\n", " "), "...")
    print("\nREPEATED PHRASES (>=5)")
    for k, v in r["repeated_phrases"]:
        print(f"  {v:3d}  {k}")


def show_compare(c):
    print(f"OLD {c['old']}\nNEW {c['new']}")
    for key in ("words", "sentences", "paragraphs"):
        a, b, d = c[key]
        print(f"{key.upper():12s} {a} -> {b}  ({d:+d})")
    print(f"PARAGRAPHS TOUCHED {c['paragraphs_touched']} "
          f"(replaced {c['blocks_replaced']}, inserted {c['blocks_inserted']}, deleted {c['blocks_deleted']})")
    print(f"NUMBERS LOST {c['numbers_lost'] or 'none'}")
    print(f"NUMBERS ADDED {c['numbers_added'] or 'none'}")
    print(f"CITATIONS LOST {c['citations_lost'] or 'none'}")
    print(f"CITATIONS ADDED {c['citations_added'] or 'none'}")
    for key in ("short_openers", "ordinals", "metadiscourse", "uniform_runs", "semicolons"):
        a, b = c[key]
        print(f"{key:16s} {a} -> {b}")
    flag = []
    if c["numbers_lost"] or c["citations_lost"]:
        flag.append("numbers or citations disappeared")
    if c["paragraphs_touched"] > max(3, int(0.3 * c["paragraphs"][0])):
        flag.append("more than a third of the paragraphs were rewritten")
    print("\nFLAGS " + ("; ".join(flag) if flag else "none"))


def main():
    ap = argparse.ArgumentParser(description="Audit traces of machine translation or AI drafting")
    ap.add_argument("file")
    ap.add_argument("--compare", metavar="NEW_DOCX", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        import docx  # noqa: F401
    except ImportError:
        sys.exit("python-docx is required")
    if a.compare:
        c = compare(a.file, a.compare)
        if a.json:
            print(json.dumps(c, indent=2))
        else:
            show_compare(c)
        return 0
    r = audit(a.file)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        show(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())

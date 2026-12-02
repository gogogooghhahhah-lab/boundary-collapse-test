#!/usr/bin/env python3
import argparse, csv, random, re
from collections import defaultdict
from boundary_collapse_benchmark import eva_first, eva_last, run_bct, split_midpoint, split_cv_strict

SANDHI_PREFS = {
    "y": ["q", "ch", "o"],
    "n": ["o", "d", "sh"],
    "l": ["ch", "sh", "o"],
    "r": ["o", "k", "ch"],
    "m": ["t", "l", "o"],
    "d": ["s", "q", "ch"],
    "s": ["k", "t", "o"],
}

DECK_WEIGHTS = {
    "alpha": 20,
    "beta1": 8, "beta_1": 8,
    "beta2": 8, "beta_2": 8,
    "beta3": 8, "beta_3": 8,
    "gamma1": 4, "gamma_1": 4,
    "gamma2": 4, "gamma_2": 4,
}

def load_official_naibbe(csv_path):
    uni = defaultdict(dict)
    pref = defaultdict(dict)
    suff = defaultdict(dict)
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            code = (row.get("code") or "").strip().lower()
            glyphs = (row.get("glyphs") or "").strip().lower()
            if not code or not glyphs or "_" not in code:
                continue
            head, letter = code.rsplit("_", 1)
            if head.startswith("unigram_"):
                uni[head[8:]][letter] = glyphs
            elif any(head.startswith(p) for p in ("bigram_prefix_", "bigram_first_", "prefix_", "first_", "bigram_1_", "bigram1_")):
                tname = re.sub(r"^(?:bigram_prefix_|bigram_first_|prefix_|first_|bigram_1_|bigram1_)", "", head)
                pref[tname][letter] = glyphs
            elif any(head.startswith(p) for p in ("bigram_suffix_", "bigram_second_", "suffix_", "second_", "bigram_2_", "bigram2_")):
                tname = re.sub(r"^(?:bigram_suffix_|bigram_second_|suffix_|second_|bigram_2_|bigram2_)", "", head)
                suff[tname][letter] = glyphs
    tables = {}
    for t in sorted(set(uni) | set(pref) | set(suff)):
        tables[t] = {"uni": uni[t], "pref": pref[t], "suff": suff[t]}
    print(f"Loaded {len(tables)} official Naibbe tables: {list(tables.keys())}")
    return tables

def encrypt_official_naibbe_sandhi(tables, plaintext, n_words=22000, bigram_prob=0.72, sandhi_p=0.5, seed=42):
    rng = random.Random(seed)
    tnames = list(tables.keys())
    base_deck = []
    for t in tnames:
        base_deck.extend([t] * DECK_WEIGHTS.get(t, 8))
    valid_chars = set(tables[tnames[0]]["pref"].keys()) | set(tables[tnames[0]]["uni"].keys())
    text = "".join(c for c in plaintext.lower() if c in valid_chars)

    words, i, prev_last = [], 0, None
    deck = []
    while len(words) < n_words and i + 2 < len(text):
        if not deck:
            deck = list(base_deck)
            rng.shuffle(deck)
        is_bi = rng.random() < bigram_prob
        c1 = text[i]
        c2 = text[i + 1] if is_bi else None
        i += 2 if is_bi else 1

        if sandhi_p > 0 and prev_last in SANDHI_PREFS and rng.random() < sandhi_p:
            prefs = SANDHI_PREFS[prev_last]
            cand = []
            for t in set(deck):
                g = tables[t]["pref"].get(c1) if is_bi else tables[t]["uni"].get(c1)
                if g and eva_first(g) in prefs:
                    cand.append(t)
            if cand:
                chosen = rng.choice(cand)
                deck.remove(chosen)
            else:
                chosen = deck.pop()
        else:
            chosen = deck.pop()

        tab = tables[chosen]
        if is_bi and c1 in tab["pref"] and c2 in tab["suff"]:
            w = tab["pref"][c1] + tab["suff"][c2]
        elif c1 in tab["uni"]:
            w = tab["uni"][c1]
        else:
            continue
        words.append(w)
        prev_last = eva_last(w)
    return [words[j:j + 9] for j in range(0, len(words), 9) if len(words[j:j + 9]) >= 2]

def generate_slot_table_sandhi(n_words=22000, sandhi_p=0.34, seed=42):
    rng = random.Random(seed)
    prefs_by_init = {
        "q": ["qo", "qok", "qot", "qop", "qof", "qod"],
        "ch": ["ch", "che", "cho", "chk", "cht", "cheo"],
        "sh": ["sh", "she", "sho", "shk", "sht", "sheo"],
        "o": ["ok", "ot", "op", "of", "ol", "or", "od"],
        "d": ["da", "do", "de", "dk", "dt"],
        "s": ["sa", "so", "se", "sk", "st"],
        "k": ["ka", "ko", "ke", "kch"],
        "t": ["ta", "to", "te", "tch"],
        "l": ["la", "lo", "le", "lk"],
    }
    suffs_by_last = {
        "y": ["ey", "dy", "ky", "ty", "edy", "eedy", "chy", "shy"],
        "n": ["ain", "aiin", "iin", "in", "oln", "orn"],
        "l": ["ol", "al", "el", "eol", "eal", "chol"],
        "r": ["or", "ar", "er", "eor", "ear", "chor"],
        "m": ["am", "om", "aim", "aiim"],
        "d": ["ed", "od", "ad", "eed"],
        "s": ["os", "as", "es", "eos"],
    }
    inits, lasts = list(prefs_by_init.keys()), list(suffs_by_last.keys())
    words, prev_last = [], None
    for _ in range(n_words):
        if prev_last in SANDHI_PREFS and rng.random() < sandhi_p:
            ig = rng.choice(SANDHI_PREFS[prev_last])
        else:
            ig = rng.choice(inits)
        w = rng.choice(prefs_by_init[ig]) + rng.choice(suffs_by_last[rng.choice(lasts)])
        words.append(w)
        prev_last = eva_last(w)
    return [words[j:j + 9] for j in range(0, len(words), 9) if len(words[j:j + 9]) >= 2]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--naibbe-csv", type=str, default="naibbe-cipher/references/naibbe_tables.csv")
    ap.add_argument("--plaintext", type=str, default="italian.txt")
    args = ap.parse_args()

    tables = load_official_naibbe(args.naibbe_csv)
    with open(args.plaintext, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    corpora = [
        ("SlotTable_Sandhi_34%",   generate_slot_table_sandhi(sandhi_p=0.34)),
        ("Naibbe_Off_0%_Sandhi",   encrypt_official_naibbe_sandhi(tables, text, sandhi_p=0.00)),
        ("Naibbe_Off_50%_Sandhi",  encrypt_official_naibbe_sandhi(tables, text, sandhi_p=0.50)),
        ("Naibbe_Off_100%_Sandhi", encrypt_official_naibbe_sandhi(tables, text, sandhi_p=1.00)),
    ]
    for lbl, lns in corpora:
        for sn, sf in [("midpoint", split_midpoint), ("cv_strict", split_cv_strict)]:
            r = run_bct(lns, sf, lbl, is_eva=True)
            if r["status"] == "OK":
                print(f"[{sn:<9}] {lbl:<24} | ΔD1={r['net_D1_mbit']:+6.1f} | ΔI={r['delta_I_cond_mbit']:+5.1f} | Z={r['z_score']:+5.1f}σ | η={r['eta_pct']:+5.2f}%")

if __name__ == "__main__":
    main()

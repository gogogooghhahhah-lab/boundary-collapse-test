#!/usr/bin/env python3
import argparse, csv, json, math, random, re
from collections import Counter, defaultdict

PAGE_HEADER_RE = re.compile(r"^<([a-zA-Z0-9]+)>\s*(.*)$")
META_VAR_RE = re.compile(r"\$([A-Z])=([A-Za-z0-9]+)")
LINE_RE = re.compile(r"^<([^>]+)>\s+(.*)$")
ALT_READING_RE = re.compile(r"\[([^\]:]+)(?::[^\]]+)?\]")
INLINE_COMMENT_RE = re.compile(r"<!.*?>")
EVA_COMPOUND_RE = re.compile(r"c[ktpf]h|ch|sh|[a-z]")
NAIBBE_CV_RE = re.compile(r"^([^eoai]*?(?:q|ch|sh|ckh|cth|cph|cfh|k|t|p|f|d|s|l|r))([eoai].*)$")

def eva_first(w):
    gs = EVA_COMPOUND_RE.findall(w)
    return gs[0] if gs else w[0]

def eva_last(w):
    gs = EVA_COMPOUND_RE.findall(w)
    return gs[-1] if gs else w[-1]

def split_midpoint(w):
    if len(w) < 4: return None, None
    m = len(w) // 2
    return w[:m], w[m:]

def split_cv_strict(w):
    m = NAIBBE_CV_RE.match(w)
    if m and len(m.group(1)) >= 2 and len(m.group(2)) >= 2:
        return m.group(1), m.group(2)
    return None, None

def parse_ivtff_voynich(path):
    lines, cur_f, cur_m = [], None, {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            s = raw.strip()
            if not s or s.startswith("#"): continue
            mp = PAGE_HEADER_RE.match(s)
            if mp and "." not in mp.group(1):
                cur_f, cur_m = mp.group(1), dict(META_VAR_RE.findall(mp.group(2)))
                continue
            if s.startswith("<!") and cur_f:
                for k, v in META_VAR_RE.findall(s): cur_m[k] = v
                continue
            ml = LINE_RE.match(s)
            if not ml or not cur_f or "," not in ml.group(1): continue
            mlt = re.search(r"([PLRC][a-z0-9]?)", ml.group(1).split(",", 1)[1])
            if not mlt or not mlt.group(1).startswith("P"): continue
            tc = ALT_READING_RE.sub(r"\1", INLINE_COMMENT_RE.sub("", ml.group(2)))
            tc = tc.replace("<%>", "").replace("<$>", "").replace("%", "").replace("<~>", ".")
            segs = []
            for rseg in tc.split("<->"):
                parts = re.split(r"([.,])", rseg.strip())
                items, i = [], 0
                while i < len(parts):
                    tok = parts[i].strip()
                    sep = parts[i + 1] if (i + 1 < len(parts) and parts[i + 1] in (".", ",")) else None
                    i += 2 if sep else 1
                    if not tok or any(c in tok for c in ("?", "*", "@", ";", "{", "}")):
                        if items:
                            items[-1] = (items[-1][0], None); segs.append(items); items = []
                        continue
                    ct = re.sub(r"[!\-'^=]", "", tok).lower()
                    if ct and re.fullmatch(r"[a-z]+", ct): items.append((ct, sep))
                    elif items:
                        items[-1] = (items[-1][0], None); segs.append(items); items = []
                if items:
                    items[-1] = (items[-1][0], None); segs.append(items)
            ws = [w for sg in segs for w, _ in sg]
            if len(ws) >= 2: lines.append({"L": cur_m.get("L", "?"), "segs": segs})
    all_w = Counter(w for ln in lines for sg in ln["segs"] for w, _ in sg)
    bi = Counter((sg[i][0], sg[i + 1][0]) for ln in lines for sg in ln["segs"] for i in range(len(sg) - 1))
    tw, tb = sum(all_w.values()), sum(bi.values())
    pmi_twins = {(w1, w2) for (w1, w2), c in bi.items() if all_w[w1 + w2] >= 2 and math.log2((c + 0.5) / max(0.5, tb * (all_w[w1] / tw) * (all_w[w2] / tw))) > 1.0}
    for ln in lines:
        t3 = []
        for it in ln["segs"]:
            if not it: continue
            cur = [it[0][0]]
            for i in range(len(it) - 1):
                wp, (wrp, sep), wn = cur[-1], it[i], it[i + 1][0]
                if ((sep == "," and all_w[wrp + wn] >= 1) or ((wrp, wn) in pmi_twins)) and len(wp) + len(wn) <= 13:
                    cur[-1] = wp + wn
                else: cur.append(wn)
            t3.extend(cur)
        ln["t3_ws"] = t3
    return {
        "Voynich_B_T3": [x["t3_ws"] for x in lines if x["L"] == "B"],
        "Voynich_A_T3": [x["t3_ws"] for x in lines if x["L"] == "A"],
    }

def load_plain_corpus(path, max_tokens=37000, line_len=9):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()
    if path.endswith(".tex"):
        raw = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", " ", re.sub(r"%.*", " ", raw))
    words = [w.lower() for w in re.findall(r"[^\W\d_]{2,}", raw, flags=re.UNICODE)]
    if max_tokens and len(words) > max_tokens: words = words[:max_tokens]
    return [words[i:i + line_len] for i in range(0, len(words), line_len) if len(words[i:i + line_len]) >= 2]

def mi_xy(xs, ys):
    n = len(xs)
    if n < 5: return 0.0
    cxy, cx, cy = Counter(zip(xs, ys)), Counter(xs), Counter(ys)
    return sum((v / n) * math.log2((v / n) / ((cx[a] / n) * (cy[b] / n))) for (a, b), v in cxy.items())

def cond_entropy(vals, conds):
    by_c = defaultdict(list)
    for v, c in zip(vals, conds): by_c[c].append(v)
    n = len(vals)
    return sum((len(lst) / n) * (-sum((k / len(lst)) * math.log2(k / len(lst)) for k in Counter(lst).values())) for lst in by_c.values())

def cmi_from_strata(strata):
    n_tot = sum(len(v) for v in strata.values())
    return 0.0 if n_tot == 0 else sum((len(v) / n_tot) * mi_xy([x[0] for x in v], [x[1] for x in v]) for v in strata.values())

def mean_std(vals):
    m = sum(vals) / len(vals)
    return (m, 0.0) if len(vals) < 2 else (m, math.sqrt(sum((x - m) ** 2 for x in vals) / (len(vals) - 1)))

def percentile(vals, p):
    sv = sorted(vals)
    k = (len(sv) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    return sv[int(k)] if f == c else sv[f] * (c - k) + sv[c] * (k - f)

def compute_net_d1(lines, is_eva=False, n_perm=100, seed=42):
    rng = random.Random(seed)
    f_fn = eva_first if is_eva else (lambda s: s[0])
    l_fn = eva_last if is_eva else (lambda s: s[-1])
    lc, fc = [], []
    for ws in lines:
        for a, b in zip(ws[:-1], ws[1:]):
            lc.append(l_fn(a)); fc.append(f_fn(b))
    obs = mi_xy(lc, fc)
    nulls = []
    for _ in range(n_perm):
        sh = list(fc); rng.shuffle(sh)
        nulls.append(mi_xy(lc, sh))
    nm, nsd = mean_std(nulls)
    return (obs - nm) * 1000.0

def run_bct(lines, split_fn, label, is_eva=False, top_k=40, n_perm=150, n_sub=80, seed=42):
    rng = random.Random(seed)
    f_fn = eva_first if is_eva else (lambda s: s[0])
    l_fn = eva_last if is_eva else (lambda s: s[-1])
    ps_lns = [[split_fn(w) for w in ws] for ws in lines]
    top_s = {k for k, _ in Counter(s for pl in ps_lns for p, s in pl if s and len(s) >= 2).most_common(top_k)}
    top_p = {k for k, _ in Counter(p for pl in ps_lns for p, s in pl if p and len(p) >= 2).most_common(top_k)}
    line_pairs = []
    for pl in ps_lns:
        lp = [(pl[i][1], pl[i + 1][0], l_fn(pl[i][1]), f_fn(pl[i + 1][0])) for i in range(len(pl) - 1) if pl[i][1] in top_s and pl[i + 1][0] in top_p

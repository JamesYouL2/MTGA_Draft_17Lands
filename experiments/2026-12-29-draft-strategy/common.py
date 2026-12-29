"""A set's drafts with card quality, colors and the drafter's lane before every pick."""

import glob
import gzip
import json
import os

import numpy as np

COLORS = "WUBRG"
PAIRS = np.array([[a, b] for a in range(5) for b in range(a + 1, 5)])
RATED = 500  # copies seen in a half for a card's own win rate to count


def cards(names, dataset):
    """Color flags (card, WUBRG), land, rarity (0 common, 1 uncommon, 2 rare or mythic)."""
    data = list(json.load(gzip.open(dataset))["card_ratings"].values())
    by = {}
    for c in data:
        by.setdefault(c["name"], c)
        by.setdefault(c["name"].split(" // ")[0], c)
    lost = lambda n: [c for k, c in by.items() if len(k) == len(n) and all(a in (b, "?") for a, b in zip(n, k))]  # noqa: E731
    col, land, rare = np.zeros((len(names), 5), bool), np.zeros(len(names), bool), np.zeros(len(names), int)
    unknown = np.ones(len(names), bool)
    for i, n in enumerate(names):
        c = by.get(n) or by.get(n.split(" // ")[0]) or (lost(n) or [None])[0] if n else None
        if c:
            unknown[i] = False
            col[i] = [x in (c["colors"] or []) for x in COLORS]
            land[i] = "Land" in (c["types"] or [])
            rare[i] = {"common": 0, "uncommon": 1}.get(c["rarity"], 2)
    land[[i for i, n in enumerate(names) if n in ("Plains", "Island", "Swamp", "Mountain", "Forest")]] = True
    return col, land, rare, unknown


def load(path, dataset):
    z = np.load(path)
    d = {k: z[k] for k in z}
    d["col"], d["land"], d["rare"], d["unknown"] = cards(list(d["names"]), dataset)
    n, w = d["gih_n"], d["gih_w"]
    spell = ~d["land"] & ~d["unknown"]
    spell[0] = False
    d["spell"] = spell
    q = np.zeros_like(n)
    for h in (0, 1):  # quality of a card for drafts in half h: from the other half
        m, k = n[1 - h], w[1 - h]
        mean = k[spell].sum() / m[spell].sum()
        r = 100 * (k + 300 * mean) / (m + 300)
        known = spell & (m >= RATED)
        base = np.average(r[known], weights=None)
        q[h] = np.where(spell, r - base, -5.0)
        d.setdefault("sd", []).append(r[known].std())
        d.setdefault("bomb_at", []).append(np.quantile(r[known] - base, 0.95))
        q[h][~known & spell] = np.minimum(q[h][~known & spell], 0)
    d["q"] = q
    d["y"] = 100 * d["gwon"] / np.maximum(1, d["games"])
    d["ok"] = (d["games"] >= 2) & (d["skill"] > 0) & (d["picks"][:, :, :12] > 0)[:, 1:].all((1, 2))
    d["no_first"] = (d["picks"][:, 0, 0] == 0).mean() > 0.5  # two dumps leave out pick 1
    d["strong"] = (d["skill"] >= 0.60) & (d["ngames"] >= 50)
    return d


def pools(d, at):
    """(draft, 45, 5): each color's weight in the pool before each pick. A card's weight is its
    quality above a poor card (-4 points), split over its colors."""
    p = d["picks"][at].reshape(len(at), 45)
    h = d["half"][at][:, None]
    w = np.maximum(0.2, d["q"][h, p] + 4) * (p > 0) * d["spell"][p]
    c = d["col"][p] / np.maximum(1, d["col"][p].sum(-1, keepdims=True))
    s = np.cumsum(w[..., None] * c, 1)
    return np.concatenate([np.zeros_like(s[:, :1]), s[:, :-1]], 1), s[:, -1]


def lane(pool, tiny=1e-6):
    """The pair of colors with the most weight, as flags; and the top color."""
    o = np.argsort(-(pool + tiny * np.arange(5)[::-1]), -1)
    f = np.zeros(pool.shape, bool)
    np.put_along_axis(f, o[..., :2], True, -1)
    return f, o


def noise_cut(d, at):
    """Win rate less what the drafter's record and the set predict."""
    s = d["skill"][at] * 100 - 55
    g = np.minimum(d["ngames"][at], 500)
    x = np.column_stack([np.ones(len(at)), s, s * s, s**3 / 100] + [g == v for v in np.unique(g)[1:]]).astype(float)
    w = d["games"][at].astype(float)
    y = d["y"][at]
    b = np.linalg.lstsq(x * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
    return y - x @ b, w


def fit(y, x, w, fixed=None):
    """Weighted least squares with robust errors, within the groups of `fixed`."""
    x = np.column_stack(x).astype(float)
    if len(y) < 300:
        return np.full(x.shape[1], np.nan), np.full(x.shape[1], np.nan)
    if fixed is None:
        fixed = np.zeros(len(y), int)
    _, g = np.unique(fixed, return_inverse=True)
    tot = np.bincount(g, w)
    out = lambda v: v - (np.bincount(g, w * v) / tot)[g]  # noqa: E731
    y, x = out(y), np.column_stack([out(c) for c in x.T])
    a = np.linalg.pinv(x.T @ (x * w[:, None]))
    b = a @ (x.T @ (w * y))
    e = (x * (w * (y - x @ b))[:, None])
    return b, np.sqrt(np.diag(a @ (e.T @ e) @ a))

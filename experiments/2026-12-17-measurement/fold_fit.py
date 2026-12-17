"""One fold of the bake-off (PROTOCOL.md, M2): fit every model, score the test decks.

    python fold_fit.py FEATURES --drafts PREP --fold FDN --out fold-FDN
    python fold_fit.py FEATURES --drafts PREP --fold chrono --out fold-chrono

--fold SET holds that set out (S1); --fold chrono trains on each set's drafts
up to its two-thirds point in draft time and scores the rest (S2). Writes
OUT.npz (per test deck: id, set, games, and each model's deck part and log
loss) and OUT.json (per test set: log loss per game, calibration slope, spread;
coefficients; LightGBM's rounds).
"""

import argparse
import json
import time

import numpy as np

from meas_data import RIDGE, Decks, cell_ll, newton, refit_intercept, standardize

GLM = {
    "controls": ([], False, False),
    "A": (["score"], False, False),
    "A_own": (["score"], True, False),
    "B": (["score", "terms"], False, False),
    "B_own": (["score", "terms"], True, False),
    "C": (["score", "terms", "spell"], False, True),
    "C+": (["score", "terms", "spell", "land"], False, True),
}
BOOST = {"D": ["score", "terms", "spell"], "D+": ["score", "terms", "spell", "land"]}
LGB_PARAMS = {"objective": "binary", "learning_rate": 0.05, "num_leaves": 15,
              "min_data_in_leaf": 200, "verbose": -1, "num_threads": 4, "seed": 1}


def masks(D, fold):
    if fold == "chrono":
        train = np.zeros(D.n, dtype=bool)
        for s in D.sets:
            m = D.set == s
            t = D.time[m]
            cut = np.nanquantile(t, 2 / 3)
            train[np.where(m)[0][t <= cut]] = True
        return train, ~train
    if fold not in D.sets:
        raise SystemExit(f"no set {fold}")
    return D.set != fold, D.set == fold


def evaluate(D, test, part, ctrl_cells, cell_test):
    """Per test set: log loss per game, calibration slope (SE), spread; and each
    test deck's summed negative log likelihood."""
    out, ll_deck = {}, np.zeros(D.n)
    for s in sorted(set(D.set[test])):
        cm = cell_test & (D.set[D.c_deck] == s)
        dk = D.c_deck[cm]
        w, g = D.c_wins[cm], D.c_games[cm]
        eta = part[dk] + ctrl_cells[cm]
        a = refit_intercept(eta, w, g)
        ll = -cell_ll(eta + a, w, g)
        np.add.at(ll_deck, dk, ll)
        if np.ptp(part[dk]) > 0:
            X = np.column_stack([np.ones(cm.sum()), part[dk]])
            b, Hinv = newton(X, w, g, offset=ctrl_cells[cm])
        else:  # controls only: no deck part to calibrate
            b, Hinv = np.array([0.0, np.nan]), np.full((2, 2), np.nan)
        dm = test & (D.set == s)
        order = np.argsort(part[dm], kind="stable")
        q = len(order) // 5
        W, G = D.wins[dm], D.games[dm]
        spread = (W[order[-q:]].sum() / G[order[-q:]].sum() - W[order[:q]].sum() / G[order[:q]].sum()
                  if np.ptp(part[dm]) > 0 else float("nan"))
        out[s] = {"ll": float(ll.sum() / g.sum()), "games": float(g.sum()), "slope": float(b[1]),
                  "slope_se": float(np.sqrt(Hinv[1, 1])), "spread": float(spread)}
    return out, ll_deck


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts")
    ap.add_argument("--fold", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-boost", action="store_true", help="smoke tests only")
    args = ap.parse_args(argv)
    t0 = time.time()

    D = Decks(args.features, args.drafts)
    train, test = masks(D, args.fold)
    tr_sets = sorted(set(D.set[train]))
    cell_train, cell_test = train[D.c_deck], test[D.c_deck]
    # Controls: set (training only), on the play, player.
    noset = np.column_stack([D.c_play, D.player[D.c_deck]])
    sets_c = (D.set[D.c_deck][:, None] == np.array(tr_sets)[None, :]).astype(float)
    ctrl_train = np.hstack([sets_c, noset])
    summary = {"fold": args.fold, "train_decks": int(train.sum()), "test_decks": int(test.sum()),
               "models": {}}
    parts, lls = {}, {}
    ctrl_of_A = None

    for name, (blocks, own, ridge) in GLM.items():
        B = np.hstack([D.block(b, own) for b in blocks]) if blocks else np.zeros((D.n, 0))
        kb = B.shape[1]
        if ridge:
            mu, sd = standardize(B, train)
            B = (B - mu) / sd
        X = np.hstack([B[D.c_deck], ctrl_train])
        pen = np.r_[np.full(kb, RIDGE if ridge else 0.0), np.zeros(ctrl_train.shape[1])]
        beta, Hinv = newton(X[cell_train], D.c_wins[cell_train], D.c_games[cell_train], ridge=pen)
        part = B @ beta[:kb] if kb else np.zeros(D.n)
        ctrl_cells = noset @ beta[kb + len(tr_sets):]
        if name == "A":
            ctrl_of_A = (sets_c @ beta[kb:kb + len(tr_sets)] + ctrl_cells, ctrl_cells)
        res, ll = evaluate(D, test, part, ctrl_cells, cell_test)
        parts[name], lls[name] = part, ll
        summary["models"][name] = {"per_set": res, "coef": beta[:kb].tolist(),
                                   "se": np.sqrt(np.diag(Hinv)[:kb]).tolist()}
        print(f"{args.fold} {name}: {time.time() - t0:.0f}s", flush=True)

    if not args.skip_boost:
        import lightgbm

        val = D.val()
        full_ctrl, ctrl_cells = ctrl_of_A
        for name, blocks in BOOST.items():
            Z = np.hstack([D.block(b) for b in blocks])

            def rows(cm):
                dk = D.c_deck[cm]
                return lightgbm.Dataset(
                    np.vstack([Z[dk], Z[dk]]),
                    label=np.r_[np.ones(len(dk)), np.zeros(len(dk))],
                    weight=np.r_[D.c_wins[cm], D.c_games[cm] - D.c_wins[cm]],
                    init_score=np.r_[full_ctrl[cm], full_ctrl[cm]], free_raw_data=False)

            fit_c = cell_train & ~val[D.c_deck]
            val_c = cell_train & val[D.c_deck]
            dtrain = rows(fit_c)
            dval = rows(val_c)
            model = lightgbm.train(LGB_PARAMS, dtrain, num_boost_round=2000, valid_sets=[dval],
                                   callbacks=[lightgbm.early_stopping(50, verbose=False)])
            part = model.predict(Z, raw_score=True, num_iteration=model.best_iteration)
            res, ll = evaluate(D, test, part, ctrl_cells, cell_test)
            parts[name], lls[name] = part, ll
            summary["models"][name] = {"per_set": res, "best_iteration": int(model.best_iteration)}
            print(f"{args.fold} {name}: {model.best_iteration} rounds, {time.time() - t0:.0f}s", flush=True)

    names = list(parts)
    np.savez_compressed(
        args.out + ".npz",
        id=D.id[test], set=D.set[test], draft=D.draft[test], games=D.games[test],
        names=np.array(names),
        part=np.column_stack([parts[k][test] for k in names]),
        ll=np.column_stack([lls[k][test] for k in names]),
    )
    summary["seconds"] = time.time() - t0
    with open(args.out + ".json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()

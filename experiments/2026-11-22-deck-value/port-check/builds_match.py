import gzip, json, sys
repo, dataset, drafts_path = sys.argv[1:4]
sys.path[:0] = [repo, f"{repo}/Tools/AdvisorReplay", __file__.rsplit("/", 1)[0]]
import replay, p3_heads
from src.advisor import deck_value as dv
from src.advisor.deck_scorer import identify_top_pairs, calculate_holistic_score
app = p3_heads.HeadApp(dataset); cl, m = app.card_logic, app.metrics
def sig(deck): return tuple(sorted(f"{c['name']}:{c.get('count',1)}" for c in deck or []))
drafts = json.load(gzip.open(drafts_path, "rt"))[:int(sys.argv[4])]
n_cmp = 0
for d in drafts:
    pool_names = []
    for pack_no, pick_no, taken, pack_names, by_card in d["picks"]:
        pool_names = replay.in_pick_order(pool_names, by_card)
        pack, pool = app.cards(pack_names), app.cards(pool_names)
        nf = p3_heads.fillers_for(len(pool))
        assert nf == dv.filler_count(len(pool))
        for card in {x["name"]: x for x in pack}.values():
            app.cache = {}
            pv = app.value(pool + [card], nf)
            full_p = pool + [card] + app.fillers[:nf]
            full_h = pool + [card] + dv.make_fillers(nf, m)
            # rebuild prototype's best by hand for both
            def best(full):
                out = []
                for pair in identify_top_pairs(full, m):
                    out.append(("con", cl.build_variant_consistency(full, pair, m), pair, False))
                    out.append(("cur", cl.build_variant_curve(full, pair, m), pair, False))
                    deck, sp = cl.build_variant_greedy(full, pair, m)
                    out.append(("gre", deck, pair + [sp] if sp else pair, False))
                deck, colors = cl.build_variant_soup(full, m)
                out.append(("soup", deck, colors[:3] if colors else ["All Decks"], True))
                return out
            bp, bh = best(full_p), best(full_h)
            sp = [(k, calculate_holistic_score(dk, c, len(full_p), m)[0] - 0.229 * app.splash_spells(dk, c, s)) for k, dk, c, s in bp if dk]
            if abs(max(x[1] for x in sp) - pv) > 1e-9:
                print("proto hand != app.value", max(x[1] for x in sp), pv); sys.exit()
            same_builds = [ (a[0], a[2], b[2], sig([x for x in (a[1] or []) if 'Filler' not in x['name']]) == sig([x for x in (b[1] or []) if 'Filler' not in x['name']])) for a, b in zip(bp, bh)]
            if any(not s or ca != cb for _, ca, cb, s in same_builds) or len(bp) != len(bh):
                print("pick", pack_no, pick_no, card["name"], "nf", nf)
                for x in same_builds: print(x)
                for a in bh:
                    if a[1]: print('helper', a[0], a[2], sorted(x['name'] for x in a[1] if 'Filler' in x['name'])[:3], len([x for x in a[1] if 'Filler' in x['name']]))
                for a in bp:
                    if a[1]: print('proto', a[0], a[2], len([x for x in a[1] if 'Filler' in x['name']]))
                sys.exit()
            n_cmp += 1
print(f"all builds identical: {n_cmp} pool+card states, {len(drafts)} drafts")

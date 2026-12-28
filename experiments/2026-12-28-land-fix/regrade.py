"""SNC with a one-color match on a fetch priced as an ordinary fetch: python regrade.py flat|asis"""
import sys, os
N='experiments/2026-12-28-land-fix'; sys.path.insert(0,N)
import fix_report as fr
p=fr.br.priced; old=p.points; hit={}
def points(card, colors, known):
    made, fetch = p.v.makes(card)
    if fetch and len(made & set(colors)) < 2:
        hit[card["name"]] = hit.get(card["name"],0)+1
        if MODE=="flat": return 0.132
    return old(card, colors, known)
MODE=sys.argv.pop(1); p.points=points
try: fr.main(sys.argv[1:])
finally: print("one-match fetches priced:",hit, file=sys.stderr)

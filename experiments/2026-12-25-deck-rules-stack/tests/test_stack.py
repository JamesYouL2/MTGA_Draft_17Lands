import importlib.util
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    spec = importlib.util.spec_from_file_location(f"stack_{name}", os.path.join(HERE, f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


H, V = load("heads"), load("verdict")


def test_every_stack_fits_the_app():
    folder = os.path.join(HERE, "..", "..", "src", "advisor")
    texts = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in (H.first.B, H.first.C, H.first.M)}
    seen = set()
    for head in H.HEADS:
        text = H.first.edited(texts, head)[H.first.B]
        compile(text, head, "exec")
        assert ("< 20" in text) == (head in ("splash", "splash+soup", "best-card-out"))
        seen.add(text)
    assert len(seen) == len(H.HEADS)


def reading(c, screw=0.0):
    r = (c, 0.002)
    return {"C": r, "C+": r, "D": r, "color_screw_t3": (screw, 0.1, 9), "sets": {"C": {"A": r}, "C+": {"A": r}}}


def run(**bad):
    pools = {p: reading(0.0) for p in (*V.PAIRS, (V.RARE, V.SPLASH))} | {(V.SPLASH, V.BASE): reading(0.05)}
    drafts = {p: reading(0.0) for p in V.PAIRS}
    pools.update(bad.get("pools", {}))
    drafts.update(bad.get("drafts", {}))
    return {n: port for n, _, _, port in V.decide(pools, drafts)}


def test_what_is_ported():
    assert run() == {"splash": True, "soup": True, "rare": True}
    assert run(pools={(V.SPLASH, V.BASE): reading(0.0)}) == {"splash": False, "soup": False, "rare": False}
    assert run(pools={(V.SOUP, V.SPLASH): reading(0.03, screw=2.1)}) == {"splash": True, "soup": False, "rare": True}
    # Without soup, rare is read on top of splash alone.
    assert run(pools={(V.SOUP, V.SPLASH): reading(0.03, screw=2.1), (V.RARE, V.SPLASH): reading(-0.1)})["rare"] is False
    assert run(drafts={(V.SOUP, V.SPLASH): reading(-0.06)})["soup"] is False

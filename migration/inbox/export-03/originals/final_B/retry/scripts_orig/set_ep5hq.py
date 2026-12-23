"""set_ep5hq.py — EP5 HQ-rebuild set (segment 48, "I got in!").

Wraps set_ep5 (not modified): same restaurant + EP5 dressing (photo, fu, per-shot "ep5" block read from
--shots), plus the celebration marks: Mom left of Leo, Nai Nai + Grandpa right of him (as in the HQ clip).
"""
import set_ep5


def build(E, ep):
    S = set_ep5.build(E, ep)
    E.mark("ep5hq_mom_l", -8.1, 4.45, 26)
    E.mark("ep5hq_gma_r", -2.35, 4.45, -20)
    E.mark("ep5hq_gpa_r", -0.75, 4.0, -26)
    return S

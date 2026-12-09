"""Real-world set dressing for chapter rooms: dress(ch, room_or_ground_name, kind, seed=0).

Kinds come from design/art/location-references.md (homes and public places in sets_a.py, work and
care places in sets_b.py). Each dresser adds props to real proportions along the walls, a few things to
look at (examine), and signs of life (walkers, fans, birds, buses, trains, flickering tubes), and never
puts anything where the story already has something (see keep_clear in sets_common.py).
"""
from sets_a import DRESSERS as _A
from sets_b import DRESSERS as _B

DRESSERS = {**_A, **_B}


def dress(ch, area, kind, seed=0, **opts):
    if kind not in DRESSERS:
        raise ValueError(f"dress: kind {kind!r}; use one of {sorted(DRESSERS)}")
    return DRESSERS[kind](ch, area, seed=seed, **opts)

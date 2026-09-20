# Coupling axis correction

2026-09-20. Initial renderer rejected a teacher-layer sample above the declared upper axis bound2.8 (ValueError: Plot sample outside declared domain: coupling). Preserve original renderer and numeric snapshot here. Raise display upper bound to3.0; no program, curve samples, losses or tolerance changed. The normalizing-flow SVGs already generated are unchanged.

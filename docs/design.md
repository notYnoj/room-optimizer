# Design notes

## The contract (spaceopt/core/schema.py)
| Attribute | Values |
|---|---|
| space:category | bed, desk, chair, ... (profile categories) |
| space:owner | me / roommate / housing / shared |
| space:movable | fixed / heavy / movable / light |
| space:massKg, space:prepMinutes, space:keepValue | numbers |
| space:removable | never / ask / yes |
| space:againstWall, space:needsOutlet | bool |
| space:frontClearance | meters |
| space:zoneType (zones) | mine / locked / shared / keepClear |

Positions: meters, z up, item CENTERS. rot = 0/90/180/270 CCW. Front = local +y.

## USD scene
`/Space/Walls`, `/Space/Fixtures`, `/Space/Items`, `/Space/Zones` (purpose = guide).
Plans are variants; a removed item is `prim.SetActive(False)` inside that variant.

## Who fills each label
Model (Cosmos): category, mass, prep, needsOutlet, toss candidates.
Code: movable (from mass), againstWall (tall + shallow), frontClearance (category), owner (zones).
You: review flagged labels, keepValue (3 questions), zones.

## Rules (cheap first)
in_bounds, fixed_stays, zones, no_overlap, keep_clear, against_wall, outlets, windows,
can_lift, essentials, walkway (grid + BFS, obstacles grown by half the walkway width).

## Files between Isaac Sim and spaceopt_ml (projects/<name>/)
renders/ -> image_features.npz; judgments.jsonl -> taste_model.npz; clips/ -> labels.json

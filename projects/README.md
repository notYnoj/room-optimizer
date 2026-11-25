# projects/

One folder per space you optimize. Everything for that space lives here:

```
projects/my_dorm/
  room.json          hand-measured layout (or the import of a scan)
  space.usd          the clean USD scene Space Optimizer builds
  clips/             short videos per area, for the auto-labeler
  labels.json        what the labeler filled in (you review it)
  renders/           pictures of candidate layouts
  judgments.jsonl    your A/B picks, one per line
  taste_model.npz    your trained taste model
```

Only `example_dorm/` is tracked in git; your real projects stay private.

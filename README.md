# Space Optimizer

Finds a better layout for a space that's quick to actually carry out.
You scan the space, a vision model fills in what each item is, you mark what's yours,
and a search finds legal layouts scored by a taste model that learned from your A/B picks.
First profile: **dorm room**. The engine is general; new kinds of space are new profiles.

## Where it lives and why
`C:\isaacsim\extsUser\ynoj.space_optimizer\`. Isaac Sim already looks in `extsUser`,
so there's no setup: the whole repo **is** the extension.

## Turn it on
After you write `extension.py` (milestone 1): Isaac Sim > **Window > Extensions** > search
`Space Optimizer` > **ENABLED** + **AUTOLOAD**.
(You can disable the old `room.optimizer.ynoj` test extension.)

## Layout
```
config/extension.toml      ID card: two Python packages, spaceopt + ynoj.space_optimizer
spaceopt/                  ENGINE: plain Python + numpy, no Isaac Sim imports
  core/                    geometry, model (Space/Item/Zone/Layout), schema, profile
  rules/                   one file per rule; rules/__init__.py runs them in order
  cost/effort.py           minutes per plan
  search/annealing.py      the optimizer
  taste/                   features + fast taste-model scoring
  io/                      room.json + RoomPlan .usdz import
  profiles/dorm_room.json  everything dorm-specific
ynoj/space_optimizer/      ISAAC SIM LAYER: window, USD bridge, rendering, physics check
  ui/                      one file per step in the window
spaceopt_ml/               RUNS OUTSIDE ISAAC SIM: Cosmos labeler, C-RADIO, training
projects/                  one folder per space (yours stay out of git)
tests/                     pytest for the engine, no Isaac Sim needed
docs/design.md             the contract: attributes, zones, rules
```

## Working on it
- Edit in VS Code with `C:\isaacsim` open as the folder (autocomplete is set up for this folder).
- Save a `.py` file -> Isaac Sim hot-reloads the extension.
- Errors show in Isaac Sim's **Console** tab.
- Engine tests (any Python with numpy + pytest), from this folder: `python -m pytest tests`

## Build order (search the code for `TODO(milestone N)`)
| # | What | Files | Done when |
|---|---|---|---|
| 1 | Load room.json, build the USD scene | io/space_json.py, usd_bridge.py | example room shows up; reading it back matches |
| 2 | Rules + tests | rules/*.py, core/geometry.py | ~25 tests pass, is_legal < 10 ms |
| 3 | Label + Zones steps | ui/label_tab.py, ui/zones_tab.py | your room labeled, zones saved in USD |
| 4 | Effort + search + plans | cost/effort.py, search/annealing.py, taste/features.py | 3 plans with move lists |
| 5 | RoomPlan import | io/roomplan.py | scan imports with < 5 cm error |
| 6 | Renders + Judge + v0 taste model | render.py, ui/judge_tab.py, spaceopt_ml/train | 100 picks, held-out accuracy |
| 7 | Active learning + C-RADIO | spaceopt_ml/embed, train/pick_next_pairs.py | learning curve: active vs random |
| 8 | Tossing + auto-labeler | spaceopt_ml/labeler, rules/essentials.py | removals in plans, labels reviewed |
| 9 | Package | README, docs/ | demo video + results write-up |

## Git (once)
```
cd C:\isaacsim\extsUser\ynoj.space_optimizer
git init
git add .
git commit -m "Space Optimizer skeleton"
```
Then push it to a new GitHub repo. Reinstalling Isaac Sim would delete this folder, so push often.

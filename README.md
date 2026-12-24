# 26-crooked: flex for Kusch's Crooked League

The fantasy model itself lives in the `SADLidp` repository (it already builds Crooked's K and DEF page). This
branch holds the flex work done on 2026-12-24, kept here because this session can only push to this repository.

| Path | What it is |
|---|---|
| `week16.md` | This week's flex board and lineup notes (dated; read first) |
| `research/flex-and-precision.md` | How big the flex problem is, the sources read, and ideas that could sharpen the numbers, each with an honest size |
| `research/flex-tab-week16.png` | The new FLEX tab, built offline from the real week-16 data |
| `research/scripts/` | The measurement scripts (`REGISTERED.md` was written before the data was pulled) |
| `sadlidp-flex/0001-offensive-flex-for-crooked.patch` | The change to the model: one commit on top of `SADLidp` `main` at `edbf397` |

## Applying the patch to the model
```
git clone https://github.com/layne-burns/SADLidp && cd SADLidp
git checkout -b flex-crooked edbf397
git am ../26-crooked/sadlidp-flex/0001-offensive-flex-for-crooked.patch
uv sync --frozen && uv run --frozen pytest -q      # 433 tests
```

## What is and is not verified
- Verified offline: 433 tests pass (405 before the change); every SADL file and every shared file is byte-identical
  with flex on or off; the stage run on the real week-16 responses gives the same numbers as a separately written
  prototype.
- **Not verified:** the change has never run inside the scheduled GitHub Actions sync. Nothing has been pushed to
  `SADLidp`.

# futoshiki-blitz-solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dagol04/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dagol04/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in a single Python file. Each cell keeps a bitmask
of candidate values; a work queue propagates every shrink — a singleton
removes its value from its row and column, and each inequality `a < b`
trims `b` to values above `min(a)` and `a` to values below `max(b)`, so
bounds travel through empty cells along inequality chains. Search branches
on the undecided cell with the fewest candidates (MRV), tie-broken by
inequality degree. That propagation is what keeps sparse 8×8 puzzles —
where plain backtracking times out — comfortably inside the 1.9 s cap:
the 31-puzzle practice file solves in about 0.09 s locally, and a batch of
32 minimal-clue 7×7/8×8 puzzles of my own generation in about 0.11 s.

In grading it reads the batch from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grids to `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`). Run by hand with no input file present, it
reads stdin and writes stdout instead.

![Solved grid preview](screenshot.png)

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=wb8h7f8k&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>

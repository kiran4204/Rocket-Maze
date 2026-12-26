# Auto-Level-Designer

A Python maze game: get from start to exit in levels designed by a genetic algorithm.

**Goal:** guide the 🚀 from `S` to 🏁 without crossing the rocks (🪨).

## Features

- A new level every game
- Move counter and star rating
- Solution view and replay

## Run it

Needs Python 3.6 or newer. No extra libraries.

```bash
python designer.py
```

## How it works

1. Creates 60 random mazes.
2. Checks each can be solved, using breadth-first search.
3. Scores them: route length plus two points for each dead end.
4. Keeps the best 15 and breeds new mazes from them, with small random changes.
5. Repeats for 150 generations.

Then you play the best maze with `w`, `a`, `s` and `d`, and can see its solution afterwards.

## Settings to try

Change `SIZE`, `GENERATIONS` or `MUTATION` at the top of `designer.py`.

# Sudoku Lab

Sudoku Lab is a small, interactive exploration of a central question in computer science: **how does finding a solution compare with checking one?** It creates 9×9 Sudoku puzzles, solves them with an explainable search, and verifies proposed solutions against their original clues.

## The idea: P versus NP

The project grew out of a discussion about cryptography, hard computational problems, and P versus NP. In informal terms, P versus NP asks whether every decision problem whose solutions can be verified in polynomial time can also be solved in polynomial time. Sudoku gives us a concrete way to explore the difference between *finding* and *checking* a solution.

Given a completed board, the verifier checks each row, column, and 3×3 box and confirms that the original clues remain unchanged. The solver must find a board that meets those constraints; when direct deductions run out, it may need to search through alternatives.

This is a learning tool, not a proof that P equals or differs from NP. Complexity theory studies how an algorithm scales across inputs of growing size. Ordinary 9×9 Sudoku has a fixed size; it is the **generalized Sudoku decision problem** that is NP-complete. Fast results on particular puzzles do not establish a polynomial-time solution for every generalized instance. Nor does this project implement or attack cryptography.

## What it does

- **Solve:** computes possible values for each empty cell; applies single-candidate and single-position deductions; then uses backtracking when needed, choosing a cell with the fewest candidates.
- **Explain:** records deductions, tentative guesses, and backtracks with their search depth. The notebook includes steps from unsuccessful branches.
- **Verify:** checks that the proposed solution is complete, obeys Sudoku rules, and preserves the original puzzle's clues.
- **Create:** shuffles a completed board and removes clues while checking that exactly one solution remains. It aims for 36 clues but may retain more; clue count does not by itself define difficulty.
- **Explore in the browser:** enter or generate clues, solve a puzzle, reset it, or fill in and verify your own solution.

## Run locally

Requires Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). From the project directory:

```powershell
uv sync
uv run uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**. Keep the server running while using the app. Open the page through this address rather than opening `frontend/index.html` directly: FastAPI serves both the frontend assets and the API.

1. Enter clues and click **Save puzzle**, or click **Generate puzzle**.
2. Fill in the remaining cells and click **Verify board**, or click **Solve puzzle**.
3. Read the solver's notebook to see its deductions and search decisions. A backtrack discards the corresponding guess and moves made after it in that branch.

Stop the server with `Ctrl+C`.

## API

Interactive documentation is available at **http://127.0.0.1:8000/docs** while the server is running. Boards are 9×9 arrays of integers, with `0` representing an empty cell.

| Endpoint | Request | Purpose |
| --- | --- | --- |
| `POST /api/solve` | `{"puzzle": [[...], ...]}` | Return a solution, if one exists, and the solver's steps. |
| `POST /api/verify` | `{"puzzle": [[...], ...], "solution": [[...], ...]}` | Check a proposed solution against a puzzle. |
| `POST /api/generate` | `{}` | Generate a puzzle with a unique solution and return its clue count. |

The solver returns one solution and does not currently report whether an entered puzzle has more than one. Input shape and values are checked by the API; duplicate clues are rejected by the solver.

## Project structure

```text
app/
  api/routes.py         FastAPI endpoints and request validation
  core/board.py         Board validation and candidate calculation
  core/deductions.py    Single-candidate and single-position rules
  core/solver.py        Backtracking solver and explanation steps
  core/verifier.py      Solution verification
  core/generator.py     Puzzle generation and uniqueness checking
  main.py               FastAPI application
frontend/               HTML, CSS and JavaScript
tests/                  Solver, verifier and API tests
pyproject.toml          Dependencies and project metadata
uv.lock                 Locked dependency versions
```

## Tests

```powershell
uv run python -m unittest discover -s tests -v
```

The tests cover candidate calculation, solving and backtracking, invalid and unsolvable puzzles, verification, API requests, and generated-puzzle uniqueness.

## Current limitations and possible next steps

- Puzzles are held in the browser's current page and are lost on refresh. MongoDB persistence was discussed but is **not implemented**.
- Generation uses shuffled variations of a base grid; it does not sample all completed Sudoku grids uniformly or provide difficulty ratings.
- The notebook lists the search history; it does not yet animate the board step by step.
- Potential extensions include saving puzzles and solve histories, measuring search effort across puzzle sets, and experimenting with additional deduction rules.


## Development

This project was developed with assistance from OpenAI's GPT-based Codex assistant. The design grew from a discussion about cryptography, Sudoku, and P versus NP; the assistant helped write the application, tests, and documentation.

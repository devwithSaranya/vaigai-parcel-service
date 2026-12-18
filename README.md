# Vaigai Parcel Service (VPS) CLI

A Python command-line tool for managing parcel bookings, calculating charges, finding shortest van routes using Dijkstra's algorithm, and generating monthly customer bills. Built using only the Python standard library and `pytest`.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## CLI Commands

| Command | What it does | Exit Codes |
| :--- | :--- | :--- |
| `python vps.py summary <bookings.csv>` | Prints valid count, rejected count, total charge, and breakdown by service. | `0` (success), `1` (file not found) |
| `python vps.py export <bookings.csv> <output.json>` | Exports valid bookings and rejected row reasons to a JSON file. | `0` (success), `1` (file not found) |
| `python vps.py route <from> <to> [--roads <file>]` | Finds the shortest van route between two towns (defaults to `data/roads.csv`). | `0` (success / no route), `1` (unknown town / file not found) |

## Running Tests & Benchmark

```bash
python -m pytest -v
python bench.py
```

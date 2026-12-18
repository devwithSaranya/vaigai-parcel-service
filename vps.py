"""Command-line tool for Vaigai Parcel Service."""

import argparse
import csv
import json
import os
import sys
from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


def load_bookings(path):
    """Load bookings CSV safely, returning (hub, rejected_list)."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1:
                continue
            if not row or all(not cell.strip() for cell in row):
                continue

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append({"line": line_no, "reason": f"Expected 5 columns, got {len(cleaned)}"})
                continue

            parcel_id, sender, destination, weight_str, service = cleaned
            try:
                weight = float(weight_str)
            except ValueError:
                rejected.append({"line": line_no, "reason": f"Invalid weight: {weight_str!r}"})
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight, service)
                hub.add(parcel)
            except ValueError as err:
                rejected.append({"line": line_no, "reason": str(err)})

    return hub, rejected


def load_roads(path):
    """Load roads CSV and return an undirected graph dict."""
    rows = []
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1 or not row:
                continue
            rows.append((row[0].strip(), row[1].strip(), int(row[2].strip())))
    return build_graph(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_sum = subparsers.add_parser("summary", help="Print booking summary")
    p_sum.add_argument("bookings", help="Path to bookings CSV")

    p_exp = subparsers.add_parser("export", help="Export valid bookings to JSON")
    p_exp.add_argument("bookings", help="Path to bookings CSV")
    p_exp.add_argument("output", help="Path to output JSON")

    p_route = subparsers.add_parser("route", help="Find shortest route between towns")
    p_route.add_argument("start", help="Start town")
    p_route.add_argument("end", help="Destination town")
    p_route.add_argument("--roads", default="data/roads.csv", help="Path to roads CSV")

    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            hub, rejected = load_bookings(args.bookings)
            by_service = {}
            for p in hub:
                by_service[p.service] = by_service.get(p.service, 0) + 1
            service_str = ", ".join(f"{k}={by_service[k]}" for k in sorted(by_service))
            print(f"Valid bookings: {len(hub)}")
            print(f"Rejected rows: {len(rejected)}")
            print(f"Total charge: Rs {hub.total_revenue()}")
            print(f"By service: {service_str}")
            return 0

        elif args.command == "export":
            hub, rejected = load_bookings(args.bookings)
            out_dir = os.path.dirname(args.output)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            payload = {
                "valid_count": len(hub),
                "rejected": rejected,
                "total_charge": hub.total_revenue(),
                "parcels": [p.to_dict() for p in hub],
            }
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            print(f"Wrote {args.output} ({len(hub)} parcels)")
            return 0

        elif args.command == "route":
            graph = load_roads(args.roads)
            km, path = shortest_route(graph, args.start, args.end)
            if km is None:
                print(f"No route from {args.start} to {args.end}")
            else:
                print(f"{' -> '.join(path)} ({km} km)")
            return 0

    except FileNotFoundError as err:
        print(f"Error: file not found: {err.filename}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

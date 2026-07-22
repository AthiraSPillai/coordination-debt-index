#!/usr/bin/env python3
"""Calculate an illustrative CDI from a preprocessed indicator CSV.

This reference implementation deliberately leaves winsorization, stratum
construction, missing-data treatment, and uncertainty estimation to a
pre-registered analysis plan.
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


COMPONENTS = ("V", "R", "O", "P", "D")


def load_scores(path: Path) -> dict[tuple[str, str], dict[str, list[float]]]:
    grouped: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {
            "observation_id",
            "stratum",
            "component",
            "value",
            "stratum_median",
            "stratum_iqr",
            "direction",
            "include",
        }
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        for line_number, row in enumerate(reader, start=2):
            if row["include"].strip() != "1":
                continue
            component = row["component"].strip().upper()
            if component not in COMPONENTS:
                raise ValueError(f"Line {line_number}: unknown component {component!r}")
            value = float(row["value"])
            median = float(row["stratum_median"])
            iqr = float(row["stratum_iqr"])
            direction = int(row["direction"])
            if iqr <= 0:
                raise ValueError(f"Line {line_number}: stratum_iqr must be positive")
            if direction not in (-1, 1):
                raise ValueError(f"Line {line_number}: direction must be -1 or 1")
            z_score = direction * (value - median) / iqr
            key = (row["observation_id"].strip(), row["stratum"].strip())
            grouped[key][component].append(z_score)
    return grouped


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate equal-weight CDI scores")
    parser.add_argument("csv_file", type=Path, help="Indicator CSV using the repository schema")
    args = parser.parse_args()

    grouped = load_scores(args.csv_file)
    if not grouped:
        raise SystemExit("No included observations found")

    for (observation_id, stratum), indicators in sorted(grouped.items()):
        missing = [code for code in COMPONENTS if not indicators.get(code)]
        if missing:
            raise ValueError(
                f"{observation_id}: aggregate withheld; missing components {missing}"
            )
        component_scores = {
            code: sum(indicators[code]) / len(indicators[code]) for code in COMPONENTS
        }
        cdi = sum(component_scores.values()) / len(COMPONENTS)
        vector = " ".join(f"{code}={component_scores[code]:.3f}" for code in COMPONENTS)
        print(f"observation_id={observation_id} stratum={stratum}")
        print(f"{vector} CDI={cdi:.3f} coverage=5/5")


if __name__ == "__main__":
    main()


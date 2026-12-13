"""Load benchmark summaries for figures and tables."""

import csv
from dataclasses import dataclass
from math import isfinite
from pathlib import Path


@dataclass(frozen=True)
class BenchmarkMetric:
    """Summary for one method and metric across repeated evaluations."""

    method: str
    metric: str
    mean: float
    std: float


def load_metrics_csv(path: str | Path) -> list[BenchmarkMetric]:
    """Read UTF-8 CSV with the header ``method,metric,mean,std`` in row order.

    Raise ValueError for malformed data, including duplicate method/metric pairs.
    The sample file contains synthetic five-fold classification summaries.
    """
    records: list[BenchmarkMetric] = []
    seen: set[tuple[str, str]] = set()
    columns = ["method", "metric", "mean", "std"]

    with open(path, encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file, strict=True)
        try:
            header = next(reader, [])
            if [name.strip() for name in header] != columns:
                raise ValueError(f"{path}:1: expected CSV header {','.join(columns)}")

            for row in reader:
                if not row:
                    continue
                location = f"{path}:{reader.line_num}"
                if len(row) != len(columns):
                    raise ValueError(f"{location}: expected {len(columns)} fields")

                method, metric, mean_text, std_text = (value.strip() for value in row)
                if not method or not metric:
                    raise ValueError(f"{location}: method and metric must be nonempty")
                try:
                    mean, std = float(mean_text), float(std_text)
                except ValueError as exc:
                    raise ValueError(f"{location}: mean and std must be numbers") from exc
                if not isfinite(mean) or not isfinite(std) or std < 0:
                    raise ValueError(f"{location}: mean and std must be finite, and std must be nonnegative")

                key = (method, metric)
                if key in seen:
                    raise ValueError(f"{location}: duplicate method and metric pair {key!r}")
                seen.add(key)
                records.append(BenchmarkMetric(method, metric, mean, std))
        except csv.Error as exc:
            raise ValueError(f"{path}:{reader.line_num}: invalid CSV: {exc}") from exc

    if not records:
        raise ValueError(f"{path}: expected at least one data row")
    return records

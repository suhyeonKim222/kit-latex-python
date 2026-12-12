"""Convert CSV data into LaTeX tables that use the booktabs package."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import TemporaryDirectory

from .metrics import BenchmarkMetric, load_metrics_csv

_LATEX_SPECIALS = str.maketrans({
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "<": r"\textless{}",
    ">": r"\textgreater{}",
    "|": r"\textbar{}",
})


def escape_latex(value: str) -> str:
    """Escape literal cell text and render embedded line breaks as spaces."""
    return " ".join(value.splitlines()).translate(_LATEX_SPECIALS)


def _render_table(headers: list[str], rows: list[list[str]], alignment: str) -> str:
    lines = [
        r"\begin{table}",
        r"\centering",
        rf"\begin{{tabular}}{{{alignment}}}",
        r"\toprule",
        " & ".join(map(escape_latex, headers)) + r" \\",
        r"\midrule",
        *(" & ".join(row) + r" \\" for row in rows),
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]
    return "\n".join(lines) + "\n"


def _read_csv(path: str | Path) -> tuple[list[str], list[list[str]]]:
    with open(path, encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file, strict=True)
        try:
            headers = [value.strip() for value in next(reader, [])]
            if not headers or not all(headers) or len(set(headers)) != len(headers):
                raise ValueError(f"{path}: expected unique, nonempty column names")
            rows = []
            for row in reader:
                if not row:
                    continue
                if len(row) != len(headers):
                    raise ValueError(f"{path}:{reader.line_num}: expected {len(headers)} fields")
                rows.append([value.strip() for value in row])
        except csv.Error as exc:
            raise ValueError(f"{path}:{reader.line_num}: invalid CSV: {exc}") from exc

    if not rows:
        raise ValueError(f"{path}: expected at least one data row")
    return headers, rows


def _render_benchmark(path: str | Path, minimize: set[str]) -> str:
    methods: dict[str, dict[str, BenchmarkMetric]] = {}
    means: dict[str, list[float]] = {}
    for record in load_metrics_csv(path):
        methods.setdefault(record.method, {})[record.metric] = record
        means.setdefault(record.metric, []).append(record.mean)

    best = {metric: (min if metric in minimize else max)(values) for metric, values in means.items()}
    _validate_minimize(minimize, set(best))

    rows = []
    for method, metrics in methods.items():
        row = [escape_latex(method)]
        for metric, best_mean in best.items():
            record = metrics.get(metric)
            if record is None:
                row.append("--")
                continue
            cell = rf"{record.mean} \(\pm\) {record.std}"
            row.append(rf"\textbf{{{cell}}}" if record.mean == best_mean else cell)
        rows.append(row)
    return _render_table(["Method", *best], rows, "l" + "r" * len(best))


def _validate_minimize(minimize: set[str], numeric_columns: set[str]) -> None:
    invalid = minimize - numeric_columns
    if invalid:
        raise ValueError(f"unknown or nonnumeric columns to minimize: {', '.join(sorted(invalid))}")


def csv_to_latex(path: str | Path, *, minimize: tuple[str, ...] = ()) -> str:
    """Generate a table, bolding all ties for best in each numeric column.

    Maximize by default. Names in ``minimize`` use the smallest value instead.
    The benchmark schema is pivoted by method and ranked by mean per metric.
    For other inputs, blank cells are ignored when detecting numeric columns.
    """
    headers, rows = _read_csv(path)
    minimize_names = set(minimize)
    if headers == ["method", "metric", "mean", "std"]:
        return _render_benchmark(path, minimize_names)

    numeric_columns = set()
    alignment = []
    rendered = [[escape_latex(cell) for cell in row] for row in rows]
    for index, header in enumerate(headers):
        try:
            values = {i: Decimal(row[index]) for i, row in enumerate(rows) if row[index]}
        except InvalidOperation:
            values = {}
        if not values or not all(value.is_finite() for value in values.values()):
            alignment.append("l")
            continue

        alignment.append("r")
        numeric_columns.add(header)
        best = (min if header in minimize_names else max)(values.values())
        for i, value in values.items():
            if value == best:
                rendered[i][index] = rf"\textbf{{{rendered[i][index]}}}"

    _validate_minimize(minimize_names, numeric_columns)
    return _render_table(headers, rendered, "".join(alignment))


def main(argv: list[str] | None = None) -> int:
    """Run the CSV-to-LaTeX command."""
    parser = argparse.ArgumentParser(description="Export a LaTeX table using booktabs.")
    parser.add_argument("csv", type=Path, help="Input CSV file.")
    parser.add_argument("tex", type=Path, help="Output path ending in .tex.")
    parser.add_argument(
        "--minimize", action="append", default=[], metavar="COLUMN",
        help="Bold the minimum for this column or benchmark metric. Repeat as needed.",
    )
    args = parser.parse_args(argv)
    if args.tex.suffix.lower() != ".tex":
        parser.error("output path must end in .tex")
    try:
        if args.csv.resolve() == args.tex.resolve() or (
            args.tex.exists() and args.csv.samefile(args.tex)
        ):
            raise ValueError("input and output paths must be different")
        snippet = csv_to_latex(args.csv, minimize=tuple(args.minimize))
        with TemporaryDirectory(dir=args.tex.parent) as temporary_dir:
            temporary_tex = Path(temporary_dir) / args.tex.name
            temporary_tex.write_text(snippet, encoding="utf-8")
            temporary_tex.replace(args.tex)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

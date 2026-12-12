"""Export benchmark means and standard deviations as vector PDF figures."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import fill

from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.style import context

from .metrics import BenchmarkMetric, load_metrics_csv
from .styles import get_style


def _plot_metric(metric: str, records: list[BenchmarkMetric]) -> Figure:
    figure = Figure()
    width, height = figure.get_size_inches()
    labels = [fill(record.method, width=24) for record in records]
    label_lines = max(label.count("\n") + 1 for label in labels)
    figure.set_size_inches(width, max(height, 0.75 + 0.28 * len(labels) * label_lines))
    rows = range(len(records))

    axes = figure.subplots()
    axes.errorbar(
        [record.mean for record in records],
        rows,
        xerr=[record.std for record in records],
        fmt="o",
        markersize=4,
        elinewidth=1,
        capsize=2,
    )
    axes.set_yticks(rows, labels)
    axes.set_ylim(len(records) - 0.5, -0.5)
    axes.set_xlabel(fill(f"{metric} (mean ± SD)", width=28))
    axes.set_axisbelow(True)
    axes.grid(axis="x", linewidth=0.4, color="0.85")
    axes.spines[["top", "right"]].set_visible(False)
    return figure


def main(argv: list[str] | None = None) -> int:
    """Run the CSV-to-PDF command."""
    parser = argparse.ArgumentParser(
        description="Export benchmark means with standard deviation error bars to a vector PDF.",
    )
    parser.add_argument("csv", type=Path, help="Input CSV with columns method,metric,mean,std.")
    parser.add_argument("pdf", type=Path, help="Output path ending in .pdf.")
    parser.add_argument(
        "--preset",
        default="ieee-single",
        help="Journal preset: ieee-single (default), ieee-double, nature-single, or nature-double.",
    )
    parser.add_argument("--metric", help="Export this metric only. By default, each metric gets a page.")
    args = parser.parse_args(argv)

    if args.pdf.suffix.lower() != ".pdf":
        parser.error("output path must end in .pdf")
    try:
        if args.csv.resolve() == args.pdf.resolve():
            raise ValueError("input and output paths must be different")
        style = get_style(args.preset)
        metrics: dict[str, list[BenchmarkMetric]] = {}
        for record in load_metrics_csv(args.csv):
            metrics.setdefault(record.metric, []).append(record)
        if args.metric is not None:
            if args.metric not in metrics:
                available = ", ".join(repr(metric) for metric in metrics)
                raise ValueError(f"unknown metric {args.metric!r}. Available metrics: {available}")
            metrics = {args.metric: metrics[args.metric]}

        # Treat CSV labels as literal text and keep the preset's exact page width.
        with context({**style, "text.parse_math": False}):
            with TemporaryDirectory(dir=args.pdf.parent) as temporary_dir:
                temporary_pdf = Path(temporary_dir) / args.pdf.name
                with PdfPages(temporary_pdf) as pdf:
                    for metric, records in metrics.items():
                        pdf.savefig(_plot_metric(metric, records))
                temporary_pdf.replace(args.pdf)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

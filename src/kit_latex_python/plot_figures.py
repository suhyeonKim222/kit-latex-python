"""Export benchmark plots as vector PDF figures."""

import argparse
from collections.abc import Callable
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import fill

from matplotlib.axes import Axes
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.style import context

from .metrics import BenchmarkMetric, load_metrics_csv
from .styles import PRESET_NAMES, get_style


def _plot_horizontal(
    axes: Axes, metric: str, records: list[BenchmarkMetric], *, bars: bool
) -> None:
    rows = range(len(records))
    means = [record.mean for record in records]
    deviations = [record.std for record in records]
    if bars:
        axes.barh(rows, means, xerr=deviations, capsize=2, error_kw={"ecolor": "0.5"})
    else:
        axes.errorbar(rows, means, xerr=deviations, fmt="o", markersize=4, elinewidth=1, capsize=2)
    axes.set_yticks(rows, [fill(record.method, width=24) for record in records])
    axes.set_ylim(len(records) - 0.5, -0.5)
    axes.set_xlabel(fill(f"{metric} (mean ± SD)", width=28))
    _set_grid(axes, "x")


def _plot_line(axes: Axes, metric: str, records: list[BenchmarkMetric]) -> None:
    positions = range(len(records))
    axes.errorbar(
        positions,
        [record.mean for record in records],
        yerr=[record.std for record in records],
        fmt="o-",
        markersize=4,
        capsize=2,
    )
    axes.set_xticks(positions, [fill(record.method, width=18) for record in records], rotation=45, ha="right")
    axes.set_ylabel(fill(f"{metric} (mean ± SD)", width=28))
    _set_grid(axes, "y")


def _set_grid(axes: Axes, axis: str) -> None:
    axes.set_axisbelow(True)
    axes.grid(axis=axis, linewidth=0.4)
    axes.spines[["top", "right"]].set_visible(False)


def _plot_heatmap(axes: Axes, metrics: dict[str, list[BenchmarkMetric]]) -> None:
    means = {(record.method, metric): record.mean for metric, records in metrics.items() for record in records}
    methods = list(dict.fromkeys(method for method, _ in means))
    cells = [[means.get((method, metric), float("nan")) for metric in metrics] for method in methods]
    mesh = axes.pcolormesh(cells, cmap="viridis")
    axes.set_xticks([index + 0.5 for index in range(len(metrics))], [fill(metric, width=16) for metric in metrics])
    axes.set_yticks([index + 0.5 for index in range(len(methods))], [fill(method, width=24) for method in methods])
    axes.invert_yaxis()
    axes.set_title("Benchmark means")
    colorbar = axes.figure.colorbar(mesh, ax=axes, label="Mean")
    if colorbar.solids is not None:
        colorbar.solids.set_rasterized(False)


def _pareto_frontier(
    points: list[tuple[float, float]], x_goal: str, y_goal: str
) -> list[tuple[float, float]]:
    x_sign = 1 if x_goal == "max" else -1
    y_sign = 1 if y_goal == "max" else -1
    ordered = sorted(set(points), key=lambda point: (x_sign * point[0], y_sign * point[1]), reverse=True)
    frontier = []
    best_y = float("-inf")
    for x, y in ordered:
        if y_sign * y > best_y:
            frontier.append((x, y))
            best_y = y_sign * y
    return frontier


def _plot_scatter_pareto(
    axes: Axes, x_metric: str, y_metric: str, paired: dict[str, tuple[float, float]], x_goal: str, y_goal: str
) -> None:
    points = list(paired.values())
    point_x, point_y = zip(*points)
    front_x, front_y = zip(*_pareto_frontier(points, x_goal, y_goal))
    axes.scatter(point_x, point_y, s=12)
    axes.plot(front_x, front_y, "o--", linewidth=1, markersize=4, label="Pareto frontier")
    for method, (x, y) in paired.items():
        axes.annotate(method, (x, y), xytext=(3, 3), textcoords="offset points", fontsize="x-small")
    axes.set_xlabel(fill(f"{x_metric} (mean)", width=28))
    axes.set_ylabel(fill(f"{y_metric} (mean)", width=28))
    axes.legend()
    _set_grid(axes, "both")


_METRIC_PLOTS = {
    "errorbar": partial(_plot_horizontal, bars=False),
    "line": _plot_line,
    "bar_error": partial(_plot_horizontal, bars=True),
}
_PLOT_TYPES = (*_METRIC_PLOTS, "heatmap", "scatter_pareto")


def _panel_height(labels: list[str]) -> float:
    label_lines = max(fill(label, width=24).count("\n") + 1 for label in labels)
    return 0.75 + 0.28 * len(labels) * label_lines


def _build_panels(
    args: argparse.Namespace, metrics: dict[str, list[BenchmarkMetric]]
) -> list[tuple[Callable[[Axes], None], float]]:
    panels = []
    for plot_type in args.plot_type or ["errorbar"]:
        if plot_type == "heatmap":
            methods = list(dict.fromkeys(record.method for records in metrics.values() for record in records))
            panels.append((partial(_plot_heatmap, metrics=metrics), _panel_height(methods)))
        elif plot_type == "scatter_pareto":
            if args.x_metric not in metrics or args.y_metric not in metrics or args.x_metric == args.y_metric:
                available = ", ".join(repr(metric) for metric in metrics)
                raise ValueError(f"scatter_pareto requires distinct --x-metric and --y-metric from: {available}")
            y_means = {record.method: record.mean for record in metrics[args.y_metric]}
            paired = {
                record.method: (record.mean, y_means[record.method])
                for record in metrics[args.x_metric]
                if record.method in y_means
            }
            if not paired:
                raise ValueError("scatter_pareto requires at least one method with both metrics")
            draw = partial(
                _plot_scatter_pareto,
                x_metric=args.x_metric, y_metric=args.y_metric, paired=paired,
                x_goal=args.x_goal, y_goal=args.y_goal,
            )
            panels.append((draw, 1.8))
        else:
            for metric, records in metrics.items():
                draw = partial(_METRIC_PLOTS[plot_type], metric=metric, records=records)
                height = 1.8 if plot_type == "line" else _panel_height([record.method for record in records])
                panels.append((draw, height))
    return panels


def _plot_page(panels: list[tuple[Callable[[Axes], None], float]], columns: int) -> Figure:
    figure = Figure()
    width, height = figure.get_size_inches()
    columns = min(columns, len(panels))
    rows = [panels[start:start + columns] for start in range(0, len(panels), columns)]
    row_heights = [max(height / columns, *(minimum for _, minimum in row)) for row in rows]
    figure.set_size_inches(width, sum(row_heights))
    axes = figure.subplots(len(rows), columns, squeeze=False, gridspec_kw={"height_ratios": row_heights})
    for axis, (draw, _) in zip(axes.flat, panels):
        draw(axis)
    for axis in axes.flat[len(panels):]:
        axis.remove()
    return figure


def main(argv: list[str] | None = None) -> int:
    """Run the CSV-to-PDF command."""
    parser = argparse.ArgumentParser(
        description="Export benchmark plots to a vector PDF.",
    )
    parser.add_argument("csv", type=Path, help="Input CSV with columns method,metric,mean,std.")
    parser.add_argument("pdf", type=Path, help="Output path ending in .pdf.")
    parser.add_argument(
        "--preset",
        default="ieee-single",
        choices=PRESET_NAMES,
        help="Journal, slide, or poster style (default: ieee-single).",
    )
    parser.add_argument("--metric", help="Limit the input to this metric.")
    parser.add_argument(
        "--plot-type", choices=_PLOT_TYPES, action="append",
        help="Repeat to combine types. Line plots follow CSV order. Heatmaps show raw means and leave missing cells blank. "
             "Default: errorbar.",
    )
    parser.add_argument("--columns", type=int, help="Place all panels on one page in a grid with this many columns.")
    parser.add_argument("--x-metric", help="Metric for the x-axis of scatter_pareto.")
    parser.add_argument("--y-metric", help="Metric for the y-axis of scatter_pareto.")
    parser.add_argument("--x-goal", choices=("min", "max"), default="max", help="Pareto x-axis objective (default: max).")
    parser.add_argument("--y-goal", choices=("min", "max"), default="max", help="Pareto y-axis objective (default: max).")
    args = parser.parse_args(argv)

    if args.pdf.suffix.lower() != ".pdf":
        parser.error("output path must end in .pdf")
    if args.columns is not None and args.columns < 1:
        parser.error("--columns must be a positive integer")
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
        panels = _build_panels(args, metrics)
        pages = [panels] if args.columns is not None else ([panel] for panel in panels)

        # Treat CSV labels as literal text and keep the preset's exact page width.
        with context({**style, "text.parse_math": False}):
            with TemporaryDirectory(dir=args.pdf.parent) as temporary_dir:
                temporary_pdf = Path(temporary_dir) / args.pdf.name
                with PdfPages(temporary_pdf) as pdf:
                    for page in pages:
                        pdf.savefig(_plot_page(page, args.columns or 1))
                temporary_pdf.replace(args.pdf)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

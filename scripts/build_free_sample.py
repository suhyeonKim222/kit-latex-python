#!/usr/bin/env python3
"""Build Phase 1 Free Sample ZIP bundle and crisp PNG previews for docs/."""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from matplotlib.figure import Figure
from matplotlib.style import context

from kit_latex_python.csv_to_latex import csv_to_latex
from kit_latex_python.metrics import BenchmarkMetric, load_metrics_csv
from kit_latex_python.plot_figures import _plot_horizontal, main as plot_figures_main
from kit_latex_python.styles import get_style

SAMPLE_CSV = REPO_ROOT / "examples" / "sample_metrics.csv"
PAPER_TEMPLATE_DIR = REPO_ROOT / "templates" / "paper"
DIST_ZIP = REPO_ROOT / "dist" / "kit-latex-python-free-sample.zip"
DOCS_DOWNLOAD_ZIP = REPO_ROOT / "docs" / "downloads" / "kit-latex-python-free-sample.zip"
DOCS_ASSETS_DIR = REPO_ROOT / "docs" / "assets"

QUICKSTART_MD = """# STEM Publication Kit — Free Sample ($0)

Turn benchmark CSV files into IEEE/Nature-ready vector PDF figures and LaTeX `booktabs` tables in under 1 minute.

## 1-Minute Setup

```bash
pip install matplotlib
```

### Generate a Vector PDF Figure (IEEE Single-Column)
```bash
PYTHONPATH=src python -m kit_latex_python.plot_figures \\
  examples/sample_metrics.csv \\
  templates/paper/sample-plot.pdf \\
  --preset ieee-single \\
  --metric "Balanced Accuracy"
```

### Generate a LaTeX `booktabs` Table
```bash
PYTHONPATH=src python -m kit_latex_python.csv_to_latex \\
  examples/sample_metrics.csv \\
  > examples/sample_table.tex
```

### Compile in Overleaf
1. Zip `templates/paper/` (or upload `main.tex`, `references.bib`, and `sample-plot.pdf`) to Overleaf.
2. Compile with `pdfLaTeX` — no custom font setup required (`pdf.fonttype = 42` embedded).

---

## Want 10+ Journal Presets, Beamer Slides & Academic CV?
The **Pro Kit ($24 regular / $15 early-bird waitlist)** adds:
- 10+ journal/conference presets (IEEE, Nature, Science, NeurIPS, ICML, Elsevier, Springer, ACS, Beamer, Poster)
- Multi-panel grids, heatmaps, and Pareto frontier scatter plots
- Complete Overleaf templates for **Papers**, **Beamer Slides**, and **Academic CVs**

Join the Pro Kit early-bird waitlist on the landing page to lock in $15 launch pricing.
"""


def render_figure_preview(csv_path: Path, out_png: Path) -> None:
    """Render a crisp 300-DPI PNG preview of two publication-style panels from sample_metrics.csv."""
    records_by_metric: dict[str, list[BenchmarkMetric]] = {}
    for rec in load_metrics_csv(csv_path):
        records_by_metric.setdefault(rec.metric, []).append(rec)

    selected_metrics = list(records_by_metric.keys())[:2]
    style = get_style("ieee-double")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    with context({**style, "text.parse_math": False}):
        fig = Figure(figsize=(7.16, 2.7), dpi=300)
        axes = fig.subplots(1, len(selected_metrics), squeeze=False)[0]
        for idx, metric in enumerate(selected_metrics):
            ax = axes[idx]
            _plot_horizontal(ax, metric, records_by_metric[metric], bars=(idx == 1))
            ax.set_title(f"({chr(97 + idx)}) {metric}", loc="left", fontsize=8.5, fontweight="bold")
        fig.suptitle(
            "Generated directly from examples/sample_metrics.csv (IEEE Double-Column Preset)",
            fontsize=8.5,
            y=0.99,
            color="#20392e",
        )
        fig.tight_layout(rect=(0, 0, 1, 0.94))
        fig.savefig(out_png, dpi=300, facecolor="#fffdf8")


def render_table_preview(csv_path: Path, latex_snippet: str, out_png: Path) -> None:
    """Render a crisp publication-style booktabs table PNG preview from sample_metrics.csv."""
    methods: dict[str, dict[str, BenchmarkMetric]] = {}
    means: dict[str, list[float]] = {}
    for rec in load_metrics_csv(csv_path):
        methods.setdefault(rec.method, {})[rec.metric] = rec
        means.setdefault(rec.metric, []).append(rec.mean)

    metrics = list(means.keys())
    best = {m: max(vals) for m, vals in means.items()}

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig = Figure(figsize=(7.16, 3.0), dpi=300)
    ax = fig.add_subplot(111)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Title caption
    ax.text(
        0.02,
        0.93,
        "Table 1: Benchmark comparison generated via csv_to_latex.py (booktabs + auto-bolding)",
        fontsize=8.5,
        fontfamily="serif",
        fontweight="bold",
        color="#202923",
        va="top",
    )

    col_x = [0.02, 0.44, 0.69, 0.96]
    headers = ["Method", *metrics]

    # Toprule
    ax.plot([0.02, 0.98], [0.81, 0.81], color="#202923", linewidth=1.4)
    for i, header in enumerate(headers):
        ax.text(
            col_x[i],
            0.74,
            header,
            fontsize=8.2,
            fontfamily="serif",
            fontweight="bold",
            color="#202923",
            ha="left" if i == 0 else "right",
            va="center",
        )
    # Midrule
    ax.plot([0.02, 0.98], [0.68, 0.68], color="#202923", linewidth=0.8)

    y_pos = 0.59
    row_step = 0.095
    for method, rec_map in methods.items():
        ax.text(0.02, y_pos, method, fontsize=8.0, fontfamily="serif", color="#202923", ha="left", va="center")
        for idx, m in enumerate(metrics, start=1):
            rec = rec_map[m]
            is_best = rec.mean == best[m]
            cell = f"{rec.mean:.3f} ± {rec.std:.3f}"
            ax.text(
                col_x[idx],
                y_pos,
                cell,
                fontsize=8.0,
                fontfamily="serif",
                fontweight="bold" if is_best else "normal",
                color="#20392e" if is_best else "#202923",
                ha="right",
                va="center",
            )
        y_pos -= row_step

    # Bottomrule
    bottom_y = y_pos + 0.04
    ax.plot([0.02, 0.98], [bottom_y, bottom_y], color="#202923", linewidth=1.4)

    # Compact footer badge showing exact LaTeX command
    snippet_first_line = next((ln for ln in latex_snippet.splitlines() if r"\textbf" in ln), r"\toprule ... \bottomrule")
    ax.text(
        0.02,
        0.05,
        f"LaTeX output: {snippet_first_line[:92]}",
        fontsize=6.5,
        fontfamily="monospace",
        color="#4e5b51",
        va="bottom",
    )

    fig.tight_layout(pad=0.3)
    fig.savefig(out_png, dpi=300, facecolor="#fffdf8")


def build_free_sample(
    dist_zip: Path = DIST_ZIP,
    docs_zip: Path = DOCS_DOWNLOAD_ZIP,
    assets_dir: Path = DOCS_ASSETS_DIR,
) -> dict[str, Path]:
    """Generate sample artifacts, PNG previews, and the Phase 1 Free Sample ZIP."""
    with tempfile.TemporaryDirectory(prefix="kit_free_sample_") as tmp_dir:
        tmp_root = Path(tmp_dir)
        sample_pdf = tmp_root / "sample_figure_ieee.pdf"
        sample_tex = tmp_root / "sample_table.tex"

        # 1. Generate real sample outputs from examples/sample_metrics.csv
        rc = plot_figures_main(
            [
                str(SAMPLE_CSV),
                str(sample_pdf),
                "--preset",
                "ieee-single",
                "--metric",
                "Balanced Accuracy",
            ]
        )
        if rc != 0 or not sample_pdf.exists():
            raise RuntimeError("plot_figures failed to generate sample_figure_ieee.pdf")

        latex_table = csv_to_latex(SAMPLE_CSV)
        sample_tex.write_text(latex_table, encoding="utf-8")

        # 2. Render crisp PNG previews for docs/assets/
        preview_fig = assets_dir / "preview_figure.png"
        preview_tbl = assets_dir / "preview_table.png"
        render_figure_preview(SAMPLE_CSV, preview_fig)
        render_table_preview(SAMPLE_CSV, latex_table, preview_tbl)

        # 3. Package clean Phase 1 Free Sample ZIP
        dist_zip.parent.mkdir(parents=True, exist_ok=True)
        bundle_prefix = "kit-latex-python-free-sample"

        files_to_pack: list[tuple[Path, str]] = [
            (SRC_DIR / "kit_latex_python" / "__init__.py", f"{bundle_prefix}/src/kit_latex_python/__init__.py"),
            (SRC_DIR / "kit_latex_python" / "metrics.py", f"{bundle_prefix}/src/kit_latex_python/metrics.py"),
            (SRC_DIR / "kit_latex_python" / "styles.py", f"{bundle_prefix}/src/kit_latex_python/styles.py"),
            (SRC_DIR / "kit_latex_python" / "plot_figures.py", f"{bundle_prefix}/src/kit_latex_python/plot_figures.py"),
            (SRC_DIR / "kit_latex_python" / "csv_to_latex.py", f"{bundle_prefix}/src/kit_latex_python/csv_to_latex.py"),
            (SAMPLE_CSV, f"{bundle_prefix}/examples/sample_metrics.csv"),
            (sample_pdf, f"{bundle_prefix}/examples/sample_figure_ieee.pdf"),
            (sample_tex, f"{bundle_prefix}/examples/sample_table.tex"),
            (PAPER_TEMPLATE_DIR / "main.tex", f"{bundle_prefix}/templates/paper/main.tex"),
            (PAPER_TEMPLATE_DIR / "references.bib", f"{bundle_prefix}/templates/paper/references.bib"),
            (sample_pdf, f"{bundle_prefix}/templates/paper/sample-plot.pdf"),
        ]

        tmp_zip = dist_zip.with_name(f"{dist_zip.name}.tmp")
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for src_path, arcname in files_to_pack:
                if not src_path.exists():
                    raise FileNotFoundError(f"Required sample file missing: {src_path}")
                zf.write(src_path, arcname=arcname)
            zf.writestr(f"{bundle_prefix}/QUICKSTART.md", QUICKSTART_MD)

        tmp_zip.replace(dist_zip)

        # 4. Copy ZIP into docs/downloads/ for direct GitHub Pages downloads
        docs_zip.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dist_zip, docs_zip)

    print(f"Built free sample ZIP: {dist_zip} ({dist_zip.stat().st_size:,} bytes)")
    print(f"Copied direct download: {docs_zip}")
    print(f"Rendered previews: {preview_fig}, {preview_tbl}")
    return {
        "dist_zip": dist_zip,
        "docs_zip": docs_zip,
        "preview_figure": preview_fig,
        "preview_table": preview_tbl,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Phase 1 Free Sample ZIP and PNG previews.")
    parser.parse_args(argv)
    build_free_sample()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

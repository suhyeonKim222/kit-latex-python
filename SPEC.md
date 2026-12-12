# SPEC.md — `kit-latex-python` Product Specification

## 1. Product Overview
- **Product Name**: STEM Publication LaTeX + Python Automation Kit
- **Target Audience**: STEM researchers, PhD/Master's students, and technical authors writing IEEE, Nature, or NeurIPS-style papers.
- **Pricing & Distribution**:
  - **Phase 1 (Free Lead Magnet — \$0)**: Open-source / free sample bundle on GitHub + GitHub Pages landing page (`docs/index.html`) to capture traffic and email/Gumroad leads.
  - **Phase 2 (Paid Pro Kit — \$24)**: Complete downloadable ZIP package for Gumroad / Lemon Squeezy with zero server/API costs.

## 2. Architecture & Deliverables

### Phase 1: Free Sample / Lead Magnet (\$0)
1. **Python Project & Sample Dataset**:
   - Clean package layout (`src/kit_latex_python/`) with `pyproject.toml` / `requirements.txt`.
   - Sample experimental CSV dataset (`examples/sample_metrics.csv`) with multi-method benchmarks, mean/std columns, and realistic scientific metrics.
2. **IEEE/Nature Vector PDF Plotter**:
   - `src/kit_latex_python/plot_figures.py`: Reads CSV, applies publication-grade matplotlib presets (exact column widths: IEEE 3.5 in single-col / 7.16 in double-col; Nature 89 mm / 183 mm, colorblind-safe Okabe-Ito palette, 300+ DPI, TrueType font embedding `pdf.fonttype = 42`), and exports crisp vector `.pdf` figures.
3. **CSV-to-LaTeX `booktabs` Table Generator**:
   - `src/kit_latex_python/csv_to_latex.py`: Converts CSV files into clean `\begin{table}...\end{table}` snippets using `booktabs` (`\toprule`, `\midrule`, `\bottomrule`), bolding best-per-column values automatically, and escaping LaTeX special characters.
4. **Overleaf-Ready Paper Template**:
   - `templates/paper/main.tex` + `references.bib`: Clean, minimal two-column IEEE/academic starter template that compiles out-of-the-box on Overleaf and includes the generated figure and table.
5. **GitHub Pages Landing Page**:
   - `docs/index.html`: Zero-dependency responsive landing page showcasing before/after figure quality, Free Sample download CTA, and \$24 Pro Kit value proposition.

### Phase 2: Paid Pro Kit (\$24)
6. **10–12 Journal Figure Presets**:
   - Extended style registry (`styles.py` / presets): IEEE single/double, Nature, Science, NeurIPS, ICML, Elsevier, Springer, ACS, plus dark-mode slide variants and multi-panel subplot helpers (`line`, `bar_error`, `heatmap`, `scatter_pareto`).
7. **3 Complete LaTeX Templates**:
   - `templates/paper/` (Academic Article)
   - `templates/beamer/` (Conference Presentation Slides)
   - `templates/cv/` (Academic CV)
8. **Automated ZIP Release Packager**:
   - `scripts/build_release.py`: Builds clean, reproducible `dist/kit-latex-python-free-vX.Y.Z.zip` and `dist/kit-latex-python-pro-vX.Y.Z.zip` archives excluding `.git`, tests, and build junk.
9. **Comprehensive Documentation & Verification**:
   - Detailed `README.md` + `FAQ.md` (Overleaf import, font troubleshooting, customization).
   - Full `pytest` suite covering CSV parsing, LaTeX escaping, figure export, style presets, and ZIP packager integrity.

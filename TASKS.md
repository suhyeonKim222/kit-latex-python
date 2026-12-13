# TASKS.md — Autonomous Task Queue (`kit-latex-python`)

Work through unchecked tasks (`- [ ] ...`) strictly ONE per invocation. Update `TASKS.md` and `STATE.md`, verify, and commit on `auto/agent-work`.

## Phase 1: Free Sample / Lead Magnet ($0)
- [x] Initialize Python project skeleton (`pyproject.toml`, `requirements.txt`, `src/kit_latex_python/__init__.py`, `tests/`) and verify imports
- [x] Create realistic benchmark dataset `examples/sample_metrics.csv` and a small CSV loader helper with input validation
- [x] Implement IEEE/Nature matplotlib style preset module (`src/kit_latex_python/styles.py`) with Okabe-Ito palette and `pdf.fonttype=42`
- [x] Implement vector PDF figure generator CLI (`src/kit_latex_python/plot_figures.py`) producing publication-ready `.pdf` plots from CSV
- [x] Implement CSV-to-LaTeX `booktabs` table generator (`src/kit_latex_python/csv_to_latex.py`) with special-character escaping and best-value bolding
- [x] Create Overleaf-ready academic paper template (`templates/paper/main.tex` and `templates/paper/references.bib`) embedding the sample plot and table
- [x] Create responsive zero-dependency GitHub Pages landing page (`docs/index.html`) for the Free Sample and $24 Pro Kit
- [x] Automate Phase 1 Free Sample packaging, PNG preview rendering (`scripts/build_free_sample.py`), GitHub Pages/Release workflows, and 7-day demand validation tracker (`scripts/check_validation.py`)

## Phase 2: Paid Pro Kit ($24) & Packaging
- [x] Expand `styles.py` and `plot_figures.py` to 10+ journal figure presets (IEEE, Nature, Science, NeurIPS, ICML, Elsevier, Springer, ACS, Beamer, Poster) and multi-panel plot types
- [x] Create Overleaf-ready Beamer conference presentation template (`templates/beamer/slides.tex`) and Academic CV template (`templates/cv/cv.tex`)
- [ ] Implement automated ZIP packager (`scripts/build_release.py`) generating clean Free Sample and Pro Kit `.zip` bundles under `dist/`
- [ ] Add comprehensive `pytest` unit test suite (`tests/`) covering styles, figure PDF generation, LaTeX table escaping/bolding, and release ZIP integrity
- [ ] Write polished `README.md` and `FAQ.md` with quickstart commands, Overleaf instructions, and Gumroad/Lemon Squeezy packaging checklist

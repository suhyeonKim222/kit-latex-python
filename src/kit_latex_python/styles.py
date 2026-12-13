"""Matplotlib presets for papers, slides, and posters."""

from cycler import cycler


OKABE_ITO = (
    "#0072B2",  # Blue
    "#E69F00",  # Orange
    "#009E73",  # Bluish green
    "#D55E00",  # Vermilion
    "#56B4E9",  # Sky blue
    "#CC79A7",  # Reddish purple
    "#F0E442",  # Yellow
    "#000000",  # Black
)

# Width in inches, base font size in points.
_PRESETS = {
    "ieee-single": (3.5, 8),
    "ieee-double": (7.16, 8),
    "nature-single": (89 / 25.4, 8),
    "nature-double": (183 / 25.4, 8),
    "science": (5.75, 8),
    "neurips": (5.5, 9),
    "icml": (6.75, 9),
    "elsevier": (190 / 25.4, 8),
    "springer": (174 / 25.4, 8),
    "acs": (7.0, 8),
    "beamer": (4.75, 11),
    "beamer-dark": (4.75, 11),
    "poster": (12.0, 20),
}
PRESET_NAMES = tuple(_PRESETS)


def get_style(preset: str) -> dict[str, object]:
    """Return settings for use with ``matplotlib.style.context(get_style(preset))``.

    Presets in ``PRESET_NAMES`` set a default width and typography. Callers
    may override the default height when creating a figure.
    """
    try:
        width, font_size = _PRESETS[preset]
    except KeyError:
        choices = ", ".join(PRESET_NAMES)
        raise ValueError(f"Unknown style preset {preset!r}. Choose from {choices}.") from None

    dark = preset == "beamer-dark"
    background = "#171B26" if dark else "white"
    foreground = "#F2F4F8" if dark else "black"
    palette = OKABE_ITO[1:-1] + (OKABE_ITO[0], foreground) if dark else OKABE_ITO
    return {
        "figure.figsize": (width, width * 0.62),
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": None,
        "figure.constrained_layout.use": True,
        "pdf.fonttype": 42,
        "pdf.use14corefonts": False,
        "text.usetex": False,
        "font.family": "DejaVu Sans",
        "font.size": font_size,
        "axes.labelsize": font_size,
        "axes.titlesize": font_size,
        "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1,
        "legend.fontsize": font_size - 1,
        "figure.facecolor": background,
        "savefig.facecolor": "auto",
        "axes.facecolor": background,
        "axes.edgecolor": foreground,
        "axes.labelcolor": foreground,
        "text.color": foreground,
        "xtick.color": foreground,
        "ytick.color": foreground,
        "grid.color": "#545C70" if dark else "0.85",
        "axes.prop_cycle": cycler(color=palette),
    }

"""Matplotlib style presets for single- and double-column paper figures."""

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

_COLUMN_WIDTHS_INCHES = {
    "ieee-single": 3.5,
    "ieee-double": 7.16,
    "nature-single": 89 / 25.4,
    "nature-double": 183 / 25.4,
}


def get_style(preset: str) -> dict[str, object]:
    """Return settings for use with ``matplotlib.style.context(get_style(preset))``.

    Presets are ``ieee-single``, ``ieee-double``, ``nature-single``, and
    ``nature-double``. Figure widths are fixed by the preset. Callers may
    override the default height when creating a figure.
    """
    try:
        width = _COLUMN_WIDTHS_INCHES[preset]
    except KeyError:
        choices = ", ".join(_COLUMN_WIDTHS_INCHES)
        raise ValueError(f"Unknown style preset {preset!r}. Choose from {choices}.") from None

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
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.prop_cycle": cycler(color=OKABE_ITO),
    }

"""Colours shared by the screen and the exported figures."""

SURFACE = "#FFFFFF"
TEXT = "#23282D"
TEXT_MUTED = "#5F6871"
LINE = "#D9DDE1"
LINE_STRONG = "#AEB5BC"
WARNING = "#B26A00"

FONTS = ("Segoe UI", "Inter")

# Chart lines from the inside of the body outwards: one hue, dark to light.
LAYER_COLOURS = ("#143642", "#2C5F73", "#4A7F93", "#6FA0B2")

SEQUENTIAL = "inferno"
DIVERGING = ((0.0, "#2166AC"), (0.25, "#7FAACF"), (0.5, "#E3E4E6"), (0.75, "#DB8A78"), (1.0, "#B2182B"))
TEMPERATURE_RANGE = (20.0, 40.0)  # °C, fixed by default
DIFFERENCE_LIMIT = 5.0            # °C either side of zero


def prefers_white_text(red, green, blue):
    """Whether white reads better than dark text on a colour (channels 0-1)."""
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * linear(red) + 0.7152 * linear(green) + 0.0722 * linear(blue) < 0.2

import json
import math

from datasette import hookimpl
from markupsafe import Markup

WIDTH = 200
HEIGHT = 25
PADDING = 2


@hookimpl
def render_cell(value):
    if not isinstance(value, str):
        return None
    try:
        data = json.loads(value)
    except ValueError:
        return None
    if not isinstance(data, list) or not data:
        return None
    # bool is a subclass of int, but [true, false] is not a list of numbers
    if not all(
        isinstance(item, (int, float)) and not isinstance(item, bool) for item in data
    ):
        return None
    try:
        numbers = [float(item) for item in data]
    except OverflowError:
        return None
    # Python's json module accepts NaN and Infinity, which can't be plotted
    if not all(math.isfinite(number) for number in numbers):
        return None
    return sparkline_svg(numbers)


def sparkline_svg(numbers):
    if len(numbers) == 1:
        # Draw a single value as a flat line
        numbers = numbers * 2
    low = min(numbers)
    spread = max(numbers) - low
    x_step = (WIDTH - 2 * PADDING) / (len(numbers) - 1)
    points = []
    for i, number in enumerate(numbers):
        # SVG y coordinates increase downwards; flat data is centered
        fraction = (number - low) / spread if spread else 0.5
        x = PADDING + i * x_step
        y = HEIGHT - PADDING - fraction * (HEIGHT - 2 * PADDING)
        points.append(f"{x:.1f},{y:.1f}")
    return Markup(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Sparkline">'
        f'<polyline points="{" ".join(points)}" fill="none" stroke="steelblue" '
        'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    )

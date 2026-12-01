"""Reusable manim components for mathematical explanations.

These are rendering primitives only — they contain no mathematical content
of their own. The learner owns the mathematical animation logic of each
production scene; components exist so that logic is short and readable.
"""
from manim import Axes, Line, Rectangle, VGroup, WHITE


def styled_axes(x_range, y_range, x_length=9, y_length=5, **kwargs):
    """Axes with the studio's default sizing and quiet numbering."""
    return Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=x_length,
        y_length=y_length,
        axis_config={"include_numbers": False, "color": WHITE},
        **kwargs,
    )


def trace_curve(axes, times, values, color="#4fc3f7"):
    """A measured-data curve through (time, value) samples."""
    points = [axes.coords_to_point(t, v) for t, v in zip(times, values)]
    curve = VGroup()
    segments = VGroup()
    for start, end in zip(points, points[1:]):
        segments.add(Line(start, end, color=color, stroke_width=2))
    curve.add(segments)
    return curve


def rectangle_bars(axes, left_edges, heights, widths, fill="#f0a35e", opacity=0.7):
    """Riemann-style rectangles anchored at the x-axis."""
    bars = VGroup()
    for left, height, width in zip(left_edges, heights, widths):
        unit_x = axes.coords_to_point(1, 0)[0] - axes.coords_to_point(0, 0)[0]
        unit_y = axes.coords_to_point(0, 1)[1] - axes.coords_to_point(0, 0)[1]
        rect = Rectangle(
            width=abs(width * unit_x),
            height=max(abs(height * unit_y), 1e-6),
            fill_color=fill,
            fill_opacity=opacity,
            stroke_width=1,
        )
        # Center at (left + width / 2, height / 2): base sits on the axis.
        rect.move_to(axes.coords_to_point(left + width / 2, height / 2))
        bars.add(rect)
    return bars


def walk_polyline(axes, series, color="#8ce99a"):
    """Step-style polyline for a sequence indexed by round number."""
    return trace_curve(axes, list(range(len(series))), series, color=color)

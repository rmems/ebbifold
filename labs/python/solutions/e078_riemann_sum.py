from collections.abc import Callable, Iterable


def sigma_sum(terms: Iterable[float]) -> float:
    return sum(terms)


def evaluate_function(function: Callable[[float], float], x: float) -> float:
    return function(x)


def partition_width(a: float, b: float, n: int) -> float:
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    return (b - a) / n


def partition_points(a: float, b: float, n: int) -> tuple[float, ...]:
    width = partition_width(a, b, n)
    return tuple(a + i * width for i in range(n)) + (b,)


def sample_point(
    a: float, b: float, n: int, index: int, method: str
) -> float:
    width = partition_width(a, b, n)
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < n:
        raise IndexError("index must identify a subinterval")
    left = a + index * width
    right = b if index == n - 1 else a + (index + 1) * width
    if method == "left":
        return left
    if method == "right":
        return right
    if method == "midpoint":
        return (left + right) / 2
    raise ValueError("method must be 'left', 'right', or 'midpoint'")


def rectangle_area(
    function: Callable[[float], float],
    left: float,
    right: float,
    sample: float,
) -> float:
    return evaluate_function(function, sample) * (right - left)


def riemann_sum(
    function: Callable[[float], float],
    a: float,
    b: float,
    n: int,
    method: str,
) -> float:
    points = partition_points(a, b, n)
    return sigma_sum(
        rectangle_area(
            function,
            points[i],
            points[i + 1],
            sample_point(a, b, n, i, method),
        )
        for i in range(n)
    )

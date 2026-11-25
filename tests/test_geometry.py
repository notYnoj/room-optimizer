"""Tests for spaceopt/core/geometry.py (Rect).

Run from the extension folder:
    C:\\isaacsim\\python.bat -m pytest tests -p no:anyio
"""
import pytest

from spaceopt.core.geometry import Rect

UNIT = Rect(0, 0, 1, 1)

#tests made by claude <3

# ---------------------------------------------------------------- construction
def test_valid_rect_stores_corners():
    r = Rect(0.5, 1, 2, 3)
    assert (r.x0, r.y0, r.x1, r.y1) == (0.5, 1, 2, 3)


def test_zero_size_rect_is_allowed():
    Rect(1, 1, 1, 1)  # a point is a valid (degenerate) rectangle


@pytest.mark.parametrize("corners", [(2, 0, 1, 1), (0, 2, 1, 1)])
def test_backwards_rect_raises(corners):
    with pytest.raises(ValueError):
        Rect(*corners)


def test_equality():
    assert Rect(0, 0, 1, 1) == Rect(0, 0, 1, 1)
    assert Rect(0, 0, 1, 1) != Rect(0, 0, 1, 2)
    assert (UNIT == 5) is False      # comparing with a non-Rect doesn't crash


# ---------------------------------------------------------------- size
def test_width_depth_area():
    r = Rect(1, 2, 4, 3)
    assert r.getWidth() == pytest.approx(3)
    assert r.getDepth() == pytest.approx(1)
    assert r.getArea() == pytest.approx(3)


# ---------------------------------------------------------------- overlaps
@pytest.mark.parametrize("other, expected, why", [
    (Rect(0.5, 0.5, 2, 2), True,  "clearly overlapping"),
    (Rect(0.2, 0.2, 0.8, 0.8), True, "fully inside"),
    (Rect(-1, -1, 2, 2), True,  "fully covering"),
    (Rect(2, 0, 3, 1), False, "clearly apart (right)"),
    (Rect(0, -3, 1, -2), False, "clearly apart (below)"),
    (Rect(1, 0, 2, 1), False, "touching on the right edge"),
    (Rect(0, 1, 1, 2), False, "touching on the top edge"),
    (Rect(-1, 0, 0, 1), False, "touching on the left edge"),
    (Rect(1, 1, 2, 2), False, "touching only at a corner"),
    (Rect(0.99, 0, 2, 1), True, "overlapping by 1 cm"),
])
def test_overlaps(other, expected, why):
    assert UNIT.overlaps(other) is expected, why
    assert other.overlaps(UNIT) is expected, why + " (other direction)"


@pytest.mark.parametrize("other, gap, expected, why", [
    (Rect(1.01, 0, 2, 1), 0.02, True,  "1 cm apart, need 2 cm -> too close"),
    (Rect(1.03, 0, 2, 1), 0.02, False, "3 cm apart, need 2 cm -> fine"),
    (Rect(1.02, 0, 2, 1), 0.02, False, "exactly 2 cm apart -> fine"),
    (Rect(0, 1.01, 1, 2), 0.02, True,  "1 cm apart vertically"),
    (Rect(-1, 0, -0.01, 1), 0.02, True, "1 cm apart on the left"),
    (Rect(0, -1, 1, -0.01), 0.02, True, "1 cm apart below"),
    (Rect(1, 0, 2, 1), 0.02, True,   "touching, with a gap required"),
])
def test_overlaps_with_gap(other, gap, expected, why):
    assert UNIT.overlaps(other, gap=gap) is expected, why
    assert other.overlaps(UNIT, gap=gap) is expected, why + " (other direction)"


def test_overlaps_float_noise_counts_as_touching():
    a = Rect(0, 0, 0.1 + 0.2, 1)   # x1 = 0.30000000000000004
    b = Rect(0.3, 0, 1, 1)
    assert not a.overlaps(b)
    assert not b.overlaps(a)


# ---------------------------------------------------------------- inside
ROOM = Rect(0, 0, 3, 4)


@pytest.mark.parametrize("r, expected, why", [
    (Rect(1, 1, 2, 2), True,  "clearly inside"),
    (Rect(0, 0, 1, 1), True,  "flush in a corner"),
    (Rect(2, 3, 3, 4), True,  "flush in the opposite corner"),
    (Rect(0, 0, 3, 4), True,  "exactly the same rectangle"),
    (Rect(2.5, 1, 3.5, 2), False, "sticking out on the right"),
    (Rect(1, -0.1, 2, 1), False, "sticking out below"),
    (Rect(-1, -1, 4, 5), False, "bigger than the room"),
    (Rect(5, 5, 6, 6), False, "completely outside"),
])
def test_inside(r, expected, why):
    assert r.inside(ROOM) is expected, why


def test_inside_is_not_symmetric():
    small = Rect(1, 1, 2, 2)
    assert small.inside(ROOM)
    assert not ROOM.inside(small)


def test_inside_float_noise_counts_as_flush():
    assert Rect(0, 0, 0.1 + 0.2, 1).inside(Rect(0, 0, 0.3, 1))


# ---------------------------------------------------------------- grow
def test_grow_moves_every_side():
    g = UNIT.grow(0.1)
    assert (g.x0, g.y0, g.x1, g.y1) == pytest.approx((-0.1, -0.1, 1.1, 1.1))


def test_shrink_with_negative_grow():
    s = Rect(0, 0, 2, 2).grow(-0.5)
    assert (s.x0, s.y0, s.x1, s.y1) == pytest.approx((0.5, 0.5, 1.5, 1.5))


def test_grow_returns_new_rect_and_leaves_original_alone():
    r = Rect(0, 0, 1, 1)
    g = r.grow(0.5)
    assert g is not r
    assert r == Rect(0, 0, 1, 1)


def test_shrinking_past_zero_raises():
    with pytest.raises(ValueError):
        Rect(0, 0, 0.1, 0.1).grow(-1)


def test_grown_rect_overlaps_neighbor_it_used_to_touch():
    """This is how the walkway rule will use grow(): touching items become 'blocking'."""
    neighbor = Rect(1, 0, 2, 1)
    assert not UNIT.overlaps(neighbor)
    assert UNIT.grow(0.3).overlaps(neighbor)

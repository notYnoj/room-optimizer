"""Tests for spaceopt/core/model.py (Pose, Item, Layout, Fixture, Zone, Space).

Run from the extension folder:
    C:\\isaacsim\\python.bat -m pytest tests -p no:anyio
"""
import json
from pathlib import Path

import pytest

from spaceopt.core.geometry import Rect
from spaceopt.core.model import Fixture, Item, Layout, Pose, Space, Zone
from spaceopt.core.profile import load_profile

ROOM_JSON = Path(__file__).resolve().parents[1] / "projects" / "example_dorm" / "room.json"


# ---------------------------------------------------------------- example room
# Built straight from room.json so these tests don't depend on the loader (milestone 1, later).
@pytest.fixture(scope="module")
def room():
    with open(ROOM_JSON) as f:
        return json.load(f)


@pytest.fixture
def items(room):
    return {i["name"]: Item(i["name"], i["category"], (i["w"], i["d"], i["h"])) for i in room["items"]}


@pytest.fixture
def layout(room):
    return Layout({i["name"]: Pose(i["x"], i["y"], i["rot"]) for i in room["items"]})


def rect_tuple(r):
    return (r.x0, r.y0, r.x1, r.y1)


# ---------------------------------------------------------------- Pose
def test_pose_stores_values():
    p = Pose(1.5, 2.5, 90)
    assert (p.x, p.y, p.rot) == (1.5, 2.5, 90)


def test_pose_rot_defaults_to_zero():
    assert Pose(1, 2).rot == 0


@pytest.mark.parametrize("rot", [45, -90, 360, 91])
def test_pose_bad_rot_raises(rot):
    with pytest.raises(ValueError):
        Pose(0, 0, rot)


def test_pose_equality():
    assert Pose(1, 2, 90) == Pose(1, 2, 90)
    assert Pose(1, 2, 90) != Pose(1, 2, 180)
    assert Pose(1, 2, 90) != Pose(1, 3, 90)
    assert (Pose(1, 2) == "not a pose") is False   # comparing with a non-Pose doesn't crash


def test_pose_copy_is_equal_but_separate():
    p = Pose(1, 2, 90)
    c = p.copy()
    assert c == p
    assert c is not p
    c.x = 99
    assert p.x == 1


# ---------------------------------------------------------------- Item: labels
def test_item_labels_default_to_empty():
    assert Item("lamp", "lamp", (0.3, 0.3, 1.5)).labels == {}


def test_items_do_not_share_a_labels_dict():
    """The labels=None default must give each Item its own dict."""
    a = Item("a", "lamp", (1, 1, 1))
    b = Item("b", "lamp", (1, 1, 1))
    a.labels["space:massKg"] = 2
    assert b.labels == {}


def test_item_copies_the_labels_it_was_given():
    given = {"space:massKg": 25}
    item = Item("desk", "desk", (1.2, 0.6, 0.75), given)
    given["space:massKg"] = 999
    assert item.labels["space:massKg"] == 25


# ---------------------------------------------------------------- Item: footprint
@pytest.mark.parametrize("rot, expected", [
    (0,   (4.0, 4.5, 6.0, 5.5)),   # 2 wide, 1 deep, centered on (5, 5)
    (180, (4.0, 4.5, 6.0, 5.5)),   # half turn: same rectangle
    (90,  (4.5, 4.0, 5.5, 6.0)),   # quarter turn: width and depth swap
    (270, (4.5, 4.0, 5.5, 6.0)),
])
def test_footprint_by_rotation(rot, expected):
    item = Item("x", "x", (2.0, 1.0, 0.5))
    assert rect_tuple(item.footprint(Pose(5, 5, rot))) == pytest.approx(expected)


def test_footprint_is_centered_on_the_pose():
    r = Item("x", "x", (2.0, 1.0, 0.5)).footprint(Pose(5, 5, 0))
    assert ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2) == pytest.approx((5, 5))


def test_footprint_returns_a_rect():
    assert isinstance(Item("x", "x", (1, 1, 1)).footprint(Pose(0, 0)), Rect)


@pytest.mark.parametrize("name, expected", [
    ("wardrobe", (2.95, 0.10, 3.55, 1.10)),    # rot 90: 1.0 x 0.6 turns into 0.6 x 1.0
    ("desk",     (2.30, 3.55, 3.50, 4.15)),    # rot 180: same size as rot 0
    ("dresser",  (3.05, 1.15, 3.55, 2.05)),
    ("bed",      (0.055, 2.135, 1.045, 4.165)),
])
def test_example_room_footprints(items, layout, name, expected):
    assert rect_tuple(items[name].footprint(layout.poses[name])) == pytest.approx(expected)


def test_example_room_items_are_inside_the_room(items, layout):
    walls = Rect(0, 0, 3.6, 4.2)
    for name, item in items.items():
        assert item.footprint(layout.poses[name]).inside(walls), name


# ---------------------------------------------------------------- Item: front
@pytest.mark.parametrize("rot, expected", [
    (0, (0, 1)),      # front is local +y
    (90, (-1, 0)),    # counter-clockwise quarter turn
    (180, (0, -1)),
    (270, (1, 0)),
])
def test_front_by_rotation(rot, expected):
    assert Item("x", "x", (1, 1, 1)).front(Pose(0, 0, rot)) == pytest.approx(expected)


def test_front_is_exact_for_right_angles():
    """No float noise like -1.2e-16: rules can compare directions with ==."""
    assert Item("x", "x", (1, 1, 1)).front(Pose(0, 0, 180)) == (0, -1)


def test_front_is_a_tuple():
    assert isinstance(Item("x", "x", (1, 1, 1)).front(Pose(0, 0)), tuple)


def test_desk_and_chair_face_each_other(items, layout):
    desk_front = items["desk"].front(layout.poses["desk"])
    chair_front = items["chair"].front(layout.poses["chair"])
    assert desk_front == pytest.approx((0, -1))     # desk on the north wall faces into the room
    assert chair_front == pytest.approx((0, 1))     # chair faces the desk
    # the chair is in front of the desk: moving from the desk along its front reaches the chair
    dy = layout.poses["chair"].y - layout.poses["desk"].y
    assert dy * desk_front[1] > 0


# ---------------------------------------------------------------- Layout
def test_layout_removed_defaults_to_empty_set():
    assert Layout({}).removed == set()


def test_layouts_do_not_share_a_removed_set():
    a = Layout({})
    b = Layout({})
    a.removed.add("lamp")
    assert b.removed == set()


def test_layout_copy_has_the_same_poses(layout):
    c = layout.copy()
    assert c.poses == layout.poses
    assert c.removed == layout.removed


def test_moving_a_copy_leaves_the_original_alone(layout):
    trial = layout.copy()
    trial.poses["chair"].x = 0
    assert layout.poses["chair"].x == pytest.approx(2.90)


def test_replacing_a_pose_in_a_copy_leaves_the_original_alone(layout):
    trial = layout.copy()
    trial.poses["desk"] = Pose(1.0, 3.85, 180)
    assert layout.poses["desk"].x == pytest.approx(2.90)


def test_removing_in_a_copy_leaves_the_original_alone(layout):
    trial = layout.copy()
    trial.removed.add("chair")
    assert "chair" not in layout.removed


def test_layout_copy_makes_new_pose_objects(layout):
    trial = layout.copy()
    for name in layout.poses:
        assert trial.poses[name] is not layout.poses[name], name


def test_layout_copy_is_a_layout(layout):
    assert isinstance(layout.copy(), Layout)


# ---------------------------------------------------------------- Fixture
def test_every_example_fixture_loads(room):
    fixtures = [Fixture(**f) for f in room["fixtures"]]
    assert [f.name for f in fixtures] == ["door", "window", "outlet_1", "outlet_2"]


def test_fixture_stores_values():
    door = Fixture(kind="door", name="door", x=0.6, y=0.0, width=0.9, swing="inLeft")
    assert (door.kind, door.name, door.x, door.y, door.width, door.swing) == ("door", "door", 0.6, 0.0, 0.9, "inLeft")


def test_outlet_has_no_swing():
    outlet = Fixture(kind="outlet", name="outlet_1", x=0.0, y=2.0)
    assert outlet.width is None
    assert outlet.swing is None


def test_bad_fixture_kind_raises():
    with pytest.raises(ValueError):
        Fixture(kind="banana", name="b", x=0, y=0)


@pytest.mark.parametrize("swing", ["in", "left", "sideways"])
def test_bad_swing_raises(swing):
    with pytest.raises(ValueError):
        Fixture(kind="door", name="door", x=0, y=0, width=0.9, swing=swing)


@pytest.mark.parametrize("kind", ["door", "window", "radiator"])
def test_width_is_optional(kind):
    """Width comes from the USD files (measured > Cosmos > typical), not room.json."""
    fixture = Fixture(kind=kind, name=kind, x=0, y=0)
    assert fixture.width is None


# ---------------------------------------------------------------- Zone
def test_zone_from_json_list_becomes_a_rect(room):
    z = room["zones"][0]
    zone = Zone(z["name"], z["kind"], z["rect"])
    assert isinstance(zone.rect, Rect)
    assert zone.rect == Rect(0, 0, 3.6, 4.2)


def test_zone_from_json_with_keyword_unpacking(room):
    zone = Zone(**room["zones"][0])
    assert (zone.name, zone.kind) == ("my_side", "mine")


def test_bad_zone_kind_raises():
    with pytest.raises(ValueError):
        Zone("z", "banana", [0, 0, 1, 1])


def test_backwards_zone_rect_raises():
    with pytest.raises(ValueError):
        Zone("z", "mine", [2, 0, 1, 1])


# ---------------------------------------------------------------- Space
def make_space(walls):
    return Space("test", "dorm_room", walls, fixtures=[], zones=[], items={})


def test_example_room_bounds(room):
    space = make_space(room["walls"])
    assert space.bounds() == Rect(0, 0, 3.6, 4.2)


def test_bounds_of_a_room_away_from_the_origin():
    walls = [[1, 2], [4, 2], [4, 5], [1, 5]]
    assert make_space(walls).bounds() == Rect(1, 2, 4, 5)


def test_bounds_of_an_l_shaped_room():
    walls = [[0, 0], [4, 0], [4, 2], [2, 2], [2, 5], [0, 5]]
    assert make_space(walls).bounds() == Rect(0, 0, 4, 5)


def test_bounds_do_not_depend_on_corner_order():
    walls = [[3.6, 4.2], [0, 0], [0, 4.2], [3.6, 0]]
    assert make_space(walls).bounds() == Rect(0, 0, 3.6, 4.2)


def test_space_stores_its_parts(room):
    fixtures = [Fixture(**f) for f in room["fixtures"]]
    space = Space(room["name"], room["profile"], room["walls"], fixtures, [], {})
    assert space.name == "example_dorm"
    assert space.profile == "dorm_room"
    assert len(space.fixtures) == 4

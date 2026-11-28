# The objects everything works with: Item, Fixture, Zone, Space, Layout.
# Conventions (docs/design.md): meters, z up, item positions are centers,
# rot in 0/90/180/270 counter-clockwise, an item's front is its local +y side.
#
# TODO(milestone 1): Item: size, position, rotation, every label from schema; its floor footprint; its front direction.
# TODO(milestone 1): Fixture, Zone, Space.
# TODO(milestone 1): Layout: items + removed names; a cheap copy (the search makes thousands).

from spaceopt.core import schema
import math
from copy import deepcopy
from spaceopt.core.geometry import Rect, Polygon      # was: import Rect

class Pose:
    def __init__(self, x, y, rot=0):
        if rot not in schema.ROTATIONS:
            raise ValueError(f"Bad rot {rot!r}; use one of {schema.ROTATIONS}")
        self.x = x
        self.y = y
        self.rot = rot

    def __repr__(self):
        return f"Pose(x = {self.x}, y = {self.y}, rot = {self.rot})"

    def __eq__(self, other):
        if not isinstance(other, Pose):
            return NotImplemented
        return self.x == other.x and self.y == other.y and self.rot == other.rot

    def copy(self):
        return Pose(self.x, self.y, self.rot)

class Item:

    def __init__(self, name, category, size, labels = None):
        self.name = name
        self.category = category
        self.size = size
        self.labels = dict(labels or {})

    def footprint(self, pose):
        w = self.size[0]
        d = self.size[1]
        if pose.rot == 90 or pose.rot == 270:
            w, d = d,w
        return Rect(pose.x - (w/2.0), pose.y - (d/2.0), pose.x + (w/2.0), pose.y + (d/2.0))


    def front(self, pose):
        return tuple([round(-math.sin(pose.rot / 180 * math.pi), 1), round(math.cos(pose.rot / 180 * math.pi), 1)])


class Layout: 
    def __init__(self, poses, removed = None):
        self.poses = poses
        self.removed = removed if removed is not None else set()

    def copy(self):
        return Layout({name: pose.copy() for name, pose in self.poses.items()}, set(self.removed))


class Fixture:
    def __init__(self, kind, name, x, y, width=None, swing=None):
        if kind not in schema.FIXTURE_KINDS:
            raise ValueError(f"{kind} is not in schema")
        if swing is not None and swing not in schema.SWINGS:
            raise ValueError(f"{swing} is not in schema") 
        self.kind = kind
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.swing = swing

class Zone:
    def __init__(self, name, kind, rect):
        schema.validate(schema.ZONE_TYPE, kind)

        self.name = name
        self.kind = kind
        self.rect = Rect(*rect)
        self.shape = None


class Space:
    def __init__(self, name, profile, walls, fixtures, zones, items):
        self.name = name
        self.profile = profile
        self.walls = walls
        self.fixtures = fixtures
        self.zones = zones
        self.items = items
        room = Polygon(walls)
        for zone in self.zones:
            zone.shape = room.clip(zone.rect)

    def bounds(self):
        x0 = self.walls[0][0]
        y0 = self.walls[0][1]
        x1 = self.walls[0][0]
        y1 = self.walls[0][1]
        for point in self.walls:
            x0 = min(point[0], x0)
            y0 = min(point[1], y0)
            x1 = max(point[0], x1)
            y1 = max(point[1], y1)
        return Rect(x0, y0, x1, y1)

"""Every attribute here is defined with a constant structured output
"""


TRANSLATE = "xformOp:translate"
"""Position (x, y, z) in meters. """
ROTATE_Z = "xformOp:rotateZ"
"""Rotation about z (up) in degrees."""

CATEGORY = "space:category"
"""What the item is: bed, desk, chair... (one of the profile's categories)."""


SIZE = "space:size"
"""(width, depth, height) in meters: the clean box the rules use."""


OWNER = "space:owner"
"""Who it belongs to. One of OWNERS."""


MOVABLE = "space:movable"
"""How hard it is to move. One of MOVABLE_LEVELS."""


MASS_KG = "space:massKg"
"""Weight in kg."""


PREP_MINUTES = "space:prepMinutes"
"""Minutes to empty, unplug, or take apart before moving."""


REMOVABLE = "space:removable"
"""Whether a plan may suggest getting rid of it. One of REMOVABLE_LEVELS."""


KEEP_VALUE = "space:keepValue"
"""0-1: how much you'd lose without it (from your toss answers)."""


AGAINST_WALL = "space:againstWall"
"""True if it must stay against a wall (tall things that could tip)."""


NEEDS_OUTLET = "space:needsOutlet"
"""True if it needs power nearby."""


FRONT_CLEARANCE = "space:frontClearance"
"""Meters of free space needed in front (drawers, chair)."""


UNDER_CLEARANCE = "space:underClearance"
"""Meters of open space underneath (desk knee space, under the bed)."""

ZONE_TYPE = "space:zoneType"
"""What a zone means. One of ZONE_TYPES. The zone's rectangle comes from the prim's bounds."""


FIXTURE_KIND = "space:fixtureKind"
"""What a fixture is. One of FIXTURE_KINDS."""
WIDTH = "space:width"
"""Width in meters (door, window, radiator)."""
SWING = "space:swing"
"""Which way a door opens. One of SWINGS."""
SILL_HEIGHT = "space:sillHeight"
"""Meters from the floor to the bottom of a window."""
TOP_HEIGHT = "space:topHeight"
"""Meters from the floor to the top of a window."""

PROFILE = "space:profile"
"""Name of the profile this space uses, e.g. 'dorm_room'."""

# allowed values for different attributes
OWNERS = ("me", "roommate", "housing", "shared")
MOVABLE_LEVELS = ("fixed", "heavy", "movable", "light")
REMOVABLE_LEVELS = ("never", "ask", "yes")
ZONE_TYPES = ("mine", "locked", "shared", "keepClear")
FIXTURE_KINDS = ("door", "window", "outlet", "radiator")
SWINGS = ("inLeft", "inRight", "out")
ROTATIONS = (0, 90, 180, 270)


USD_TYPES = {
    CATEGORY: "Token", SIZE: "Float3", OWNER: "Token", MOVABLE: "Token", MASS_KG: "Float",
    PREP_MINUTES: "Float", REMOVABLE: "Token", KEEP_VALUE: "Float", AGAINST_WALL: "Bool",
    NEEDS_OUTLET: "Bool", FRONT_CLEARANCE: "Float", UNDER_CLEARANCE: "Float",
    ZONE_TYPE: "Token",
    FIXTURE_KIND: "Token", WIDTH: "Float", SWING: "Token", SILL_HEIGHT: "Float", TOP_HEIGHT: "Float",
    PROFILE: "String",
}

# Attributes that only allow certain values.
ALLOWED = {
    OWNER: OWNERS,
    MOVABLE: MOVABLE_LEVELS,
    REMOVABLE: REMOVABLE_LEVELS,
    ZONE_TYPE: ZONE_TYPES,
    FIXTURE_KIND: FIXTURE_KINDS,
    SWING: SWINGS,
}

PY_TYPES = {
    "Float":  (int, float), #40 and 40.0 are both fine for a mass
    "Token":  (str,),
    "String": (str,),
    "Bool":   (bool,),
}

def validate(attr: str, value) -> None:
    """Raise a TypeError or ValueError if `attr` isn't a known attribute, or `value` isn't allowed for it.

    Args:
        attr: One of the constants above, e.g. schema.OWNER.
        value: The value about to be written.

    Raises:
        TypeError: If the type between value and the type attribute should be are different
        ValueError: Unknown attribute, or a value outside ALLOWED (e.g. owner = "Me").
    """

    if attr not in USD_TYPES:
        raise ValueError(f"Unknown attribute {attr!r}")
    allowed = ALLOWED.get(attr)

    if allowed is not None and value not in allowed:
        raise ValueError(f"{attr} = {value!r} is not allowed; use one of {allowed}")


    shouldBeType = USD_TYPES.get(attr)
    if shouldBeType == "Float3":
        ok = len(value) == 3 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)
    elif shouldBeType == "Float":
        ok = isinstance(value, (int, float)) and not isinstance(value, bool)
    else:
        ok = isinstance(value, PY_TYPES[shouldBeType])
    if not ok:
        raise TypeError(f"{attr} = {value!r} should be {shouldBeType}")
    

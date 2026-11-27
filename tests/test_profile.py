"""Tests for spaceopt/core/profile.py. Written BEFORE profile.py: they describe what it should do.

The API these tests expect:
    list_profiles()                    -> ["dorm_room", ...]   file names in spaceopt/profiles/, no ".json"
    load_profile(name)                 -> Profile with .rules, .effort, .categories (straight from the JSON)
    profile.category_defaults(cat)     -> {schema.MASS_KG: 25, schema.OWNER: "housing", ...}

Run from the extension folder:
    C:\\isaacsim\\python.bat -m pytest tests -p no:anyio
"""
import pytest

from spaceopt.core import schema
# Imported as a module (not `from ... import list_profiles`) so the rest of the test suite still
# runs while profile.py is unfinished: these tests fail one by one instead of stopping everything.
from spaceopt.core import profile


@pytest.fixture(scope="module")
def dorm():
    return profile.load_profile("dorm_room")


# ---------------------------------------------------------------- listing + loading
def test_dorm_room_is_listed():
    assert "dorm_room" in profile.list_profiles()


def test_list_profiles_gives_names_not_paths():
    for name in profile.list_profiles():
        assert not name.endswith(".json"), name
        assert "/" not in name and "\\" not in name, name


def test_unknown_profile_raises():
    with pytest.raises((FileNotFoundError, ValueError)):
        profile.load_profile("castle")


# ---------------------------------------------------------------- what a profile holds
def test_rule_settings(dorm):
    assert dorm.rules["no_overlap"]["gap_m"] == pytest.approx(0.02)
    assert ["chair", "desk"] in dorm.rules["no_overlap"]["allowed_pairs"]
    assert dorm.rules["walkway"]["min_width_m"] == pytest.approx(0.6)


def test_effort_settings(dorm):
    assert dorm.effort["removal_minutes"] == 5
    assert dorm.effort["seconds_per_meter"]["heavy"] == 15


def test_categories(dorm):
    for cat in ["bed", "desk", "chair", "dresser", "wardrobe", "lamp"]:
        assert cat in dorm.categories, cat


# ---------------------------------------------------------------- category defaults
def test_desk_defaults_use_schema_keys(dorm):
    d = dorm.category_defaults("desk")
    assert d[schema.MASS_KG] == 25
    assert d[schema.MOVABLE] == "movable"
    assert d[schema.OWNER] == "housing"
    assert d[schema.REMOVABLE] == "never"
    assert d[schema.PREP_MINUTES] == 5
    assert d[schema.FRONT_CLEARANCE] == pytest.approx(0.6)
    assert d[schema.AGAINST_WALL] is False
    assert d[schema.NEEDS_OUTLET] is False


def test_defaults_have_only_schema_keys(dorm):
    """'mass_kg' (the JSON spelling) must be translated to schema.MASS_KG ('space:massKg')."""
    d = dorm.category_defaults("lamp")
    assert "mass_kg" not in d
    assert all(key.startswith("space:") for key in d), d


def test_every_category_has_all_eight_labels(dorm):
    expected = {schema.MOVABLE, schema.MASS_KG, schema.PREP_MINUTES, schema.FRONT_CLEARANCE,
                schema.REMOVABLE, schema.OWNER, schema.AGAINST_WALL, schema.NEEDS_OUTLET}
    for cat in dorm.categories:
        assert set(dorm.category_defaults(cat)) == expected, cat


def test_every_default_passes_the_schema(dorm):
    for cat in dorm.categories:
        for attr, value in dorm.category_defaults(cat).items():
            schema.validate(attr, value)   # raises if a profile value is wrong


def test_unknown_category_raises_and_names_it(dorm):
    with pytest.raises((KeyError, ValueError), match="banana"):
        dorm.category_defaults("banana")


def test_defaults_are_a_fresh_dict_each_time(dorm):
    """Editing one item's labels must not change the profile for every other desk."""
    first = dorm.category_defaults("desk")
    first[schema.MASS_KG] = 999
    assert dorm.category_defaults("desk")[schema.MASS_KG] == 25

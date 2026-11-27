# Loads profiles from spaceopt/profiles/*.json (everything specific to one kind of space).
#
# TODO(milestone 1): load a profile by name, list profiles, get a category's default labels.

import json
from pathlib import Path
from spaceopt.core import schema

PROFILES_DIR = Path(__file__).parent.parent / "profiles"

JSON_TO_SCHEMA = {
    "mass_kg": schema.MASS_KG,
    "owner": schema.OWNER,
    "movable" : schema.MOVABLE,
    "prep_minutes" : schema.PREP_MINUTES,
    "front_clearance" : schema.FRONT_CLEARANCE,
    "removable" : schema.REMOVABLE,
    "against_wall" : schema.AGAINST_WALL,
    "needs_outlet" : schema.NEEDS_OUTLET
}


def list_profiles():
    stems = []
    for path in PROFILES_DIR.glob("*.json"):
        stems.append(path.stem)
    return stems
    


class Profile:
    def __init__(self, data, name):
        self.rules = data["rules"]
        self.effort = data["effort"]
        self.categories = data["categories"]
        self.name = name

    def category_defaults(self, category):
        if category not in self.categories:
            raise KeyError(f"{category} is not in {self.categories}")
        n_dct = {}
        for key, value in self.categories[category].items():
            schema_key = JSON_TO_SCHEMA[key]
            schema.validate(schema_key, value)
            n_dct[schema_key] = value
        return n_dct



def load_profile(name):
    with open(PROFILES_DIR / f"{name}.json") as f:
        data = json.load(f)
    return Profile(data, name)
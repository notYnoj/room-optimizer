# Reads/writes room.json. Example: projects/example_dorm/room.json
#
# TODO(milestone 1): room.json -> Space + Layout, filling missing labels from the profile's category defaults.
# TODO(milestone 1): Space + Layout -> room.json.

import json
import spaceopt.core.profile as profileM
import spaceopt.core.model as modelM


def load_space(path):
    # 1. open + json.load the file (same pattern as load_profile)
    # 2. profile = load_profile(room["profile"])
    # 3. fixtures = [Fixture(**f) for f in room["fixtures"]]
    #    zones    = [Zone(**z) for z in room["zones"]]
    # 4. for each item dict:
    #      labels = profile.category_defaults(item["category"])
    #      Item(name, category, (w, d, h), labels) goes into an items dict
    #      Pose(x, y, rot) goes into a poses dict
    # 5. return Space(...), Layout(poses)
    with open(path) as f:
        data = json.load(f)
    profile = profileM.load_profile(data["profile"])
    fixtures = [modelM.Fixture(**fixture) for fixture in data["fixtures"]]
    zones = [modelM.Zone(**zone) for zone in data["zones"]]
    items = {}
    poses = {}
 
    for item in data["items"]:
        if item["name"] in items:
            raise ValueError("Duplicate Name in data load_space")
        labels = profile.category_defaults(item["category"])
        labels.update(item.get("labels", {}))

        items[item["name"]] = modelM.Item(item["name"], item["category"], (item["w"], item["d"], item["h"]), labels)
        poses[item["name"]] = modelM.Pose(item["x"], item["y"], item["rot"])
    #self, name, profile, walls, fixtures, zones, items
    return modelM.Space(data["name"], profile, data["walls"], fixtures, zones, items), modelM.Layout(poses, set(data.get("removed", [])))

def save_space(path, space, layout):

    data = {}
    data["name"] = space.name
    data["profile"] = space.profile.name
    data["walls"] = space.walls
    data["fixtures"] = [{k: v for k, v in vars(f).items() if v is not None} for f in space.fixtures]
    data["zones"] = [{"name" : z.name, "kind" : z.kind, "rect" : [z.rect.x0, z.rect.y0, z.rect.x1, z.rect.y1]}for z in space.zones]
    data["items"] = [{"name" : name, "category" : item.category, "w" : item.size[0], "d" : item.size[1], "h" : item.size[2], "x" : layout.poses[name].x, "y":layout.poses[name].y, "rot":layout.poses[name].rot } for name, item in space.items.items()]
    data["removed"] = sorted(layout.removed)

    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
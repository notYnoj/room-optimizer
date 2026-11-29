# The only file that translates between USD and spaceopt objects.
# Scene: /Space/Walls, /Space/Fixtures, /Space/Items, /Space/Zones (zones use purpose = guide).
#
# TODO(milestone 1): Space + Layout -> USD scene.
# TODO(milestone 1): USD scene -> Layout.
# TODO(milestone 4): save a plan as a USD variant (removed items -> inactive).

#Usd is just USD (used for defining prims and objects in code)
#UsdGeom is for usd geometry has xform cube etc
#Gf is graphics foundation: has math types
#Sdf is scene description foundation: files (layers), paths, and other things
from pxr import Usd, UsdGeom, Sdf, Gf
import spaceopt.core.model as modelM
import spaceopt.core.schema as schemaM
import math
import spaceopt.core.profile as profileM
from pathlib import Path




def build_stage(stage: Usd.Stage, space: modelM.Space, layout: modelM.Layout, room_folder) -> None:
    #remove the current space prim if its there then add the rest
    stage.RemovePrim("/Space")
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0) #1 m/ unit

    attach_layers(stage, space, room_folder)

    root = UsdGeom.Xform.Define(stage, "/Space")

    root.GetPrim().CreateAttribute(schemaM.PROFILE, Sdf.ValueTypeNames.String).Set(space.profile.name)
    #add the walls
    add_walls(stage, space)
    #add the fixtures
    add_fixtures(stage, space)
    #add the zones
    add_zones(stage, space)
    #add each item given a specific layout/poses
    UsdGeom.Xform.Define(stage, "/Space/Items")
    for name, item in space.items.items():
        add_item(stage, name, item, layout, room_folder)

def attach_layers(stage, space, room_folder):
    room_folder = Path(room_folder)
    files = [room_folder / "measured.usda", room_folder / "estimated.usda", profileM.PROFILES_DIR / f"{space.profile.name}_fixtures.usda"]
    sublayers = stage.GetRootLayer().subLayerPaths
    for f in files:
        path = f.resolve().as_posix()
        if f.exists() and path not in sublayers:
            sublayers.append(path)


def add_walls(stage, space):
    HEIGHT = 2.5
    THICKNESS = 0.05
    UsdGeom.Xform.Define(stage, "/Space/Walls")
    walls = space.walls
    for i, (a,b) in enumerate(zip(walls, walls[1:] + walls[:1])):
        cur_wall = UsdGeom.Cube.Define(stage, f"/Space/Walls/wall_{i}")
        dx = (b[0] - a[0])
        dy = (b[1] - a[1])
        length = math.hypot(dx, dy)
        angle = math.degrees(math.atan2(dy, dx))
        midpoint = ((b[0]+a[0])/2, (b[1]+a[1])/2)
        #sets the cube to size 1 so transformations work
        cur_wall.GetSizeAttr().Set(1)
        #goes from bottom to top so first dilate, then rotate, then translate into position
        cur_wall.AddTranslateOp().Set(Gf.Vec3d(midpoint[0], midpoint[1], HEIGHT/2))
        cur_wall.AddRotateZOp().Set(angle)
        cur_wall.AddScaleOp().Set(Gf.Vec3d(length, THICKNESS, HEIGHT))

def add_fixtures(stage, space):
    fixtures = space.fixtures
    UsdGeom.Xform.Define(stage, "/Space/Fixtures")

    walls = space.walls
    #pair each corner with the next one so each (a, b) is one wall, the last corner wraps back to the first
    pairs = list(zip(walls, walls[1:] + walls[:1]))
    #shoelace formula: area = sum of (a.x * b.y - b.x * a.y) over every wall
    #its actually 2x the real area but we only care about the sign
    #positive = corners go counterclockwise so the room is on the left of every wall
    #negative = clockwise so the room is on the right
    #the frames local +y is the left side of its wall, so if its clockwise we flip 180 so +y still points into the room
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs)
    flip = 180 if area < 0 else 0
    
    for fixture in fixtures:
        name = fixture.name
        x = fixture.x
        y = fixture.y

        frame = UsdGeom.Xform.Define(stage, f"/Space/Fixtures/{name}")
        path = f"/_FixtureClasses/{fixture.kind}"
        frame.GetPrim().GetInherits().AddInherit(path)
        width = frame.GetPrim().GetAttribute(schemaM.WIDTH).Get()
        sill_height = frame.GetPrim().GetAttribute(schemaM.SILL_HEIGHT).Get()
        top_height = frame.GetPrim().GetAttribute(schemaM.TOP_HEIGHT).Get()
        
        if None in (width, sill_height, top_height):
            raise ValueError(f"fixture {name!r}: no {fixture.kind} sizes; is spaceopt/profiles/{space.profile.name}_fixtures.usda missing?")

        #find the wall closest to the fixture and turn the fixture to match that walls angle
        best_dist = None
        angle = 0
        for a, b in pairs:
            #the wall as a vector from corner a to corner b: d = b - a = (dx, dy)
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            #project the fixture p = (x, y) onto the wall: t = ((p - a) . d) / (d . d)
            #(p - a) . d is how far p goes in the walls direction (scaled by the wall length)
            #dividing by d . d = length^2 turns that into a fraction of the wall
            #t = 0 is right at corner a, t = 1 is right at corner b, 0.5 is halfway
            #ex east outlet (3.6, 1.1) on east wall (3.6, 0) -> (3.6, 4.2): d = (0, 4.2), t = (0*0 + 1.1*4.2) / 4.2^2 = 0.26
            t = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)
            #clamp t to [0, 1] so the closest point stays on the actual wall and doesnt go past the corners
            t = max(0, min(1, t))
            #closest point on the wall is a + t * d
            #distance from p to it is sqrt((x - cx)^2 + (y - cy)^2), which is just what hypot does
            #ex for the east outlet thats (3.6, 0 + 0.26*4.2) = (3.6, 1.1) so dist = 0, its right on the wall
            dist = math.hypot(x - (a[0] + t * dx), y - (a[1] + t * dy))
            #keep whichever wall is closest so far, its angle is atan2(dy, dx) same as in add_walls (+ flip if clockwise)
            if best_dist is None or dist < best_dist:
                best_dist = dist
                angle = math.degrees(math.atan2(dy, dx)) + flip

        frame.AddTranslateOp().Set(Gf.Vec3d(x, y, 0))
        frame.AddRotateZOp().Set(angle)

        cube_handle = UsdGeom.Cube.Define(stage, f"/Space/Fixtures/{name}/Marker")
        cube_handle.GetSizeAttr().Set(1)
        #middle of the opening = bottom edge + half its height = sill + (top - sill) / 2
        cube_handle.AddTranslateOp().Set(Gf.Vec3d(0,0,sill_height + (top_height - sill_height) / 2))
        #just scale it finally
        cube_handle.AddScaleOp().Set(Gf.Vec3d(width, 0.1, top_height - sill_height))




def add_zones(stage, space):
    zones = space.zones
    UsdGeom.Xform.Define(stage, "/Space/Zones")
    for zone in zones:

        frame = UsdGeom.Xform.Define(stage, f"/Space/Zones/{zone.name}")
        frame.GetPrim().CreateAttribute(schemaM.ZONE_TYPE, Sdf.ValueTypeNames.Token).Set(zone.kind)

        corners = zone.shape.corners
        if not corners:
            continue

        #now we want the zone to have a mesh prim that defines it at the bottom
        marker : UsdGeom.Mesh = UsdGeom.Mesh.Define(stage, f"/Space/Zones/{zone.name}/Marker")
        marker.CreatePointsAttr([Gf.Vec3d(x, y, z + 0.01) for x,y,z in corners])
        marker.CreateFaceVertexCountsAttr([len(corners)])
        marker.CreateFaceVertexIndicesAttr(list(range(len(corners))))
        #guide = helper outline, not a real object
        marker.CreatePurposeAttr(UsdGeom.Tokens.guide)
        marker.CreateDisplayColorAttr([Gf.Vec3f(0.2, 0.6, 1.0)])


def add_item(stage, name, item, layout, room_folder):
    path : Path = Path(room_folder) / "assets" / f"{name}.usd"

    frame = UsdGeom.Xform.Define(stage, f"/Space/Items/{name}")
    model = UsdGeom.Xform.Define(stage, f"/Space/Items/{name}/Model")
    if path.exists():
        model.GetPrim().GetReferences().AddReference(path.as_posix())
    else:
        raise ValueError(f"no model for {name}")
    pose = layout.poses[name]
    #pos is a rect  
    frame.AddTranslateOp().Set(Gf.Vec3d(pose.x, pose.y, 0))
    frame.AddRotateZOp().Set(pose.rot)

    prim = frame.GetPrim()
    prim.CreateAttribute(schemaM.CATEGORY, Sdf.ValueTypeNames.Token).Set(item.category)
    prim.CreateAttribute(schemaM.SIZE, Sdf.ValueTypeNames.Float3).Set(Gf.Vec3f(*item.size))
    #add the attributes from labels of the item
    for key, value in item.labels.items():
        usd_type = getattr(Sdf.ValueTypeNames, schemaM.USD_TYPES[key])
        prim.CreateAttribute(key, usd_type).Set(value)

    #removed items stay in the file but dont show up in the scene
    if name in layout.removed:
        prim.SetActive(False)

def read_stage(stage: Usd.Stage) -> modelM.Layout:
    #get all the children
    items_prim = stage.GetPrimAtPath("/Space/Items")
    if not items_prim:
        raise ValueError("this stage has no /Space/Items; build a room first")
    children = items_prim.GetAllChildren()

    poses = {}
    removed = set()
    for child in children:
        if not child.IsActive():
            removed.add(child.GetName())
        name = child.GetName()
        x,y,z = child.GetAttribute("xformOp:translate").Get()
        rot = child.GetAttribute("xformOp:rotateZ").Get()
        poses[name] = modelM.Pose(x,y, int(round(rot)) % 360)

    return modelM.Layout(poses, removed)


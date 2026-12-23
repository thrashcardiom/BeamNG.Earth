#!/usr/bin/env python3
"""New Zealand's fire hydrant cover: the stock levels have only the US and Italian hydrants that stand above the ground.

New Zealand's hydrants are underground, set in the road about a metre from the kerb and shut by a flat painted plate
(the owner, 2026-12-23: "yellow painted metal plate about 40 cm square"). The shape is that plate: a 40 cm square in
hydrant yellow, 1.4 cm proud of the road, in a 50 cm frame of dark cast iron 1 cm proud. Its origin is the middle of its
underside, so trees.lua stands it on the road surface; no collision (M.NO_COLLIDE: it is flat, a car drives over it).

Usage: python3 tools/build_nz_hydrant.py   (writes mod/.../beamngEarth/nz_street/bne_nz_hydrant_plate.dae and
main.materials.json; prints the shape's height for trees.lua's catalogue). The files are the same each run.
"""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_nz_plants as base  # noqa: E402  (its Shape and COLLADA writer)

ROOT = base.ROOT
OUT = os.path.join(ROOT, "mod", "beamng_earth", "levels", "beamng_earth", "art", "shapes", "beamngEarth", "nz_street")
NAME = "bne_nz_hydrant_plate"
MATERIALS = {"bne_nz_hydrant_yellow": (0.80, 0.58, 0.02), "bne_nz_hydrant_iron": (0.07, 0.07, 0.07)}
PLATE_M, FRAME_M = 0.40, 0.50
FRAME_TOP_M, PLATE_TOP_M = 0.010, 0.014


def slab(shape, mat, half, top):
    """A square slab of half side `half` from z 0 to `top`: its top and four sides (outward normals)."""
    c = [(-half, -half), (half, -half), (half, half), (-half, half)]
    t = [shape.vert((x, y, top), (0, 0, 1)) for x, y in c]
    shape.tri(mat, t[0], t[1], t[2])
    shape.tri(mat, t[0], t[2], t[3])
    for k in range(4):
        (x0, y0), (x1, y1) = c[k], c[(k + 1) % 4]
        n = (y1 - y0, x0 - x1, 0)
        a, b = shape.vert((x0, y0, 0.0), n), shape.vert((x1, y1, 0.0), n)
        c_, d = shape.vert((x1, y1, top), n), shape.vert((x0, y0, top), n)
        shape.tri(mat, a, b, c_)
        shape.tri(mat, a, c_, d)


def plate():
    s = base.Shape(NAME)
    slab(s, "bne_nz_hydrant_iron", FRAME_M / 2, FRAME_TOP_M)
    slab(s, "bne_nz_hydrant_yellow", PLATE_M / 2, PLATE_TOP_M)
    return s


def materials_json():
    out = {}
    for name, rgb in MATERIALS.items():
        out[name] = {"name": name, "mapTo": name, "class": "Material", "version": 1.5,
                     "Stages": [{"baseColorFactor": [*rgb, 1], "metallicFactor": 0.0, "roughnessFactor": 0.55}],
                     "doubleSided": False, "translucent": False, "castShadows": False,
                     "persistentId": str(uuid.uuid5(uuid.NAMESPACE_DNS, "beamng.earth/" + name))}
    return out


def main():
    base.MATERIALS = MATERIALS          # (the writer reads each material's colour from the module's table)
    os.makedirs(OUT, exist_ok=True)
    s = plate()
    with open(os.path.join(OUT, NAME + ".dae"), "w", encoding="utf-8") as f:
        f.write(base.dae(s).replace("tools/build_nz_plants.py", "tools/build_nz_hydrant.py"))
    with open(os.path.join(OUT, "main.materials.json"), "w", encoding="utf-8") as f:
        json.dump(materials_json(), f, indent=2)
        f.write("\n")
    print(f"{NAME}: {sum(len(t) for t in s.T.values())} triangles, height {s.height():.3f} m")


if __name__ == "__main__":
    main()

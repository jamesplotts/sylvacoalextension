#!/usr/bin/env python3
"""
Design and verify the Sylva Coal & Lumber spur extension.
Extends Sve0 (Ni53 -> Nmfi) straight eastward on a wooden trestle (flags=2)
to the west bank of Scott's Creek, and extends the sylva-fuel sc1 track span.
"""
import array
import json
import math
import os
import struct
import sys

BASE_MAP = "/home/jamesp/.local/share/Steam/steamapps/common/Railroader/Railroader_Data/StreamingAssets/AssetPacksCore/nc-bryson-terrain/Data/Map.json"
TERRAIN_DIR = "/home/jamesp/.local/share/Steam/steamapps/common/Railroader/Railroader_Data/StreamingAssets/AssetPacksCore/nc-bryson-terrain/Terrain"
MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PREFIX = "jamesplotts/sylvacoal/"
EXT_LEN = 18.5  # meters past Nmfi along Sve0 heading (stops ~2.44 m from Scott's Creek edge on dry bank)


def fwd(rot):
    p, y = math.radians(rot[0]), math.radians(rot[1])
    return (math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))


def fmt_tile(v):
    return f"-{abs(v):03d}" if v < 0 else f"{v:03d}"


def load_terrain_tile(tx, tz):
    fp = os.path.join(TERRAIN_DIR, f"tile_{fmt_tile(tx)}_{fmt_tile(tz)}.riff")
    if not os.path.exists(fp):
        return None
    data = open(fp, "rb").read()
    pos = 12
    rhgi = None
    arr = None
    while pos + 8 <= len(data):
        cid = data[pos : pos + 4]
        clen = struct.unpack_from("<I", data, pos + 4)[0]
        pl = data[pos + 8 : pos + 8 + clen]
        if cid == b"RHGI":
            rhgi = struct.unpack_from("<III", pl, 0)
        elif cid == b"RHGT":
            w, h = struct.unpack_from("<II", pl, 4)
            arr = array.array("H")
            arr.frombytes(pl[12 : 12 + w * h * 2])
        pos += 8 + clen + (clen & 1)
    return (rhgi[1], rhgi[2], arr) if rhgi and arr else None


def sample_h(tiles, x, z):
    tx, tz = int(math.floor(x / 500.0)), int(math.floor(z / 500.0))
    t = tiles.get((tx, tz))
    if not t:
        return None
    hmin, hmax, arr = t
    u = (x - tx * 500.0) / 500.0 * 512.0
    v = (z - tz * 500.0) / 500.0 * 512.0
    ix, iz = min(511, max(0, int(u))), min(511, max(0, int(v)))
    fx, fz = u - ix, v - iz
    val = (
        arr[iz * 513 + ix] * (1 - fx) * (1 - fz)
        + arr[iz * 513 + ix + 1] * fx * (1 - fz)
        + arr[(iz + 1) * 513 + ix] * (1 - fx) * fz
        + arr[(iz + 1) * 513 + ix + 1] * fx * fz
    ) / 65535.0
    return hmin + val * (hmax - hmin)


def main():
    m = json.load(open(BASE_MAP))
    N = m["graph"]["nodes"]
    S = m["graph"]["segments"]

    ni53 = N["Ni53"]
    nmfi = N["Nmfi"]
    p0 = nmfi["position"]
    rot = nmfi["rotation"]
    vx, vy, vz = fwd(rot)

    end_pos = [
        round(p0[0] + vx * EXT_LEN, 4),
        round(p0[1] + vy * EXT_LEN, 4),
        round(p0[2] + vz * EXT_LEN, 4),
    ]

    sve0_len = math.dist(ni53["position"], p0)
    ext_len = math.dist(p0, end_pos)
    old_sc1 = sve0_len - 1.792 - 0.073
    new_sc1 = sve0_len + ext_len - 1.792 - 0.073

    tiles = {(49, -2): load_terrain_tile(49, -2)}
    th_nmfi = sample_h(tiles, p0[0], p0[2])
    th_end = sample_h(tiles, end_pos[0], end_pos[2])

    print(f"Existing Sve0 (Ni53 -> Nmfi): {sve0_len:.2f} m (sc1 usable: {old_sc1:.2f} m / {old_sc1 * 3.28084:.1f} ft)")
    print(f"Extension (Nmfi -> end):      {ext_len:.2f} m -> {end_pos}")
    print(f"Combined trestle:             {sve0_len + ext_len:.2f} m (sc1 usable: {new_sc1:.2f} m / {new_sc1 * 3.28084:.1f} ft)")
    if th_nmfi is not None and th_end is not None:
        print(f"Terrain at Nmfi: {th_nmfi:.2f} m (trestle height {p0[1] - th_nmfi:.2f} m)")
        print(f"Terrain at end:  {th_end:.2f} m (trestle height {end_pos[1] - th_end:.2f} m)")

    out = {
        "graph": {
            "nodes": {
                PREFIX + "end": {
                    "position": end_pos,
                    "rotation": list(rot),
                }
            },
            "segments": {
                PREFIX + "ext": {
                    "a": "Nmfi",
                    "b": PREFIX + "end",
                    "groupId": S["Sve0"]["groupId"],
                    "flags": S["Sve0"]["flags"],
                }
            },
        },
        "ops": {
            "areas": {
                "sylva": {
                    "industries": {
                        "sylva-fuel": {
                            "trackSpans": {
                                "sc1": [
                                    "Sve0|a|1.792",
                                    PREFIX + "ext|b|0.073",
                                ]
                            }
                        }
                    }
                }
            }
        },
    }

    out_path = os.path.join(MOD_ROOT, "Data", "Map.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()

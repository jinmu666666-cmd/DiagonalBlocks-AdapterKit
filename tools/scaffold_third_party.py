#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DiagonalBlocks Standalone Third-Party Scaffold Tool (Pure Python 3 Stdlib)
Generates 5-state diagonal BP block definitions, RP block geometry models,
blocks.json entries, and a Python 2.7 ModSDK registration snippet for any
third-party mod's custom fence / pane / bars / wall block.
Zero dependency on DiagonalBlocks internal source code.
"""

import argparse
import json
import math
import os

DIAG_LEN = 11.314  # > 8*sqrt(2) (11.3137085) to prevent sub-pixel diagonal corner seams

# Canonical 5-state diagonal arm angles around pivot [-8, 0, 8] (aux=2/north baseline)
VARIANT_ANGLES = {
    "diag1": [45],
    "diag2l": [45, 135],
    "diag2i": [45, 225],
    "diag3": [45, 135, 225],
    "diag4": [45, 135, 225, -45],
}


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def box_uv(x_size, y_size, z_size, u_off=0, v_off=0, texture=None, rot_sides=0):
    def f(u, v, uw, vh, rot=0):
        d = {"uv": [u, v], "uv_size": [uw, vh]}
        if texture is not None:
            d["texture"] = texture
        if rot:
            d["rot"] = rot
        return d

    w = max(1, min(16, int(round(x_size))))
    h = max(1, min(16, int(round(y_size))))
    l = max(1, min(16, int(round(z_size))))
    return {
        "north": f(u_off, v_off, w, h),
        "south": f(u_off, v_off, w, h),
        "east": f(u_off, v_off, l, h, rot=rot_sides),
        "west": f(u_off, v_off, l, h, rot=rot_sides),
        "up": f(u_off, v_off, w, l),
        "down": f(u_off, v_off, w, l),
    }


def build_aabb(angles, y_max_col, y_max_clip, post_hw, arm_hw=None, steps=32, is_iso=False, is_flat=False):
    """
    Build high-precision multi-box stepped AABB (steps=32 -> 0.015625 block/step)
    for diagonal arms + 4 conditional orthogonal arms, using projected box_hw = arm_hw * 0.7071.
    """
    if arm_hw is None:
        arm_hw = post_hw
    if is_flat:
        return {
            "collision": [{"min": [round(0.5 - arm_hw, 4), 0.0, 0.0], "max": [round(0.5 + arm_hw, 4), y_max_col, 1.0]}],
            "clip": [{"min": [round(0.5 - arm_hw, 4), 0.0, 0.0], "max": [round(0.5 + arm_hw, 4), y_max_clip, 1.0]}],
        }
    col = [{"min": [round(0.5 - post_hw, 4), 0.0, round(0.5 - post_hw, 4)],
            "max": [round(0.5 + post_hw, 4), y_max_col, round(0.5 + post_hw, 4)]}]
    clip = [{"min": [round(0.5 - post_hw, 4), 0.0, round(0.5 - post_hw, 4)],
             "max": [round(0.5 + post_hw, 4), y_max_clip, round(0.5 + post_hw, 4)]}]

    dir_vecs = {
        45: (1.0, -1.0),
        135: (1.0, 1.0),
        225: (-1.0, 1.0),
        -45: (-1.0, -1.0),
    }
    box_hw = round(arm_hw * 0.7071, 4)
    for ang in angles:
        vx, vz = dir_vecs[ang]
        for i in range(1, steps + 1):
            t = float(i) / steps * 0.5
            cx = 0.5 + vx * t
            cz = 0.5 + vz * t
            mn_x = round(max(0.0, cx - box_hw), 4)
            mx_x = round(min(1.0, cx + box_hw), 4)
            mn_z = round(max(0.0, cz - box_hw), 4)
            mx_z = round(min(1.0, cz + box_hw), 4)
            col.append({"min": [mn_x, 0.0, mn_z], "max": [mx_x, y_max_col, mx_z]})
            clip.append({"min": [mn_x, 0.0, mn_z], "max": [mx_x, y_max_clip, mx_z]})

    if not is_iso:
        ortho_boxes = [
            ("query.is_connect(2)", [round(0.5 - arm_hw, 4), 0.0, 0.0], [round(0.5 + arm_hw, 4), None, 0.5]),
            ("query.is_connect(3)", [round(0.5 - arm_hw, 4), 0.0, 0.5], [round(0.5 + arm_hw, 4), None, 1.0]),
            ("query.is_connect(4)", [0.0, 0.0, round(0.5 - arm_hw, 4)], [0.5, None, round(0.5 + arm_hw, 4)]),
            ("query.is_connect(5)", [0.5, 0.0, round(0.5 - arm_hw, 4)], [1.0, None, round(0.5 + arm_hw, 4)]),
        ]
        for cond, mn, mx in ortho_boxes:
            col.append({"enable": cond, "min": list(mn), "max": [mx[0], y_max_col, mx[2]]})
            clip.append({"enable": cond, "min": list(mn), "max": [mx[0], y_max_clip, mx[2]]})

    return {"collision": col, "clip": clip}


def _no_north(uv_dict):
    uv_dict.pop("north", None)
    return uv_dict


def build_model_bones(category, angles, has_top_tex=False, suffix="diag1"):
    bones = []
    is_tall = suffix.endswith("_tall")
    non_tall_suf = suffix[:-5] if is_tall else suffix
    is_iso = non_tall_suf.endswith("_iso")
    base_suffix = non_tall_suf[:-4] if is_iso else non_tall_suf
    if category == "fence":
        bones.append({
            "name": "post",
            "pivot": [-8, 0, 8],
            "cubes": [{"origin": [-10, 0, 6], "size": [4, 16, 4], "uv": box_uv(4, 16, 4, 6, 0)}],
        })
        z_rail = round(8.0 - DIAG_LEN, 4)
        rail_len = round(6.2 - z_rail, 4)
        for idx, ang in enumerate(angles):
            bones.append({
                "name": "diag_%d" % idx,
                "pivot": [-8, 0, 8],
                "rotation": [0, ang, 0],
                "cubes": [
                    {"origin": [-9, 12, z_rail], "size": [2, 3, rail_len], "uv": _no_north(box_uv(2, 3, 9, 2, 1))},
                    {"origin": [-9, 6, z_rail], "size": [2, 3, rail_len], "uv": _no_north(box_uv(2, 3, 9, 2, 7))},
                ],
            })
        if not is_iso:
            ortho_specs = [
                ("north_arm", "query.is_connect(2)", [-9, 12, 0], [2, 3, 6], [-9, 6, 0], [2, 3, 6]),
                ("south_arm", "query.is_connect(3)", [-9, 12, 10], [2, 3, 6], [-9, 6, 10], [2, 3, 6]),
                ("west_arm", "query.is_connect(4)", [-6, 12, 7], [6, 3, 2], [-6, 6, 7], [6, 3, 2]),
                ("east_arm", "query.is_connect(5)", [-16, 12, 7], [6, 3, 2], [-16, 6, 7], [6, 3, 2]),
            ]
            for bname, cond, o1, s1, o2, s2 in ortho_specs:
                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": [
                        {"origin": o1, "size": s1, "uv": box_uv(s1[0], s1[1], s1[2], 2, 1)},
                        {"origin": o2, "size": s2, "uv": box_uv(s2[0], s2[1], s2[2], 2, 7)},
                    ],
                })
    elif category in ("pane", "bars"):
        top_tex = 1 if (category == "pane" and has_top_tex) else 0
        if base_suffix != "diag2i":
            post_bone = {
                "name": "post",
                "pivot": [-8, 0, 8],
                "cubes": [{
                    "origin": [-9.0, 0.0, 7.0],
                    "size": [2.0, 16.0, 2.0],
                    "uv": {
                        "north": {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex},
                        "south": {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex},
                        "east": {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex},
                        "west": {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex},
                        "up": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                        "down": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                    },
                }],
            }
            if base_suffix != "diag0":
                post_bone["rotation"] = [0, 45, 0]
            bones.append(post_bone)

        z_arm = round(8.0 - DIAG_LEN, 4)
        z_end = 8.0 if base_suffix == "diag2i" else 7.0
        arm_len = round(z_end - z_arm, 4)
        l_uv = max(1, min(16, int(round(arm_len))))

        if base_suffix == "diag2i":
            bones.append({
                "name": "diag_0",
                "pivot": [-8, 0, 8],
                "rotation": [0, 45, 0],
                "cubes": [
                    {
                        "origin": [-9.0, 0.0, z_arm],
                        "size": [2.0, 16.0, DIAG_LEN],
                        "uv": {
                            "east": {"uv": [0, 0], "uv_size": [8, 16], "texture": 0},
                            "west": {"uv": [8, 0], "uv_size": [8, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                        },
                    },
                    {
                        "origin": [-9.0, 0.0, 8.0],
                        "size": [2.0, 16.0, DIAG_LEN],
                        "uv": {
                            "east": {"uv": [8, 0], "uv_size": [8, 16], "texture": 0},
                            "west": {"uv": [0, 0], "uv_size": [8, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                        },
                    },
                ],
            })
        else:
            for idx, ang in enumerate(angles):
                u_east = 0 if (idx % 2 == 0) else 8
                u_west = 8 if (idx % 2 == 0) else 0
                bones.append({
                    "name": "diag_%d" % idx,
                    "pivot": [-8, 0, 8],
                    "rotation": [0, ang, 0],
                    "cubes": [{
                        "origin": [-9.0, 0.0, z_arm],
                        "size": [2.0, 16.0, arm_len],
                        "uv": {
                            "east": {"uv": [u_east, 0], "uv_size": [8, 16], "texture": 0},
                            "west": {"uv": [u_west, 0], "uv_size": [8, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex},
                        },
                    }],
                })

        if not is_iso:
            z_in_end = 8.0 if base_suffix == "diag2i" else 7.5
            in_len = round(z_in_end - 5.58, 4)
            ortho_specs = [
                ("north_arm", "query.is_connect(2)", [-9.0, 0.0, 0.0], [2.0, 16.0, 5.58], ([-9.0, 0.004, 5.58], [2.0, 15.992, in_len]), False, 0, 8),
                ("south_arm", "query.is_connect(3)", [-9.0, 0.0, 10.42], [2.0, 16.0, 5.58], ([-9.0, 0.004, round(16.0 - z_in_end, 4)], [2.0, 15.992, in_len]), False, 8, 0),
                ("west_arm", "query.is_connect(4)", [-5.58, 0.0, 7.0], [5.58, 16.0, 2.0], ([round(-z_in_end, 4), 0.008, 7.0], [in_len, 15.984, 2.0]), True, 0, 8),
                ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 7.0], [5.58, 16.0, 2.0], ([-10.42, 0.008, 7.0], [in_len, 15.984, 2.0]), True, 8, 0),
            ]

            def _split_uv(u_val):
                if u_val == 0:
                    return [0, 0, 6, 16], [6, 0, 2, 16]
                return [10, 0, 6, 16], [8, 0, 2, 16]

            for bname, cond, org, sz, bridge, is_x, u_a, u_b in ortho_specs:
                l_o = max(1, min(16, int(round(sz[0] if is_x else sz[2]))))
                ma_uv, ba_uv = _split_uv(u_a)
                mb_uv, bb_uv = _split_uv(u_b)
                if is_x:
                    main_uv = {
                        "north": {"uv": ma_uv[:2], "uv_size": ma_uv[2:], "texture": 0},
                        "south": {"uv": mb_uv[:2], "uv_size": mb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex, "rot": 90},
                        "down": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex, "rot": 90},
                    }
                    main_uv["west" if bname == "west_arm" else "east"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}
                    b_uv = {
                        "north": {"uv": ba_uv[:2], "uv_size": ba_uv[2:], "texture": 0},
                        "south": {"uv": bb_uv[:2], "uv_size": bb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex, "rot": 90},
                        "down": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex, "rot": 90},
                    }
                else:
                    main_uv = {
                        "east": {"uv": ma_uv[:2], "uv_size": ma_uv[2:], "texture": 0},
                        "west": {"uv": mb_uv[:2], "uv_size": mb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex},
                        "down": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex},
                    }
                    main_uv["north" if bname == "north_arm" else "south"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}
                    b_uv = {
                        "east": {"uv": ba_uv[:2], "uv_size": ba_uv[2:], "texture": 0},
                        "west": {"uv": bb_uv[:2], "uv_size": bb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                        "down": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                    }
                b_org, b_sz = bridge
                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": [
                        {"origin": org, "size": sz, "uv": main_uv},
                        {"origin": b_org, "size": b_sz, "uv": b_uv},
                    ],
                })
    elif category == "wall":
        arm_h = 16.0 if is_tall else 14.0
        v_off = 0 if is_tall else 2
        vh = 16 if is_tall else 14

        if base_suffix != "diag2i":
            bones.append({
                "name": "post",
                "pivot": [-8, 0, 8],
                "cubes": [{"origin": [-12, 0, 4], "size": [8, 16, 8], "uv": box_uv(8, 16, 8, 4, 0)}],
            })
        z_wall = round(8.0 - DIAG_LEN, 4)
        z_split = 2.3432
        z_inner_end = 5.3432
        if base_suffix == "diag2i":
            bones.append({
                "name": "diag_0",
                "pivot": [-8, 0, 8],
                "rotation": [0, 45, 0],
                "cubes": [
                    {
                        "origin": [-11.0, 0.0, z_wall],
                        "size": [6.0, arm_h, DIAG_LEN],
                        "uv": {
                            "east": {"uv": [0, v_off], "uv_size": [11, vh]},
                            "west": {"uv": [5, v_off], "uv_size": [11, vh]},
                            "up": {"uv": [5, 2], "uv_size": [6, 11]},
                            "down": {"uv": [5, 2], "uv_size": [6, 11]},
                        },
                    },
                    {
                        "origin": [-11.0, 0.0, 8.0],
                        "size": [6.0, arm_h, DIAG_LEN],
                        "uv": {
                            "east": {"uv": [5, v_off], "uv_size": [11, vh]},
                            "west": {"uv": [0, v_off], "uv_size": [11, vh]},
                            "up": {"uv": [5, 2], "uv_size": [6, 11]},
                            "down": {"uv": [5, 2], "uv_size": [6, 11]},
                        },
                    },
                ],
            })
        else:
            outer_len = round(z_split - z_wall, 4)
            inner_len = round(z_inner_end - z_split, 4)
            for idx, ang in enumerate(angles):
                bones.append({
                    "name": "diag_%d" % idx,
                    "pivot": [-8, 0, 8],
                    "rotation": [0, ang, 0],
                    "cubes": [
                        {
                            "origin": [-11.0, 0.0, z_wall],
                            "size": [6.0, arm_h, outer_len],
                            "uv": {
                                "east": {"uv": [0, v_off], "uv_size": [6, vh]},
                                "west": {"uv": [5, v_off], "uv_size": [6, vh]},
                                "up": {"uv": [5, 2], "uv_size": [6, 6]},
                                "down": {"uv": [5, 2], "uv_size": [6, 6]},
                            },
                        },
                        {
                            "origin": [-11.0, 0.0, z_split],
                            "size": [6.0, arm_h, inner_len],
                            "uv": {
                                "east": {"uv": [6, v_off], "uv_size": [3, vh]},
                                "west": {"uv": [11, v_off], "uv_size": [3, vh]},
                            },
                        },
                    ],
                })
        if not is_iso:
            z_end_o = 8.0 if base_suffix == "diag2i" else 4.0
            in_len_o = round(z_end_o - 0.75, 4)
            br_h_z = round(arm_h - 0.008, 4)
            br_h_x = round(arm_h - 0.016, 4)
            ortho_specs = [
                ("north_arm", "query.is_connect(2)", [-11.0, 0.0, 0.0], [6.0, arm_h, 0.75], ([-11.0, 0.004, 0.75], [6.0, br_h_z, in_len_o]), False),
                ("south_arm", "query.is_connect(3)", [-11.0, 0.0, 15.25], [6.0, arm_h, 0.75], ([-11.0, 0.004, round(16.0 - z_end_o, 4)], [6.0, br_h_z, in_len_o]), False),
                ("west_arm", "query.is_connect(4)", [-0.75, 0.0, 5.0], [0.75, arm_h, 6.0], ([round(-z_end_o, 4), 0.008, 5.0], [in_len_o, br_h_x, 6.0]), True),
                ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 5.0], [0.75, arm_h, 6.0], ([-15.25, 0.008, 5.0], [in_len_o, br_h_x, 6.0]), True),
            ]
            for bname, cond, org, sz, bridge, is_x in ortho_specs:
                b_org, b_sz = bridge
                b_uv = (
                    {
                        "north": {"uv": [5, v_off], "uv_size": [4, vh]},
                        "south": {"uv": [5, v_off], "uv_size": [4, vh]},
                        "up": {"uv": [5, 0], "uv_size": [4, 6]},
                        "down": {"uv": [5, 0], "uv_size": [4, 6]},
                    }
                    if is_x
                    else {
                        "east": {"uv": [5, v_off], "uv_size": [4, vh]},
                        "west": {"uv": [5, v_off], "uv_size": [4, vh]},
                        "up": {"uv": [5, 0], "uv_size": [6, 4]},
                        "down": {"uv": [5, 0], "uv_size": [6, 4]},
                    }
                )
                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": [
                        {"origin": org, "size": sz, "uv": box_uv(sz[0], int(arm_h), sz[2], 5, v_off)},
                        {"origin": b_org, "size": b_sz, "uv": b_uv},
                    ],
                })
    return bones


def scaffold_third_party(
    vanilla_id,
    category,
    material_group,
    texture_key,
    bp_dir,
    rp_dir,
    sound=None,
    stained=False,
    top_texture=None,
):
    if ":" not in vanilla_id:
        raise ValueError("vanilla_id must be namespaced (e.g. mymod:ruby_fence)")
    ns, short_name = vanilla_id.split(":", 1)

    if category == "fence":
        y_col, y_clip, post_hw, arm_hw = 1.5, 1.0, 0.125, 0.0625
        destroy_time, exp_res = 2.0, 3.0
        render_layer, no_crop, use_ao = "opaque", False, True
        default_sound = "wood"
    elif category == "pane":
        y_col, y_clip, post_hw, arm_hw = 1.0, 1.0, 0.0625, 0.0625
        destroy_time, exp_res = 0.3, 0.3
        render_layer = "blend" if stained else "optionalAlpha"
        no_crop, use_ao = False, True
        default_sound = "glass"
    elif category == "bars":
        y_col, y_clip, post_hw, arm_hw = 1.0, 1.0, 0.0625, 0.0625
        destroy_time, exp_res = 5.0, 6.0
        render_layer, no_crop, use_ao = "optionalAlpha", False, True
        default_sound = "metal"
    elif category == "wall":
        y_col, y_clip, post_hw, arm_hw = 1.5, 1.0, 0.25, 0.1875
        destroy_time, exp_res = 2.0, 6.0
        render_layer, no_crop, use_ao = "opaque", False, True
        default_sound = "stone"
    else:
        raise ValueError("Unsupported category: %s" % category)

    block_sound = sound or default_sound
    variants = {}
    conn_list = [vanilla_id] + ["%s:%s_%s" % (ns, short_name, s) for s in VARIANT_ANGLES]

    textures = [texture_key]
    has_top_tex = False
    if category == "pane" and top_texture and top_texture != texture_key:
        textures.append(top_texture)
        has_top_tex = True

    blocks_json_path = os.path.join(rp_dir, "blocks.json")
    if os.path.exists(blocks_json_path):
        with open(blocks_json_path, "r", encoding="utf-8") as f:
            blocks_json = json.load(f)
    else:
        blocks_json = {"format_version": [1, 1, 0]}

    for suffix, angles in VARIANT_ANGLES.items():
        ident = "%s:%s_%s" % (ns, short_name, suffix)
        file_stem = "%s_%s" % (short_name, suffix)
        variants[suffix] = ident

        model = {
            "format_version": "1.13.0",
            "netease:block_geometry": {
                "description": {
                    "identifier": ident,
                    "textures": textures,
                    "use_ao": use_ao,
                },
                "bones": build_model_bones(category, angles, has_top_tex=has_top_tex, suffix=suffix),
            },
        }
        write_json(os.path.join(rp_dir, "models", "netease_block", file_stem + ".json"), model)
        blocks_json[ident] = {"netease_model": ident, "sound": block_sound}

        components = {
            "minecraft:destroy_time": {"value": destroy_time},
            "minecraft:explosion_resistance": {"value": exp_res},
            "minecraft:block_light_absorption": {"value": 0},
            "minecraft:loot": {"table": "loot_tables/empty.json"},
            "netease:solid": {"value": False},
            "netease:pathable": {"value": False},
            "netease:render_layer": {"value": render_layer},
            "netease:water_source": {"value": True},
            "netease:face_directional": {"type": "direction"},
            "netease:neighborchanged_sendto_script": {"value": True},
            "netease:connection": {"blocks": conn_list},
            "netease:aabb": build_aabb(angles, y_col, y_clip, post_hw, arm_hw, steps=32),
        }
        if no_crop:
            components["netease:no_crop_face_block"] = {}

        write_json(
            os.path.join(bp_dir, "netease_blocks", file_stem + ".json"),
            {
                "format_version": "1.10.0",
                "minecraft:block": {
                    "description": {
                        "identifier": ident,
                        "register_to_create_menu": False,
                        "register_to_creative_menu": False,
                        "category": "none",
                        "menu_category": {"category": "none"},
                    },
                    "components": components,
                },
            },
        )

    write_json(blocks_json_path, blocks_json)

    snippet = '''# -*- coding: utf-8 -*-
# Copy into your ServerSystem to register {vanilla_id} with DiagonalBlocks.
import mod.server.extraServerApi as serverApi

DIAG_CFG = {{
    "vanilla_id": "{vanilla_id}",
    "category": "{category}",
    "material_group": "{material_group}",
    "variants": {variants_json},
}}


def register_with_diagblocks(server_sys):
    diag = serverApi.GetSystem("diagblocks", "DiagBlocksServerSystem")
    if diag is not None:
        return diag.RegisterBlock(DIAG_CFG)
    server_sys.ListenForEvent(
        "diagblocks", "DiagBlocksServerSystem", "DiagBlocksReady",
        server_sys, lambda _args: _on_diag_ready()
    )
    return (True, "DEFERRED")


def _on_diag_ready():
    diag = serverApi.GetSystem("diagblocks", "DiagBlocksServerSystem")
    if diag is not None:
        diag.RegisterBlock(DIAG_CFG)
'''.format(
        vanilla_id=vanilla_id,
        category=category,
        material_group=material_group,
        variants_json=json.dumps(variants, ensure_ascii=False, indent=8),
    )

    snippet_path = os.path.join(bp_dir, "diagblocks_register_%s.py" % short_name)
    os.makedirs(os.path.dirname(snippet_path), exist_ok=True)
    with open(snippet_path, "w", encoding="utf-8") as f:
        f.write(snippet)

    print("Scaffolded 5-state diagonal assets for %s -> %s" % (vanilla_id, bp_dir))
    return variants


def main():
    parser = argparse.ArgumentParser(description="Scaffold 5-state diagonal assets for a third-party block")
    parser.add_argument("--vanilla-id", required=True, help="e.g. mymod:ruby_fence")
    parser.add_argument("--category", required=True, choices=["fence", "pane", "bars", "wall"])
    parser.add_argument("--material-group", required=True, help="e.g. wood, nether_brick, glass_pane, metal_bars, stone_wall")
    parser.add_argument("--texture", required=True, help="terrain_texture key")
    parser.add_argument("--top-texture", default=None, help="optional top-edge terrain_texture key (pane)")
    parser.add_argument("--bp-dir", required=True, help="Target behavior pack directory")
    parser.add_argument("--rp-dir", required=True, help="Target resource pack directory")
    parser.add_argument("--sound", default=None)
    parser.add_argument("--stained", action="store_true")
    args = parser.parse_args()

    scaffold_third_party(
        vanilla_id=args.vanilla_id,
        category=args.category,
        material_group=args.material_group,
        texture_key=args.texture,
        bp_dir=args.bp_dir,
        rp_dir=args.rp_dir,
        sound=args.sound,
        stained=args.stained,
        top_texture=args.top_texture,
    )


if __name__ == "__main__":
    main()

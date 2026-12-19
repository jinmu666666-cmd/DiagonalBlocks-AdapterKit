#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DiagonalBlocks Standalone Third-Party Scaffold Tool (Pure Python 3 Stdlib)
Generates full v1.5.0 diagonal BP block definitions (12 variants for fence/pane/bars,
26 variants for wall including diag0, *_iso, diag0_flat, *_tall), RP block geometry
models, blocks.json entries, loot_tables/empty.json, and a Python 2.7 ModSDK
registration snippet for any third-party mod's custom fence / pane / bars / wall block.
Zero dependency on DiagonalBlocks internal source code.
"""

import argparse
import json
import os

DIAG_LEN = 11.314  # > 8*sqrt(2) (11.3137085) to prevent sub-pixel diagonal corner seams

# Canonical 6-state normal variants + 6 isolated (*_iso) variants = 12 per block
# Verified in NetEase 3.10: +45 = NE, +135 = SE, +225 = SW, -45 = NW
VARIANT_ANGLES = {
    "diag0": [],
    "diag1": [45],
    "diag2l": [45, 135],
    "diag2i": [45, 225],
    "diag3": [45, 135, 225],
    "diag4": [45, 135, 225, -45],
}

ALL_VARIANTS = (
    [(suf, angs, False) for suf, angs in VARIANT_ANGLES.items()]
    + [(suf + "_iso", angs, True) for suf, angs in VARIANT_ANGLES.items()]
)

VANILLA_WOOD_FENCES = (
    "minecraft:oak_fence", "minecraft:spruce_fence", "minecraft:birch_fence",
    "minecraft:jungle_fence", "minecraft:acacia_fence", "minecraft:dark_oak_fence",
    "minecraft:mangrove_fence", "minecraft:cherry_fence", "minecraft:bamboo_fence",
    "minecraft:crimson_fence", "minecraft:warped_fence", "minecraft:pale_oak_fence",
)

VANILLA_NETHER_FENCES = ("minecraft:nether_brick_fence",)

WOOD_FENCE_GATES = (
    "minecraft:fence_gate", "minecraft:spruce_fence_gate", "minecraft:birch_fence_gate",
    "minecraft:jungle_fence_gate", "minecraft:acacia_fence_gate", "minecraft:dark_oak_fence_gate",
    "minecraft:mangrove_fence_gate", "minecraft:cherry_fence_gate", "minecraft:bamboo_fence_gate",
    "minecraft:crimson_fence_gate", "minecraft:warped_fence_gate", "minecraft:pale_oak_fence_gate",
)

VANILLA_GLASS_PANES = (
    "minecraft:glass_pane",
    "minecraft:white_stained_glass_pane", "minecraft:orange_stained_glass_pane",
    "minecraft:magenta_stained_glass_pane", "minecraft:light_blue_stained_glass_pane",
    "minecraft:yellow_stained_glass_pane", "minecraft:lime_stained_glass_pane",
    "minecraft:pink_stained_glass_pane", "minecraft:gray_stained_glass_pane",
    "minecraft:light_gray_stained_glass_pane", "minecraft:cyan_stained_glass_pane",
    "minecraft:purple_stained_glass_pane", "minecraft:blue_stained_glass_pane",
    "minecraft:brown_stained_glass_pane", "minecraft:green_stained_glass_pane",
    "minecraft:red_stained_glass_pane", "minecraft:black_stained_glass_pane",
)

VANILLA_METAL_BARS = (
    "minecraft:iron_bars",
    "minecraft:copper_bars", "minecraft:exposed_copper_bars",
    "minecraft:weathered_copper_bars", "minecraft:oxidized_copper_bars",
    "minecraft:waxed_copper_bars", "minecraft:waxed_exposed_copper_bars",
    "minecraft:waxed_weathered_copper_bars", "minecraft:waxed_oxidized_copper_bars",
)

VANILLA_STONE_WALLS = (
    "minecraft:cobblestone_wall", "minecraft:mossy_cobblestone_wall",
    "minecraft:granite_wall", "minecraft:diorite_wall", "minecraft:andesite_wall",
    "minecraft:sandstone_wall", "minecraft:red_sandstone_wall", "minecraft:brick_wall",
    "minecraft:stone_brick_wall", "minecraft:mossy_stone_brick_wall",
    "minecraft:nether_brick_wall", "minecraft:red_nether_brick_wall",
    "minecraft:end_stone_brick_wall", "minecraft:prismarine_wall",
    "minecraft:blackstone_wall", "minecraft:polished_blackstone_wall",
    "minecraft:polished_blackstone_brick_wall",
    "minecraft:cobbled_deepslate_wall", "minecraft:polished_deepslate_wall",
    "minecraft:deepslate_tile_wall", "minecraft:deepslate_brick_wall",
    "minecraft:mud_brick_wall", "minecraft:tuff_wall", "minecraft:polished_tuff_wall",
    "minecraft:tuff_brick_wall", "minecraft:resin_brick_wall",
)

VANILLA_GLASS_BLOCKS = (
    "minecraft:black_stained_glass", "minecraft:blue_stained_glass",
    "minecraft:brown_stained_glass", "minecraft:cyan_stained_glass",
    "minecraft:glass", "minecraft:gray_stained_glass",
    "minecraft:green_stained_glass", "minecraft:light_blue_stained_glass",
    "minecraft:light_gray_stained_glass", "minecraft:lime_stained_glass",
    "minecraft:magenta_stained_glass", "minecraft:orange_stained_glass",
    "minecraft:pink_stained_glass", "minecraft:purple_stained_glass",
    "minecraft:red_stained_glass", "minecraft:tinted_glass",
    "minecraft:white_stained_glass", "minecraft:yellow_stained_glass",
)

VANILLA_SOLID_BLOCKS = (
    "minecraft:grass_block", "minecraft:planks", "minecraft:acacia_log",
    "minecraft:acacia_planks", "minecraft:acacia_wood",
    "minecraft:amethyst_block", "minecraft:ancient_debris",
    "minecraft:andesite", "minecraft:bamboo_block", "minecraft:bamboo_mosaic",
    "minecraft:barrel", "minecraft:basalt", "minecraft:bedrock",
    "minecraft:bee_nest", "minecraft:beehive", "minecraft:birch_log",
    "minecraft:birch_planks", "minecraft:birch_wood",
    "minecraft:black_concrete", "minecraft:black_concrete_powder",
    "minecraft:black_glazed_terracotta", "minecraft:black_terracotta",
    "minecraft:black_wool", "minecraft:blackstone", "minecraft:blast_furnace",
    "minecraft:blue_concrete", "minecraft:blue_concrete_powder",
    "minecraft:blue_glazed_terracotta", "minecraft:blue_ice",
    "minecraft:blue_terracotta", "minecraft:blue_wool",
    "minecraft:bone_block", "minecraft:brain_coral_block",
    "minecraft:brick_block", "minecraft:brown_concrete",
    "minecraft:brown_concrete_powder", "minecraft:brown_glazed_terracotta",
    "minecraft:brown_mushroom_block", "minecraft:brown_terracotta",
    "minecraft:brown_wool", "minecraft:bubble_coral_block",
    "minecraft:calcite", "minecraft:cartography_table",
    "minecraft:cherry_log", "minecraft:cherry_planks",
    "minecraft:cherry_wood", "minecraft:chiseled_bookshelf",
    "minecraft:chiseled_copper", "minecraft:chiseled_deepslate",
    "minecraft:chiseled_nether_bricks",
    "minecraft:chiseled_polished_blackstone",
    "minecraft:chiseled_quartz_block", "minecraft:chiseled_red_sandstone",
    "minecraft:chiseled_resin_bricks", "minecraft:chiseled_sandstone",
    "minecraft:chiseled_stone_bricks", "minecraft:chiseled_tuff",
    "minecraft:chiseled_tuff_bricks", "minecraft:clay",
    "minecraft:coal_block", "minecraft:coal_ore", "minecraft:coarse_dirt",
    "minecraft:cobbled_deepslate", "minecraft:cobblestone",
    "minecraft:concretePowder", "minecraft:copper_block",
    "minecraft:copper_bulb", "minecraft:copper_ore",
    "minecraft:cracked_deepslate_bricks", "minecraft:cracked_deepslate_tiles",
    "minecraft:cracked_nether_bricks",
    "minecraft:cracked_polished_blackstone_bricks",
    "minecraft:cracked_stone_bricks", "minecraft:crafter",
    "minecraft:crafting_table", "minecraft:creaking_heart",
    "minecraft:crimson_planks", "minecraft:crying_obsidian",
    "minecraft:cut_copper", "minecraft:cut_red_sandstone",
    "minecraft:cut_sandstone", "minecraft:cyan_concrete",
    "minecraft:cyan_concrete_powder", "minecraft:cyan_glazed_terracotta",
    "minecraft:cyan_terracotta", "minecraft:cyan_wool",
    "minecraft:dark_oak_log", "minecraft:dark_oak_planks",
    "minecraft:dark_oak_wood", "minecraft:dark_prismarine",
    "minecraft:dead_brain_coral_block", "minecraft:dead_bubble_coral_block",
    "minecraft:dead_fire_coral_block", "minecraft:dead_horn_coral_block",
    "minecraft:dead_tube_coral_block", "minecraft:deepslate",
    "minecraft:deepslate_bricks", "minecraft:deepslate_coal_ore",
    "minecraft:deepslate_copper_ore", "minecraft:deepslate_diamond_ore",
    "minecraft:deepslate_emerald_ore", "minecraft:deepslate_gold_ore",
    "minecraft:deepslate_iron_ore", "minecraft:deepslate_lapis_ore",
    "minecraft:deepslate_redstone_ore", "minecraft:deepslate_tiles",
    "minecraft:deprecated_purpur_block_1",
    "minecraft:deprecated_purpur_block_2", "minecraft:diamond_block",
    "minecraft:diamond_ore", "minecraft:diorite", "minecraft:dirt",
    "minecraft:dirt_with_roots", "minecraft:dispenser",
    "minecraft:dried_kelp_block", "minecraft:dripstone_block",
    "minecraft:dropper", "minecraft:emerald_block", "minecraft:emerald_ore",
    "minecraft:end_bricks", "minecraft:end_stone",
    "minecraft:exposed_chiseled_copper", "minecraft:exposed_copper",
    "minecraft:exposed_copper_bulb", "minecraft:exposed_cut_copper",
    "minecraft:fire_coral_block", "minecraft:fletching_table",
    "minecraft:furnace", "minecraft:gilded_blackstone",
    "minecraft:glowingobsidian", "minecraft:glowstone",
    "minecraft:gold_block", "minecraft:gold_ore", "minecraft:granite",
    "minecraft:gravel", "minecraft:gray_concrete",
    "minecraft:gray_concrete_powder", "minecraft:gray_glazed_terracotta",
    "minecraft:gray_terracotta", "minecraft:gray_wool",
    "minecraft:green_concrete", "minecraft:green_concrete_powder",
    "minecraft:green_glazed_terracotta", "minecraft:green_terracotta",
    "minecraft:green_wool", "minecraft:hardened_clay", "minecraft:hay_block",
    "minecraft:honey_block", "minecraft:honeycomb_block",
    "minecraft:horn_coral_block", "minecraft:infested_chiseled_stone_bricks",
    "minecraft:infested_cobblestone",
    "minecraft:infested_cracked_stone_bricks", "minecraft:infested_deepslate",
    "minecraft:infested_mossy_stone_bricks", "minecraft:infested_stone",
    "minecraft:infested_stone_bricks", "minecraft:iron_block",
    "minecraft:iron_ore", "minecraft:jukebox", "minecraft:jungle_log",
    "minecraft:jungle_planks", "minecraft:jungle_wood",
    "minecraft:lapis_block", "minecraft:lapis_ore",
    "minecraft:light_blue_concrete", "minecraft:light_blue_concrete_powder",
    "minecraft:light_blue_glazed_terracotta",
    "minecraft:light_blue_terracotta", "minecraft:light_blue_wool",
    "minecraft:light_gray_concrete", "minecraft:light_gray_concrete_powder",
    "minecraft:light_gray_terracotta", "minecraft:light_gray_wool",
    "minecraft:lime_concrete", "minecraft:lime_concrete_powder",
    "minecraft:lime_glazed_terracotta", "minecraft:lime_terracotta",
    "minecraft:lime_wool", "minecraft:lit_blast_furnace",
    "minecraft:lit_deepslate_redstone_ore", "minecraft:lit_furnace",
    "minecraft:lit_redstone_lamp", "minecraft:lit_redstone_ore",
    "minecraft:lit_smoker", "minecraft:lodestone", "minecraft:loom",
    "minecraft:magenta_concrete", "minecraft:magenta_concrete_powder",
    "minecraft:magenta_glazed_terracotta", "minecraft:magenta_terracotta",
    "minecraft:magenta_wool", "minecraft:magma", "minecraft:mangrove_log",
    "minecraft:mangrove_planks", "minecraft:mangrove_wood",
    "minecraft:moss_block", "minecraft:mossy_cobblestone",
    "minecraft:mossy_stone_bricks", "minecraft:mud", "minecraft:mud_bricks",
    "minecraft:muddy_mangrove_roots", "minecraft:mushroom_stem",
    "minecraft:mycelium", "minecraft:nether_brick",
    "minecraft:nether_gold_ore", "minecraft:nether_wart_block",
    "minecraft:netherite_block", "minecraft:netherrack",
    "minecraft:noteblock", "minecraft:oak_log", "minecraft:oak_planks",
    "minecraft:oak_wood", "minecraft:observer", "minecraft:obsidian",
    "minecraft:ochre_froglight", "minecraft:orange_concrete",
    "minecraft:orange_concrete_powder", "minecraft:orange_glazed_terracotta",
    "minecraft:orange_terracotta", "minecraft:orange_wool",
    "minecraft:oxidized_chiseled_copper", "minecraft:oxidized_copper",
    "minecraft:oxidized_copper_bulb", "minecraft:oxidized_cut_copper",
    "minecraft:packed_ice", "minecraft:packed_mud",
    "minecraft:pale_moss_block", "minecraft:pale_oak_log",
    "minecraft:pale_oak_planks", "minecraft:pale_oak_wood",
    "minecraft:pearlescent_froglight", "minecraft:pink_concrete",
    "minecraft:pink_concrete_powder", "minecraft:pink_glazed_terracotta",
    "minecraft:pink_terracotta", "minecraft:pink_wool", "minecraft:piston",
    "minecraft:podzol", "minecraft:polished_andesite",
    "minecraft:polished_basalt", "minecraft:polished_blackstone",
    "minecraft:polished_blackstone_bricks", "minecraft:polished_deepslate",
    "minecraft:polished_diorite", "minecraft:polished_granite",
    "minecraft:polished_tuff", "minecraft:prismarine",
    "minecraft:prismarine_bricks", "minecraft:purple_concrete",
    "minecraft:purple_concrete_powder", "minecraft:purple_glazed_terracotta",
    "minecraft:purple_terracotta", "minecraft:purple_wool",
    "minecraft:purpur_block", "minecraft:purpur_pillar",
    "minecraft:quartz_block", "minecraft:quartz_bricks",
    "minecraft:quartz_ore", "minecraft:quartz_pillar",
    "minecraft:raw_copper_block", "minecraft:raw_gold_block",
    "minecraft:raw_iron_block", "minecraft:red_concrete",
    "minecraft:red_concrete_powder", "minecraft:red_glazed_terracotta",
    "minecraft:red_mushroom_block", "minecraft:red_nether_brick",
    "minecraft:red_sand", "minecraft:red_sandstone",
    "minecraft:red_terracotta", "minecraft:red_wool",
    "minecraft:redstone_block", "minecraft:redstone_lamp",
    "minecraft:redstone_ore", "minecraft:reinforced_deepslate",
    "minecraft:resin_block", "minecraft:resin_bricks",
    "minecraft:respawn_anchor", "minecraft:sand", "minecraft:sandstone",
    "minecraft:sculk", "minecraft:sculk_catalyst", "minecraft:sea_lantern",
    "minecraft:shroomlight", "minecraft:silver_glazed_terracotta",
    "minecraft:slime", "minecraft:smithing_table", "minecraft:smoker",
    "minecraft:smooth_basalt", "minecraft:smooth_quartz",
    "minecraft:smooth_red_sandstone", "minecraft:smooth_sandstone",
    "minecraft:smooth_stone", "minecraft:snow", "minecraft:soul_sand",
    "minecraft:soul_soil", "minecraft:sponge", "minecraft:spruce_log",
    "minecraft:spruce_planks", "minecraft:spruce_wood",
    "minecraft:sticky_piston", "minecraft:stone", "minecraft:stone_bricks",
    "minecraft:stripped_acacia_log", "minecraft:stripped_acacia_wood",
    "minecraft:stripped_bamboo_block", "minecraft:stripped_birch_log",
    "minecraft:stripped_birch_wood", "minecraft:stripped_cherry_log",
    "minecraft:stripped_cherry_wood", "minecraft:stripped_crimson_hyphae",
    "minecraft:stripped_crimson_stem", "minecraft:stripped_dark_oak_log",
    "minecraft:stripped_dark_oak_wood", "minecraft:stripped_jungle_log",
    "minecraft:stripped_jungle_wood", "minecraft:stripped_mangrove_log",
    "minecraft:stripped_mangrove_wood", "minecraft:stripped_oak_log",
    "minecraft:stripped_oak_wood", "minecraft:stripped_pale_oak_log",
    "minecraft:stripped_pale_oak_wood", "minecraft:stripped_spruce_log",
    "minecraft:stripped_spruce_wood", "minecraft:stripped_warped_hyphae",
    "minecraft:stripped_warped_stem", "minecraft:suspicious_gravel",
    "minecraft:suspicious_sand", "minecraft:target", "minecraft:tnt",
    "minecraft:tube_coral_block", "minecraft:tuff", "minecraft:tuff_bricks",
    "minecraft:verdant_froglight", "minecraft:warped_planks",
    "minecraft:warped_wart_block", "minecraft:waxed_chiseled_copper",
    "minecraft:waxed_copper", "minecraft:waxed_copper_bulb",
    "minecraft:waxed_cut_copper", "minecraft:waxed_exposed_chiseled_copper",
    "minecraft:waxed_exposed_copper", "minecraft:waxed_exposed_copper_bulb",
    "minecraft:waxed_exposed_cut_copper",
    "minecraft:waxed_oxidized_chiseled_copper",
    "minecraft:waxed_oxidized_copper", "minecraft:waxed_oxidized_copper_bulb",
    "minecraft:waxed_oxidized_cut_copper",
    "minecraft:waxed_weathered_chiseled_copper",
    "minecraft:waxed_weathered_copper",
    "minecraft:waxed_weathered_copper_bulb",
    "minecraft:waxed_weathered_cut_copper",
    "minecraft:weathered_chiseled_copper", "minecraft:weathered_copper",
    "minecraft:weathered_copper_bulb", "minecraft:weathered_cut_copper",
    "minecraft:wet_sponge", "minecraft:white_concrete",
    "minecraft:white_concrete_powder", "minecraft:white_glazed_terracotta",
    "minecraft:white_terracotta", "minecraft:white_wool",
    "minecraft:yellow_concrete", "minecraft:yellow_concrete_powder",
    "minecraft:yellow_glazed_terracotta", "minecraft:yellow_terracotta",
    "minecraft:yellow_wool",
)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def box_uv(x_size, y_size, z_size, u_off=0, v_off=0, texture=None, rot_sides=0, rot_caps=0):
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
        "up": f(u_off, v_off, w, l, rot=rot_caps),
        "down": f(u_off, v_off, w, l, rot=rot_caps),
    }


def build_aabb(angles, y_max_col, y_max_clip, post_hw, arm_hw=None, steps=12, is_iso=False, is_flat=False, has_post=True):
    """
    Build multi-box stepped AABB (steps=12 -> ~0.0417 block/step)
    for diagonal arms + 4 conditional orthogonal arms, using projected box_hw = arm_hw * 0.7071.
    """
    if arm_hw is None:
        arm_hw = post_hw
    if is_flat:
        return {
            "collision": [{"min": [round(0.5 - arm_hw, 4), 0.0, 0.0], "max": [round(0.5 + arm_hw, 4), y_max_col, 1.0]}],
            "clip": [{"min": [round(0.5 - arm_hw, 4), 0.0, 0.0], "max": [round(0.5 + arm_hw, 4), y_max_clip, 1.0]}],
        }
    col = []
    clip = []
    if has_post:
        col.append({"min": [round(0.5 - post_hw, 4), 0.0, round(0.5 - post_hw, 4)],
                    "max": [round(0.5 + post_hw, 4), y_max_col, round(0.5 + post_hw, 4)]})
        clip.append({"min": [round(0.5 - post_hw, 4), 0.0, round(0.5 - post_hw, 4)],
                     "max": [round(0.5 + post_hw, 4), y_max_clip, round(0.5 + post_hw, 4)]})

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


def _no_west(uv_dict):
    uv_dict.pop("west", None)
    return uv_dict


def build_model_bones(category, angles, has_top_tex=False, suffix="diag1", is_iso=False, is_stained=False):
    bones = []
    is_tall = suffix.endswith("_tall")
    non_tall_suf = suffix[:-5] if is_tall else suffix
    base_suffix = non_tall_suf[:-4] if non_tall_suf.endswith("_iso") else non_tall_suf
    if category == "fence":
        bones.append({
            "name": "post",
            "pivot": [-8, 0, 8],
            "cubes": [{"origin": [-10, 0, 6], "size": [4, 16, 4], "uv": box_uv(4, 16, 4, 6, 0)}],
        })
        x_rail = round(-8.0 - DIAG_LEN, 4)
        rail_len = round(-9.8 - x_rail, 4)
        x_cap = round(x_rail + 0.02, 4)
        for idx, ang in enumerate(angles):
            bones.append({
                "name": "diag_%d" % idx,
                "pivot": [-8, 0, 8],
                "rotation": [0, ang - 90, 0],
                "cubes": [
                    {"origin": [x_rail, 12, 7], "size": [rail_len, 3, 2], "uv": _no_west(box_uv(9, 3, 2, 2, 1))},
                    {"origin": [x_rail, 6, 7], "size": [rail_len, 3, 2], "uv": _no_west(box_uv(9, 3, 2, 2, 7))},
                    {"origin": [x_cap, 12.002, 7.002], "size": [0.02, 2.996, 1.996], "uv": {"west": {"uv": [2, 1], "uv_size": [2, 3]}}},
                    {"origin": [x_cap, 6.002, 7.002], "size": [0.02, 2.996, 1.996], "uv": {"west": {"uv": [2, 7], "uv_size": [2, 3]}}},
                ],
            })
        if not is_iso:
            ortho_specs = [
                ("north_arm", "query.is_connect(2)", [-9, 12.004, 0], [2, 2.992, 6], [-9, 6.004, 0], [2, 2.992, 6], 90),
                ("south_arm", "query.is_connect(3)", [-9, 12.004, 10], [2, 2.992, 6], [-9, 6.004, 10], [2, 2.992, 6], 90),
                ("west_arm", "query.is_connect(4)", [-6, 12.008, 7], [6, 2.984, 2], [-6, 6.008, 7], [6, 2.984, 2], 0),
                ("east_arm", "query.is_connect(5)", [-16, 12.008, 7], [6, 2.984, 2], [-16, 6.008, 7], [6, 2.984, 2], 0),
            ]
            for bname, cond, o1, s1, o2, s2, rot_c in ortho_specs:
                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": [
                        {"origin": o1, "size": s1, "uv": box_uv(s1[0], 3, s1[2], 2, 1, rot_caps=rot_c)},
                        {"origin": o2, "size": s2, "uv": box_uv(s2[0], 3, s2[2], 2, 7, rot_caps=rot_c)},
                    ],
                })
    elif category == "pane":
        top_tex = 1 if has_top_tex else 0

        def _pane_slice_bones(base_name, cond_prefix, rot_y, cubes_spec):
            mid_cubes, top_rim_cubes, top_fill_cubes, bot_rim_cubes, bot_fill_cubes = [], [], [], [], []
            for org, sz, side_faces, side_u, cap_uv_up, cap_uv_dn in cubes_spec:
                ox, oy, oz = org
                sx, sy, sz_z = sz
                y_bot_h = round(1.0 - oy, 4)
                y_top_h = round(1.0 - oy, 4)

                su_w = 2 if side_u == 7 else 6
                mid_uv = {fn: {"uv": [side_u, 5], "uv_size": [su_w, 6], "texture": 0} for fn in side_faces}
                mid_cubes.append({"origin": [ox, 1.0, oz], "size": [sx, 14.0, sz_z], "uv": mid_uv})

                tr_uv = {fn: {"uv": [side_u, 0], "uv_size": [su_w, 1], "texture": 0} for fn in side_faces}
                if cap_uv_up is not None:
                    tr_uv["up"] = cap_uv_up
                top_rim_cubes.append({"origin": [ox, 15.0, oz], "size": [sx, y_top_h, sz_z], "uv": tr_uv})

                tf_uv = {fn: {"uv": [side_u, 5], "uv_size": [su_w, 1], "texture": 0} for fn in side_faces}
                top_fill_cubes.append({"origin": [ox, 15.0, oz], "size": [sx, y_top_h, sz_z], "uv": tf_uv})

                br_uv = {fn: {"uv": [side_u, 15], "uv_size": [su_w, 1], "texture": 0} for fn in side_faces}
                if cap_uv_dn is not None:
                    br_uv["down"] = cap_uv_dn
                bot_rim_cubes.append({"origin": [ox, oy, oz], "size": [sx, y_bot_h, sz_z], "uv": br_uv})

                bf_uv = {fn: {"uv": [side_u, 5], "uv_size": [su_w, 1], "texture": 0} for fn in side_faces}
                bot_fill_cubes.append({"origin": [ox, oy, oz], "size": [sx, y_bot_h, sz_z], "uv": bf_uv})

            def _mk_bone(bname, en_expr, c_list):
                b = {"name": bname, "pivot": [-8, 0, 8], "cubes": c_list}
                if rot_y is not None:
                    b["rotation"] = [0, rot_y, 0]
                if en_expr:
                    b["enable"] = en_expr
                return b

            en_mid = cond_prefix if cond_prefix else None
            en_tr = ("%s && !query.is_connect(1)" % cond_prefix) if cond_prefix else "!query.is_connect(1)"
            en_tf = ("%s && query.is_connect(1)" % cond_prefix) if cond_prefix else "query.is_connect(1)"
            en_br = ("%s && !query.is_connect(0)" % cond_prefix) if cond_prefix else "!query.is_connect(0)"
            en_bf = ("%s && query.is_connect(0)" % cond_prefix) if cond_prefix else "query.is_connect(0)"
            return [
                _mk_bone(base_name, en_mid, mid_cubes),
                _mk_bone(base_name + "_top_rim", en_tr, top_rim_cubes),
                _mk_bone(base_name + "_top_fill", en_tf, top_fill_cubes),
                _mk_bone(base_name + "_bot_rim", en_br, bot_rim_cubes),
                _mk_bone(base_name + "_bot_fill", en_bf, bot_fill_cubes),
            ]

        if base_suffix != "diag2i":
            post_rot = None if base_suffix == "diag0" else 45
            bones.extend(_pane_slice_bones(
                "post", None, post_rot,
                [(
                    [-9.0, 0.0, 7.0], [2.0, 16.0, 2.0],
                    ("north", "south", "east", "west"), 7,
                    {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                    {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                )],
            ))
            def _emit_pane_end(ename, econd, eorg, esz, cap_f, side_fs, rot_y=None):
                def _mk_end(suf_end, extra_cond, oy, sy, v_cap, v_side):
                    e_uv = {cap_f: {"uv": [7, v_cap], "uv_size": [2, sy], "texture": top_tex}}
                    for sf in side_fs:
                        e_uv[sf] = {"uv": [0, v_side], "uv_size": [1, sy], "texture": 0}
                    b = {
                        "name": ename + suf_end,
                        "pivot": [-8, 0, 8],
                        "enable": ("%s && %s" % (econd, extra_cond)) if extra_cond else econd,
                        "cubes": [{"origin": [eorg[0], oy, eorg[2]], "size": [esz[0], sy, esz[2]], "uv": e_uv}],
                    }
                    if rot_y is not None:
                        b["rotation"] = [0, rot_y, 0]
                    return b

                bones.append(_mk_end("", None, 1.0, 14.0, 1, 1))
                bones.append(_mk_end("_top", "query.is_connect(1)", 15.0, 1.0, 0, 0))
                bones.append(_mk_end("_bot", "query.is_connect(0)", 0.0, 1.0, 15, 15))

            if not is_iso and base_suffix == "diag0":
                end_specs = [
                    ("north_end", "!query.is_connect(2) && !query.is_connect(4) && !query.is_connect(5)", [-9.002, 1.0, 6.998], [2.004, 14.0, 1.0], "north", ("east", "west")),
                    ("south_end", "!query.is_connect(3) && !query.is_connect(4) && !query.is_connect(5)", [-9.002, 1.0, 8.002], [2.004, 14.0, 1.0], "south", ("east", "west")),
                    ("west_end", "!query.is_connect(4) && !query.is_connect(2) && !query.is_connect(3)", [-7.998, 1.0, 7.002], [1.0, 14.0, 1.996], "west", ("north", "south")),
                    ("east_end", "!query.is_connect(5) && !query.is_connect(2) && !query.is_connect(3)", [-9.002, 1.0, 7.002], [1.0, 14.0, 1.996], "east", ("north", "south")),
                ]
                for ename, econd, eorg, esz, cap_f, side_fs in end_specs:
                    _emit_pane_end(ename, econd, eorg, esz, cap_f, side_fs)
            elif not is_iso and base_suffix == "diag1":
                _emit_pane_end(
                    "post_diag_end",
                    "!query.is_connect(2) && !query.is_connect(3) && !query.is_connect(4) && !query.is_connect(5)",
                    [-7.998, 1.0, 6.998], [1.0, 14.0, 2.004], "west", ("north", "south"), rot_y=45,
                )

        x_arm = round(-8.0 - DIAG_LEN, 4)
        x_end = -8.0 if base_suffix == "diag2i" else -9.0
        arm_len = round(x_end - x_arm, 4)
        l_uv = max(1, min(16, int(round(arm_len))))

        if base_suffix == "diag2i":
            bones.extend(_pane_slice_bones(
                "diag_0", None, -45,
                [
                    ([x_arm, 0.0, 7.0], [DIAG_LEN, 16.0, 2.0], ("north", "south"), 5, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90}, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90}),
                    ([-8.0, 0.0, 7.0], [DIAG_LEN, 16.0, 2.0], ("north", "south"), 5, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90}, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90}),
                ],
            ))
        else:
            for idx, ang in enumerate(angles):
                bones.extend(_pane_slice_bones(
                    "diag_%d" % idx, None, ang - 90,
                    [([x_arm, 0.0, 7.0], [arm_len, 16.0, 2.0], ("north", "south"), 5, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90}, {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90})],
                ))

        if not is_iso:
            if base_suffix == "diag0":
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-9.0, 0.0, 0.0], [2.0, 16.0, 7.0], None, False),
                    ("south_arm", "query.is_connect(3)", [-9.0, 0.0, 9.0], [2.0, 16.0, 7.0], None, False),
                    ("west_arm", "query.is_connect(4)", [-7.0, 0.0, 7.0], [7.0, 16.0, 2.0], None, True),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 7.0], [7.0, 16.0, 2.0], None, True),
                ]
            else:
                z_in_end = 8.0 if base_suffix == "diag2i" else 7.59
                in_len = round(z_in_end - 5.58, 4)
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-9.0, 0.0, 0.0], [2.0, 16.0, 5.58], ([-9.0, 0.004, 5.58], [2.0, 15.992, in_len]), False),
                    ("south_arm", "query.is_connect(3)", [-9.0, 0.0, 10.42], [2.0, 16.0, 5.58], ([-9.0, 0.004, round(16.0 - z_in_end, 4)], [2.0, 15.992, in_len]), False),
                    ("west_arm", "query.is_connect(4)", [-5.58, 0.0, 7.0], [5.58, 16.0, 2.0], ([round(-z_in_end, 4), 0.008, 7.0], [in_len, 15.984, 2.0]), True),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 7.0], [5.58, 16.0, 2.0], ([-10.42, 0.008, 7.0], [in_len, 15.984, 2.0]), True),
                ]
            for bname, cond, org, sz, bridge, is_x in ortho_specs:
                l_o = max(1, min(16, int(round(sz[0] if is_x else sz[2]))))
                s_faces = ("north", "south") if is_x else ("east", "west")
                cap_up = {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex, "rot": 90} if is_x else {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex}
                cap_dn = dict(cap_up)
                c_specs = [(org, sz, s_faces, 5, cap_up, cap_dn)]
                if bridge is not None:
                    b_org, b_sz = bridge
                    l_br = max(1, min(16, int(round(b_sz[0] if is_x else b_sz[2]))))
                    br_up = {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex, "rot": 90} if is_x else {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex}
                    c_specs.append((b_org, b_sz, s_faces, 5, br_up, dict(br_up)))
                bones.extend(_pane_slice_bones(bname, cond, None, c_specs))
    elif category == "bars":
        top_tex = 0
        if base_suffix != "diag2i":
            post_bone = {
                "name": "post",
                "pivot": [-8, 0, 8],
                "cubes": [{
                    "origin": [-9.0, 0.0, 7.0],
                    "size": [2.0, 16.0, 2.0],
                    "uv": {
                        "north": {"uv": [7, 0], "uv_size": [2, 16], "texture": 0},
                        "south": {"uv": [7, 0], "uv_size": [2, 16], "texture": 0},
                        "east": {"uv": [7, 0], "uv_size": [2, 16], "texture": 0},
                        "west": {"uv": [7, 0], "uv_size": [2, 16], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                        "down": {"uv": [7, 0], "uv_size": [2, 2], "texture": top_tex},
                    },
                }],
            }
            if base_suffix != "diag0":
                post_bone["rotation"] = [0, 45, 0]
            bones.append(post_bone)

        x_arm = round(-8.0 - DIAG_LEN, 4)
        x_end = -8.0 if base_suffix == "diag2i" else -9.0
        arm_len = round(x_end - x_arm, 4)
        l_uv = max(1, min(16, int(round(arm_len))))

        u_a = 1 if category == "pane" else 0
        uw_a = 7 if category == "pane" else 8
        u_b = 8
        uw_b = 7 if category == "pane" else 8

        if base_suffix == "diag2i":
            bones.append({
                "name": "diag_0",
                "pivot": [-8, 0, 8],
                "rotation": [0, -45, 0],
                "cubes": [
                    {
                        "origin": [x_arm, 0.0, 7.0],
                        "size": [DIAG_LEN, 16.0, 2.0],
                        "uv": {
                            "north": {"uv": [u_a, 0], "uv_size": [uw_a, 16], "texture": 0},
                            "south": {"uv": [u_b, 0], "uv_size": [uw_b, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                        },
                    },
                    {
                        "origin": [-8.0, 0.0, 7.0],
                        "size": [DIAG_LEN, 16.0, 2.0],
                        "uv": {
                            "north": {"uv": [u_b, 0], "uv_size": [uw_b, 16], "texture": 0},
                            "south": {"uv": [u_a, 0], "uv_size": [uw_a, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                        },
                    },
                ],
            })
        else:
            for idx, ang in enumerate(angles):
                bones.append({
                    "name": "diag_%d" % idx,
                    "pivot": [-8, 0, 8],
                    "rotation": [0, ang - 90, 0],
                    "cubes": [{
                        "origin": [x_arm, 0.0, 7.0],
                        "size": [arm_len, 16.0, 2.0],
                        "uv": {
                            "north": {"uv": [u_a, 0], "uv_size": [uw_a, 16], "texture": 0},
                            "south": {"uv": [u_b, 0], "uv_size": [uw_b, 16], "texture": 0},
                            "up": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                            "down": {"uv": [7, 0], "uv_size": [2, l_uv], "texture": top_tex, "rot": 90},
                        },
                    }],
                })

        if not is_iso:
            if base_suffix == "diag0":
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-9.0, 0.0, 0.0], [2.0, 16.0, 7.0], None, False, 0, 8),
                    ("south_arm", "query.is_connect(3)", [-9.0, 0.0, 9.0], [2.0, 16.0, 7.0], None, False, 8, 0),
                    ("west_arm", "query.is_connect(4)", [-7.0, 0.0, 7.0], [7.0, 16.0, 2.0], None, True, 0, 8),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 7.0], [7.0, 16.0, 2.0], None, True, 8, 0),
                ]
            else:
                z_in_end = 8.0 if base_suffix == "diag2i" else 7.6
                in_len = round(z_in_end - 5.58, 4)
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-9.0, 0.0, 0.0], [2.0, 16.0, 5.58], ([-9.0, 0.004, 5.58], [2.0, 15.992, in_len]), False, 0, 8),
                    ("south_arm", "query.is_connect(3)", [-9.0, 0.0, 10.42], [2.0, 16.0, 5.58], ([-9.0, 0.004, round(16.0 - z_in_end, 4)], [2.0, 15.992, in_len]), False, 8, 0),
                    ("west_arm", "query.is_connect(4)", [-5.58, 0.0, 7.0], [5.58, 16.0, 2.0], ([round(-z_in_end, 4), 0.008, 7.0], [in_len, 15.984, 2.0]), True, 0, 8),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 7.0], [5.58, 16.0, 2.0], ([-10.42, 0.008, 7.0], [in_len, 15.984, 2.0]), True, 8, 0),
                ]

            def _split_uv(u_val):
                if category == "pane":
                    if u_val == 0:
                        return [1, 0, 5, 16], [6, 0, 2, 16]
                    return [10, 0, 5, 16], [8, 0, 2, 16]
                if u_val == 0:
                    return [0, 0, 6, 16], [6, 0, 2, 16]
                return [10, 0, 6, 16], [8, 0, 2, 16]

            for bname, cond, org, sz, bridge, is_x, u_a, u_b in ortho_specs:
                l_o = max(1, min(16, int(round(sz[0] if is_x else sz[2]))))
                if bridge is not None:
                    ma_uv, ba_uv = _split_uv(u_a)
                    mb_uv, bb_uv = _split_uv(u_b)
                elif category == "pane":
                    ma_uv, ba_uv = ([1, 0, 7, 16] if u_a == 0 else [8, 0, 7, 16]), None
                    mb_uv, bb_uv = ([1, 0, 7, 16] if u_b == 0 else [8, 0, 7, 16]), None
                else:
                    ma_uv, ba_uv = [u_a, 0, 8, 16], None
                    mb_uv, bb_uv = [u_b, 0, 8, 16], None

                if is_x:
                    main_uv = {
                        "north": {"uv": ma_uv[:2], "uv_size": ma_uv[2:], "texture": 0},
                        "south": {"uv": mb_uv[:2], "uv_size": mb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex, "rot": 90},
                        "down": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex, "rot": 90},
                    }
                    if category == "bars":
                        if bname == "west_arm":
                            main_uv["east"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}
                        else:
                            main_uv["west"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}
                else:
                    main_uv = {
                        "east": {"uv": ma_uv[:2], "uv_size": ma_uv[2:], "texture": 0},
                        "west": {"uv": mb_uv[:2], "uv_size": mb_uv[2:], "texture": 0},
                        "up": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex},
                        "down": {"uv": [7, 0], "uv_size": [2, l_o], "texture": top_tex},
                    }
                    if category == "bars":
                        if bname == "north_arm":
                            main_uv["north"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}
                        else:
                            main_uv["south"] = {"uv": [7, 0], "uv_size": [2, 16], "texture": top_tex}

                cubes = [{"origin": org, "size": sz, "uv": main_uv}]
                if bridge is not None:
                    b_org, b_sz = bridge
                    l_br = max(1, min(16, int(round(b_sz[0] if is_x else b_sz[2]))))
                    if is_x:
                        b_uv = {
                            "north": {"uv": ba_uv[:2], "uv_size": ba_uv[2:], "texture": 0},
                            "south": {"uv": bb_uv[:2], "uv_size": bb_uv[2:], "texture": 0},
                            "up": {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex, "rot": 90},
                            "down": {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex, "rot": 90},
                        }
                    else:
                        b_uv = {
                            "east": {"uv": ba_uv[:2], "uv_size": ba_uv[2:], "texture": 0},
                            "west": {"uv": bb_uv[:2], "uv_size": bb_uv[2:], "texture": 0},
                            "up": {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex},
                            "down": {"uv": [7, 6], "uv_size": [2, l_br], "texture": top_tex},
                        }
                    cubes.append({"origin": b_org, "size": b_sz, "uv": b_uv})

                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": cubes,
                })
    elif category == "wall":
        arm_h = 16.0 if is_tall else 14.0
        v_off = 0 if is_tall else 2
        vh = 16 if is_tall else 14

        if base_suffix == "diag0_flat":
            bones.append({
                "name": "flat_body",
                "pivot": [-8, 0, 8],
                "cubes": [{
                    "origin": [-11.0, 0.0, 0.0],
                    "size": [6.0, arm_h, 16.0],
                    "uv": {
                        "east": {"uv": [0, v_off], "uv_size": [16, vh]},
                        "west": {"uv": [0, v_off], "uv_size": [16, vh]},
                        "up": {"uv": [5, 0], "uv_size": [6, 16]},
                        "down": {"uv": [5, 0], "uv_size": [6, 16]},
                    },
                }],
            })
            if is_tall:
                bones.append({
                    "name": "cap_flat",
                    "pivot": [-8, 0, 8],
                    "cubes": [
                        {"origin": [-10.998, 14.0, 0.02], "size": [5.996, 2.0, 0.02], "uv": {"north": {"uv": [5, 0], "uv_size": [6, 2]}}},
                        {"origin": [-10.998, 14.0, 15.96], "size": [5.996, 2.0, 0.02], "uv": {"south": {"uv": [5, 0], "uv_size": [6, 2]}}},
                    ],
                })
            return bones

        if base_suffix != "diag2i":
            bones.append({
                "name": "post",
                "pivot": [-8, 0, 8],
                "cubes": [{"origin": [-12, 0, 4], "size": [8, 16, 8], "uv": box_uv(8, 16, 8, 4, 0)}],
            })
        x_wall = round(-8.0 - DIAG_LEN, 4)
        x_split = -13.6568
        x_inner_end = -10.6568
        x_wall_cap_w = round(x_wall + 0.02, 4)
        x_wall_cap_e = round(-8.0 + DIAG_LEN - 0.04, 4)
        if base_suffix == "diag2i":
            bones.append({
                "name": "diag_0",
                "pivot": [-8, 0, 8],
                "rotation": [0, -45, 0],
                "cubes": [
                    {
                        "origin": [x_wall, 0.0, 5.0],
                        "size": [DIAG_LEN, arm_h, 6.0],
                        "uv": {
                            "north": {"uv": [0, v_off], "uv_size": [11, vh]},
                            "south": {"uv": [5, v_off], "uv_size": [11, vh]},
                            "up": {"uv": [5, 2], "uv_size": [6, 11], "rot": 90},
                            "down": {"uv": [5, 2], "uv_size": [6, 11], "rot": 90},
                        },
                    },
                    {
                        "origin": [-8.0, 0.0, 5.0],
                        "size": [DIAG_LEN, arm_h, 6.0],
                        "uv": {
                            "north": {"uv": [5, v_off], "uv_size": [11, vh]},
                            "south": {"uv": [0, v_off], "uv_size": [11, vh]},
                            "up": {"uv": [5, 2], "uv_size": [6, 11], "rot": 90},
                            "down": {"uv": [5, 2], "uv_size": [6, 11], "rot": 90},
                        },
                    },
                ],
            })
            if is_tall:
                bones.append({
                    "name": "cap_diag_0",
                    "pivot": [-8, 0, 8],
                    "rotation": [0, -45, 0],
                    "cubes": [
                        {"origin": [x_wall_cap_w, 14.0, 5.002], "size": [0.02, 2.0, 5.996], "uv": {"west": {"uv": [5, 0], "uv_size": [6, 2]}}},
                        {"origin": [x_wall_cap_e, 14.0, 5.002], "size": [0.02, 2.0, 5.996], "uv": {"east": {"uv": [5, 0], "uv_size": [6, 2]}}},
                    ],
                })
        else:
            outer_len = round(x_split - x_wall, 4)
            inner_len = round(x_inner_end - x_split, 4)
            for idx, ang in enumerate(angles):
                inner_oy = round(0.010 + 0.002 * idx, 4)
                inner_h = round(arm_h - 2.0 * inner_oy, 4)
                bones.append({
                    "name": "diag_%d" % idx,
                    "pivot": [-8, 0, 8],
                    "rotation": [0, ang - 90, 0],
                    "cubes": [
                        {
                            "origin": [x_wall, 0.0, 5.0],
                            "size": [outer_len, arm_h, 6.0],
                            "uv": {
                                "north": {"uv": [0, v_off], "uv_size": [6, vh]},
                                "south": {"uv": [5, v_off], "uv_size": [6, vh]},
                                "up": {"uv": [5, 2], "uv_size": [6, 6], "rot": 90},
                                "down": {"uv": [5, 2], "uv_size": [6, 6], "rot": 90},
                            },
                        },
                        {
                            "origin": [x_split, inner_oy, 5.0],
                            "size": [inner_len, inner_h, 6.0],
                            "uv": {
                                "north": {"uv": [6, v_off], "uv_size": [3, vh]},
                                "south": {"uv": [11, v_off], "uv_size": [3, vh]},
                                "up": {"uv": [5, 8], "uv_size": [6, 3], "rot": 90},
                                "down": {"uv": [5, 8], "uv_size": [6, 3], "rot": 90},
                            },
                        },
                    ],
                })
                if is_tall:
                    bones.append({
                        "name": "cap_diag_%d" % idx,
                        "pivot": [-8, 0, 8],
                        "rotation": [0, ang - 90, 0],
                        "cubes": [
                            {"origin": [x_wall_cap_w, 14.0, 5.002], "size": [0.02, 2.0, 5.996], "uv": {"west": {"uv": [5, 0], "uv_size": [6, 2]}}},
                        ],
                    })
        if not is_iso:
            if not angles:
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-11.0, 0.0, 0.0], [6.0, arm_h, 4.0], None, False, None),
                    ("south_arm", "query.is_connect(3)", [-11.0, 0.0, 12.0], [6.0, arm_h, 4.0], None, False, None),
                    ("west_arm", "query.is_connect(4)", [-4.0, 0.0, 5.0], [4.0, arm_h, 6.0], None, True, None),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 5.0], [4.0, arm_h, 6.0], None, True, None),
                ]
            else:
                z_end_o = 8.0 if base_suffix == "diag2i" else 4.0
                in_len_o = round(z_end_o - 0.75, 4)
                br_h_z = round(arm_h - 0.008, 4)
                br_h_x = round(arm_h - 0.016, 4)
                ortho_specs = [
                    ("north_arm", "query.is_connect(2)", [-11.0, 0.0, 0.0], [6.0, arm_h, 0.75], ([-11.0, 0.004, 0.75], [6.0, br_h_z, in_len_o]), False, "south"),
                    ("south_arm", "query.is_connect(3)", [-11.0, 0.0, 15.25], [6.0, arm_h, 0.75], ([-11.0, 0.004, round(16.0 - z_end_o, 4)], [6.0, br_h_z, in_len_o]), False, "north"),
                    ("west_arm", "query.is_connect(4)", [-0.75, 0.0, 5.0], [0.75, arm_h, 6.0], ([round(-z_end_o, 4), 0.008, 5.0], [in_len_o, br_h_x, 6.0]), True, "west"),
                    ("east_arm", "query.is_connect(5)", [-16.0, 0.0, 5.0], [0.75, arm_h, 6.0], ([-15.25, 0.008, 5.0], [in_len_o, br_h_x, 6.0]), True, "east"),
                ]
            br_u = 7 if base_suffix == "diag2i" else 3
            for bname, cond, org, sz, bridge, is_x, internal_face in ortho_specs:
                c0_uv = box_uv(sz[0], int(arm_h), sz[2], 5, v_off)
                if internal_face is not None:
                    c0_uv.pop(internal_face, None)
                cubes = [{"origin": org, "size": sz, "uv": c0_uv}]
                if bridge is not None:
                    b_org, b_sz = bridge
                    b_uv = (
                        {
                            "north": {"uv": [6, v_off], "uv_size": [br_u, vh]},
                            "south": {"uv": [6, v_off], "uv_size": [br_u, vh]},
                            "up": {"uv": [6, 0], "uv_size": [br_u, 6]},
                            "down": {"uv": [6, 0], "uv_size": [br_u, 6]},
                        }
                        if is_x
                        else {
                            "east": {"uv": [6, v_off], "uv_size": [br_u, vh]},
                            "west": {"uv": [6, v_off], "uv_size": [br_u, vh]},
                            "up": {"uv": [5, 6], "uv_size": [6, br_u]},
                            "down": {"uv": [5, 6], "uv_size": [6, br_u]},
                        }
                    )
                    cubes.append({"origin": b_org, "size": b_sz, "uv": b_uv})
                bones.append({
                    "name": bname,
                    "pivot": [-8, 0, 8],
                    "enable": cond,
                    "cubes": cubes,
                })
    return bones


def _build_conn_list(vanilla_id, ns, short_name, category, material_group, variants_for_block):
    self_ids = [vanilla_id] + [
        "%s:%s_%s" % (ns, short_name, suf)
        for suf, _angs, is_iso in variants_for_block
        if not is_iso
    ]
    if category == "fence":
        if material_group == "nether_brick":
            return self_ids + list(VANILLA_NETHER_FENCES) + list(VANILLA_SOLID_BLOCKS)
        return self_ids + list(VANILLA_WOOD_FENCES) + list(WOOD_FENCE_GATES) + list(VANILLA_SOLID_BLOCKS)
    if category in ("pane", "bars"):
        return (
            self_ids
            + list(VANILLA_GLASS_PANES)
            + list(VANILLA_METAL_BARS)
            + list(VANILLA_STONE_WALLS)
            + list(VANILLA_GLASS_BLOCKS)
            + list(VANILLA_SOLID_BLOCKS)
        )
    if category == "wall":
        return (
            self_ids
            + list(VANILLA_STONE_WALLS)
            + list(VANILLA_GLASS_PANES)
            + list(VANILLA_METAL_BARS)
            + list(WOOD_FENCE_GATES)
            + list(VANILLA_SOLID_BLOCKS)
        )
    return self_ids + list(VANILLA_SOLID_BLOCKS)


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
        destroy_time = 2.0
        exp_res = 6.0 if material_group == "nether_brick" else 3.0
        render_layer, use_ao = "opaque", True
        default_sound = "wood"
        tier = (
            {"digger": "pickaxe", "destroy_special": True, "level": 0}
            if material_group == "nether_brick"
            else {"digger": "hatchet", "destroy_special": False, "level": 0}
        )
    elif category == "pane":
        y_col, y_clip, post_hw, arm_hw = 1.0, 1.0, 0.0625, 0.0625
        destroy_time, exp_res = 0.3, 0.3
        render_layer = "blend" if stained else "optionalAlpha"
        use_ao = True
        default_sound = "glass"
        tier = None
    elif category == "bars":
        y_col, y_clip, post_hw, arm_hw = 1.0, 1.0, 0.0625, 0.0625
        destroy_time, exp_res = 5.0, 6.0
        render_layer, use_ao = "optionalAlpha", True
        default_sound = "iron"
        tier = {"digger": "pickaxe", "destroy_special": True, "level": 0}
    elif category == "wall":
        y_col, y_clip, post_hw, arm_hw = 1.5, 1.0, 0.25, 0.1875
        destroy_time, exp_res = 2.0, 6.0
        render_layer, use_ao = "opaque", True
        default_sound = "stone"
        tier = {"digger": "pickaxe", "destroy_special": True, "level": 0}
    else:
        raise ValueError("Unsupported category: %s" % category)

    if category == "wall":
        wall_base = list(ALL_VARIANTS) + [("diag0_flat", [], False)]
        variants_for_block = wall_base + [
            (suf + "_tall", angs, iso)
            for suf, angs, iso in wall_base
            if suf != "diag0_iso"
        ]
    else:
        variants_for_block = list(ALL_VARIANTS)

    block_sound = sound or default_sound
    variants = {}
    conn_list = _build_conn_list(vanilla_id, ns, short_name, category, material_group, variants_for_block)

    textures = [texture_key]
    has_top_tex = False
    if category == "pane" and top_texture and top_texture != texture_key:
        textures.append(top_texture)
        has_top_tex = True

    write_json(os.path.join(bp_dir, "loot_tables", "empty.json"), {"pools": []})

    blocks_json_path = os.path.join(rp_dir, "blocks.json")
    if os.path.exists(blocks_json_path):
        with open(blocks_json_path, "r", encoding="utf-8-sig") as f:
            blocks_json = json.load(f)
    else:
        blocks_json = {"format_version": [1, 1, 0]}

    for suffix, angles, is_iso in variants_for_block:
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
                "bones": build_model_bones(
                    category,
                    angles,
                    has_top_tex=has_top_tex,
                    suffix=suffix,
                    is_iso=is_iso,
                    is_stained=(category == "pane" and stained),
                ),
            },
        }
        write_json(os.path.join(rp_dir, "models", "netease_block", file_stem + ".json"), model)
        blocks_json[ident] = {"netease_model": ident, "sound": block_sound}

        is_flat = suffix.startswith("diag0_flat")
        has_post = not (category == "wall" and suffix.startswith("diag2i"))
        eff_clip_y = 0.875 if (category == "wall" and not suffix.endswith("_tall")) else y_clip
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
            "netease:listen_block_remove": {"value": True},
            "netease:connection": {"blocks": [] if (is_iso or is_flat) else conn_list},
            "netease:aabb": build_aabb(
                angles,
                y_col,
                eff_clip_y,
                post_hw,
                arm_hw,
                steps=12,
                is_iso=is_iso,
                is_flat=is_flat,
                has_post=has_post,
            ),
        }
        if tier is not None:
            components["netease:tier"] = tier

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
# Place inside your behavior pack script package (e.g. {ns}_scripts/server/)
# and instantiate DiagBlocksRegistrar(self) in your ServerSystem.__init__.
import mod.server.extraServerApi as serverApi

DIAG_CFG = {{
    "vanilla_id": "{vanilla_id}",
    "category": "{category}",
    "material_group": "{material_group}",
    "variants": {variants_json},
}}


class DiagBlocksRegistrar(object):
    def __init__(self, server_sys):
        self._server_sys = server_sys
        self._registered = False
        server_sys.ListenForEvent(
            "diagblocks",
            "DiagBlocksServerSystem",
            "DiagBlocksReady",
            self,
            self.on_diagblocks_ready
        )
        self.try_register()

    def on_diagblocks_ready(self, _args):
        self.try_register()

    def try_register(self):
        if self._registered:
            return (True, "OK")
        diag = serverApi.GetSystem("diagblocks", "DiagBlocksServerSystem")
        if diag is None:
            return (False, "DEFERRED")
        ok, code = diag.RegisterBlock(DIAG_CFG)
        if ok:
            self._registered = True
        return (ok, code)
'''.format(
        ns=ns,
        vanilla_id=vanilla_id,
        category=category,
        material_group=material_group,
        variants_json=json.dumps(variants, ensure_ascii=False, indent=8),
    )

    snippet_dir = os.path.join(bp_dir, "%s_scripts" % ns, "server")
    os.makedirs(snippet_dir, exist_ok=True)
    snippet_path = os.path.join(snippet_dir, "diagblocks_register_%s.py" % short_name)
    with open(snippet_path, "w", encoding="utf-8") as f:
        f.write(snippet)

    print("Scaffolded %d-state diagonal assets for %s -> %s" % (len(variants), vanilla_id, bp_dir))
    return variants


def main():
    parser = argparse.ArgumentParser(description="Scaffold full v1.5.0 diagonal assets for a third-party block")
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

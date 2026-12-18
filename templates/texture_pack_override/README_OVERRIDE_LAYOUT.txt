将你的自定义原版方块贴图（PNG，单张尺寸 <= 64x64，纯 ASCII 文件名）放入本模板的 textures/blocks/ 目录即可自动覆盖 DiagonalBlocks 斜向方块外观。

常用贴图文件名示例（按网易基岩版 3.10 实际路径）：
- 栅栏（木质/下界砖）：
  planks_oak.png, planks_spruce.png, planks_birch.png, planks_jungle.png,
  planks_acacia.png, planks_big_oak.png, mangrove_planks.png, cherry_planks.png,
  pale_oak_planks.png, bamboo_planks.png,
  huge_fungus/crimson_planks.png, huge_fungus/warped_planks.png, nether_brick.png
- 玻璃板（主面 + 顶边）：
  glass.png, glass_pane_top.png, glass_red.png, glass_pane_top_red.png ...
- 铁 / 铜栏杆：
  iron_bars.png, copper_bars.png, exposed_copper_bars.png,
  weathered_copper_bars.png, oxidized_copper_bars.png
- 石墙：
  cobblestone.png, cobblestone_mossy.png, stone_granite.png, stone_diorite.png,
  stone_andesite.png, sandstone_normal.png, red_sandstone_normal.png, brick.png,
  stonebrick.png, stonebrick_mossy.png, prismarine_rough.png,
  deepslate/cobbled_deepslate.png, deepslate/deepslate_bricks.png,
  tuff_bricks.png, resin_bricks.png

注意：
1. 不要把棋盘格画进透明贴图背景，必须使用真实 RGBA Alpha 通道。
2. 请勿将非贴图说明文件留在 textures/blocks/ 目录中。
3. 替换 manifest.json 中的占位 UUID 为新生成的 UUIDv4 后，运行 tools/validate_adapter.py 校验。

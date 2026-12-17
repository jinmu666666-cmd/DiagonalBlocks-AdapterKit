将你的自定义原版方块贴图（PNG，单张尺寸 <= 64x64，纯 ASCII 文件名）直接放入本目录即可自动覆盖 DiagonalBlocks 斜向方块外观：

常用贴图文件名示例：
- 栅栏（木质/下界砖）：
  planks_oak.png, planks_spruce.png, planks_birch.png, planks_jungle.png,
  planks_acacia.png, planks_big_oak.png, mangrove_planks.png, cherry_planks.png,
  bamboo_planks.png, crimson_planks.png, warped_planks.png, nether_brick.png
- 玻璃板（主面 + 顶边）：
  glass.png, glass_pane_top.png, glass_red.png, glass_pane_top_red.png ...
- 铁 / 铜栏杆：
  iron_bars.png, copper_bars.png, exposed_copper_bars.png ...
- 石墙：
  cobblestone.png, mossy_cobblestone.png, stonebrick.png, cobbled_deepslate.png ...

注意：
1. 不要把棋盘格画进透明贴图背景，必须使用真实 RGBA Alpha 通道。
2. 替换 manifest.json 中的占位 UUID 为新生成的 UUIDv4 后，运行 tools/validate_adapter.py 校验。

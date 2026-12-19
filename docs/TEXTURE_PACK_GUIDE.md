# DiagonalBlocks 零代码材质包适配指南 (`TEXTURE_PACK_GUIDE`)

> 适用版本：`DiagonalBlocks v1.5.0` | 目标引擎：网易我的世界基岩版 `3.10`（RenderDragon / `haldra`）

---

## 一、为什么无需额外代码即可自动兼容材质包？

`DiagonalBlocks_RP` 在设计上严格遵守两项原则：
1. **零拷贝原版 `.png`**：资源包内不包含任何原版方块贴图文件；
2. **零覆盖 `terrain_texture.json` 键名**：全部 1,807 个斜向变体模型直接引用原版 `terrain_texture` 键名与对应贴图路径。
3. **玻璃板无缝采样兼容材质包**：全部 17 种玻璃板仅与自身同色玻璃板连接时隐藏内部接缝，中心面采样原版无反光区域 `uv=[5,5],[6,6]`，外框与顶底边采样 `u=0/15, v=0/15`（与 `16×16` / `32×32` / `64×64` 标准材质包自动适配；贴合异类方块或不同色玻璃板时自动保留 1px 外框）。

因此，只要玩家在游戏中挂载了你的资源包/材质包（放在 `DiagonalBlocks_RP` 之上或同级标准材质覆盖），所有斜向栅栏、玻璃板、金属栏杆与石墙都会**自动换皮**，无需编写任何脚本或额外 JSON。

---

## 二、覆盖范围与精确 3.10 原版贴图路径（65 种方块）

以下文件名均按网易基岩版 `3.10` 原版 `terrain_texture.json` 实际路径核对：

| 品类 | 数量 | 代表方块与实际贴图文件名（`textures/blocks/`） |
| :--- | :---: | :--- |
| **木质 / 下界砖栅栏** | 13 | `planks_oak.png`、`planks_spruce.png`、`planks_birch.png`、`planks_jungle.png`、`planks_acacia.png`、`planks_big_oak.png`、`mangrove_planks.png`、`cherry_planks.png`、`pale_oak_planks.png`、`huge_fungus/crimson_planks.png`、`huge_fungus/warped_planks.png`、`nether_brick.png`；注意：**竹栅栏使用 `bamboo_planks.png`**（非含大面积透明通道的 `bamboo_fence.png`） |
| **透明 / 16 色玻璃板** | 17 | 主面：`glass.png`、`glass_<color>.png`；顶边/横截面：`glass_pane_top.png`、`glass_pane_top_<color>.png`（如 `glass_pane_top_red.png`） |
| **铁 / 铜栏杆** | 9 | `iron_bars.png`、`copper_bars.png`、`exposed_copper_bars.png`、`weathered_copper_bars.png`、`oxidized_copper_bars.png`（4 种涂蜡铜栏杆复用对应未涂蜡贴图） |
| **石墙** | 26 | `cobblestone.png`、`cobblestone_mossy.png`、`stone_granite.png`、`stone_diorite.png`、`stone_andesite.png`、`sandstone_normal.png`、`red_sandstone_normal.png`、`brick.png`、`stonebrick.png`、`stonebrick_mossy.png`、`nether_brick.png`、`red_nether_brick.png`、`end_bricks.png`、`prismarine_rough.png`、`blackstone.png`、`deepslate/cobbled_deepslate.png`、`deepslate/deepslate_bricks.png`、`tuff_bricks.png`、`resin_bricks.png` 等 |

---

## 三、网易 3.10 引擎硬限制与美术规范

1. **单张贴图最大尺寸为 `64×64`**：
   - 网易 3.10 `netease_block` 模型文档明确规定，自定义方块模型引用的单张贴图长宽不得超过 `64×64`（支持 `16×16` / `32×32` / `64×64`，超过 `64` 会被引擎裁剪或异常缩放）。
2. **真透明通道规范**：
   - 透明玻璃板、铁/铜栏杆采用 `optionalAlpha` 渲染层，染色玻璃板采用 `blend` 渲染层。
   - **严禁**将棋盘格背景画入 `.png` 像素中，必须使用真实透明通道（RGBA Alpha）。
3. **文件命名与路径**：
   - 全部路径与文件名必须为**纯 ASCII 字符**（小写字母、数字、下划线），禁止中文或空格。

---

## 四、使用模板测试与校验

1. 复制 `templates/texture_pack_override/` 作为你的材质包骨架（`README_OVERRIDE_LAYOUT.txt` 位于模板根目录，请勿将非贴图说明文件放入 `textures/blocks/`）。
2. 用真实随机 UUIDv4 替换 `manifest.json` 中的 `<REPLACE_WITH_NEW_UUIDV4_HEADER>` 与 `<REPLACE_WITH_NEW_UUIDV4_MODULE>`（可使用 `python -c "import uuid; print(uuid.uuid4())"` 生成）。
3. 将修改后的 `.png` 放入 `textures/blocks/`。
4. 运行内置校验器检查路径、UUIDv4、JSON/JSONC 格式与 `<= 64×64` 尺寸限制：
   ```bash
   python -X utf8 tools/validate_adapter.py --target "你的材质包目录"
   ```

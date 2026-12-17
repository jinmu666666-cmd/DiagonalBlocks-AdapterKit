# DiagonalBlocks 零代码材质包适配指南 (`TEXTURE_PACK_GUIDE`)

> 适用版本：`DiagonalBlocks v1.5.0` | 目标引擎：网易我的世界基岩版 `3.10`（RenderDragon / `haldra`）

---

## 一、为什么无需额外代码即可自动兼容材质包？

`DiagonalBlocks_RP` 在设计上严格遵守两项原则：
1. **零拷贝原版 `.png`**：资源包内不包含任何原版方块贴图文件；
2. **零覆盖 `terrain_texture.json` 键名**：全部 1,144 个斜向变体模型直接引用原版 `terrain_texture` 键名与对应贴图路径。

因此，只要玩家在游戏中挂载了你的资源包/材质包（放在 `DiagonalBlocks_RP` 之上或同级标准材质覆盖），所有斜向栅栏、玻璃板、金属栏杆与石墙都会**自动换皮**，无需编写任何脚本或额外 JSON。

---

## 二、覆盖范围与关键原版贴图路径（65 种方块）

| 品类 | 数量 | 代表方块与关键贴图文件名（`textures/blocks/`） |
| :--- | :---: | :--- |
| **木质 / 下界砖栅栏** | 13 | `planks_oak.png`、`planks_spruce.png`、`planks_birch.png`、`planks_jungle.png`、`planks_acacia.png`、`planks_big_oak.png`、`mangrove_planks.png`、`cherry_planks.png`、`pale_oak_planks.png`、`crimson_planks.png`、`warped_planks.png`、`nether_brick.png`；注意：**竹栅栏使用 `bamboo_planks.png`**（非含大面积透明通道的 `bamboo_fence.png`） |
| **透明 / 16 色玻璃板** | 17 | 主面：`glass.png`、`glass_<color>.png`；顶边/横截面：`glass_pane_top.png`、`glass_pane_top_<color>.png`（如 `glass_pane_top_red.png`） |
| **铁 / 铜栏杆** | 9 | `iron_bars.png`，以及 8 种铜栏杆（含普通/斑驳/锈蚀/氧化及其涂蜡对应贴图） |
| **石墙** | 26 | `cobblestone.png`（圆石墙使用 `cobblestone`）、`mossy_cobblestone.png`、`stonebrick.png`、`cobbled_deepslate.png`、`deepslate_bricks.png`、`blackstone.png`、`tuff_bricks.png`、`resin_bricks.png` 等 |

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

1. 复制 `templates/texture_pack_override/` 作为你的材质包骨架。
2. 用真实随机 UUIDv4 替换 `manifest.json` 中的 `<REPLACE_WITH_NEW_UUIDV4_HEADER>` 与 `<REPLACE_WITH_NEW_UUIDV4_MODULE>`（可使用 `python -c "import uuid; print(uuid.uuid4())"` 生成）。
3. 将修改后的 `.png` 放入 `textures/blocks/`。
4. 运行内置校验器检查路径、UUIDv4、JSON 格式与 `<= 64×64` 尺寸限制：
   ```bash
   python -X utf8 tools/validate_adapter.py --target "你的材质包目录"
   ```

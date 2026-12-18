# 斜向方块 (`DiagonalBlocks`) 生态适配工具包 (`DiagonalBlocks_AdapterKit`)

> **闭源声明与开源范围**：本仓库仅公开第三方模组适配文档、开放接口示例、材质包覆写模板与独立脚手架工具（MIT 许可）；**《斜向方块 (DiagonalBlocks)》模组本体为网易《我的世界》中国版闭源商业组件，不包含在本仓库内**。

欢迎使用 **斜向方块 (`DiagonalBlocks` v1.5.0)** 独立生态适配工具包。本工具包专为第三方 **Mod 作者** 与 **材质包作者** 设计，**不包含任何 `DiagonalBlocks` 内部源码**，全部基于公开接口、标准 JSON 规范与纯 Python 3 标准库构建。

---

## 一、目录结构导航

| 路径 | 用途说明 |
| :--- | :--- |
| [`README.md`](./README.md) | 本入口文档与两类作者快速上手指南 |
| [`docs/ADAPTER_API.md`](./docs/ADAPTER_API.md) | 第三方模组服务端开放接口与行为包组件规范（`v1.5.0`） |
| [`docs/TEXTURE_PACK_GUIDE.md`](./docs/TEXTURE_PACK_GUIDE.md) | 零代码材质包自动覆写指南（覆盖 65 种原版方块、64×64 上限与透明规范） |
| [`examples/third_party_mod_adapter.py`](./examples/third_party_mod_adapter.py) | 第三方模组即插即用 Python 2.7 ModSDK 接入示例（无内部源码依赖） |
| [`templates/texture_pack_override/`](./templates/texture_pack_override/) | 零代码材质包覆写骨架（含 `manifest.json`、`README_OVERRIDE_LAYOUT.txt` 与 `textures/blocks/`） |
| [`tools/scaffold_third_party.py`](./tools/scaffold_third_party.py) | 纯 Python 3 标准库脚手架：一键生成第三方自定义方块的完整 v1.5.0 斜向 BP/RP 资产与 Py2.7 注册代码 |
| [`tools/validate_adapter.py`](./tools/validate_adapter.py) | 纯 Python 3 标准库校验器（ASCII 路径、UUIDv4、JSON/JSONC、PNG 64×64 上限、斜向方块规范、Py2.7 语法） |

---

## 二、快速开始 (Quickstart)

### 1. 第三方 Mod 作者（Python 2.7 ModSDK）
1. 若只需要让自己的**非斜向自定义栅栏 / 玻璃板 / 栏杆 / 石墙**参与斜向方块的邻接匹配，或将特定方块加入/移出斜连黑名单，参考 [`examples/third_party_mod_adapter.py`](./examples/third_party_mod_adapter.py) 调用 `RegisterConnectable`、`AddBlacklist` 或 `RemoveBlacklist`。
2. 若希望自己的**自定义栅栏 / 玻璃板 / 金属栏杆 / 石墙**也支持 45° 斜向连接（含 `diag0`、`*_iso`、石墙 `diag0_flat`/`*_tall`），运行脚手架生成完整 BP/RP 资产与绑定方法注册代码：
   ```bash
   python -X utf8 tools/scaffold_third_party.py --vanilla-id mymod:ruby_fence --category fence --material-group wood --texture ruby_planks --bp-dir "你的BP目录" --rp-dir "你的RP目录"
   ```
3. 校验生成结果并查验 [`docs/ADAPTER_API.md`](./docs/ADAPTER_API.md)：
   ```bash
   python -X utf8 tools/validate_adapter.py --target "你的BP或RP目录"
   ```

### 2. 材质包作者（零代码）
1. `DiagonalBlocks_RP` 零拷贝原版 `.png`、零覆盖原版 `terrain_texture.json` 键名，任何标准基岩版材质包**无需额外代码即可自动生效**。
2. 复制 [`templates/texture_pack_override/`](./templates/texture_pack_override/)，替换 `manifest.json` 中的占位 UUID 为新生成的 UUIDv4，并将自定义贴图（`<= 64×64`）放入 `textures/blocks/`。
3. 运行校验器确认无误：
   ```bash
   python -X utf8 tools/validate_adapter.py --target "你的材质包目录"
   ```
4. 详见 [`docs/TEXTURE_PACK_GUIDE.md`](./docs/TEXTURE_PACK_GUIDE.md)。

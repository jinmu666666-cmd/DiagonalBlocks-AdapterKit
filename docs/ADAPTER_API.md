# DiagonalBlocks 第三方模组开放适配接口文档 (`ADAPTER_API`)

> 接口版本：`1.5.0` | 目标平台：网易我的世界基岩版 3.10（Python 2.7 ModSDK）

本文档说明第三方模组如何通过**直接系统调用**或**服务端事件总线**，将自定义栅栏、玻璃板、金属栏杆、石墙接入 DiagonalBlocks（斜向方块）的 8 向连接、5 态旋转与阻挡判定体系，或将方块加入斜连黑名单。

---

## 1. 服务端系统标识与防竞态初始化

- **Namespace**：`"diagblocks"`
- **SystemName**：`"DiagBlocksServerSystem"`

为避免不同模组 `ServerSystem.__init__` 加载顺序不确定导致 `GetSystem` 返回 `None`，推荐以下两种安全接入方式：

### 方式 A：监听 `DiagBlocksReady` 广播事件（推荐）

`DiagBlocksServerSystem` 初始化完成并注册全部 65 种原版方块后，会广播 `DiagBlocksReady` 事件。第三方模组可在收到该事件后调用接口，若第三方模组加载得更晚，也可在 `__init__` 中立即尝试 `GetSystem` 一次作为兜底。

```python
# -*- coding: utf-8 -*-
import mod.server.extraServerApi as serverApi

ServerSystem = serverApi.GetServerSystemCls()


class MyModServerSystem(ServerSystem):
    def __init__(self, namespace, systemName):
        super(MyModServerSystem, self).__init__(namespace, systemName)
        self._diag_registered = False

        # 监听 DiagonalBlocks 就绪事件
        self.ListenForEvent(
            "diagblocks",
            "DiagBlocksServerSystem",
            "DiagBlocksReady",
            self,
            self._on_diagblocks_ready
        )
        # 若本模组后加载，尝试立即注册
        self._try_register_to_diagblocks()

    def _on_diagblocks_ready(self, args):
        self._try_register_to_diagblocks()

    def _try_register_to_diagblocks(self):
        if self._diag_registered:
            return
        diag_sys = serverApi.GetSystem("diagblocks", "DiagBlocksServerSystem")
        if diag_sys is None:
            return

        # 示例 1：注册自定义木栅栏的 5 态斜向变体
        ok, code = diag_sys.RegisterBlock({
            "vanilla_id": "mymod:ebony_fence",
            "category": "fence",
            "material_group": "wood",
            "variants": {
                "diag1": "mymod:ebony_fence_diag1",
                "diag2l": "mymod:ebony_fence_diag2l",
                "diag2i": "mymod:ebony_fence_diag2i",
                "diag3": "mymod:ebony_fence_diag3",
                "diag4": "mymod:ebony_fence_diag4",
            },
        })
        if ok:
            self._diag_registered = True
```

### 方式 B：通过 ModSDK 同端事件总线 (`BroadcastEvent`)

不直接持有系统引用时，可直接向服务端事件总线广播公共事件（**注意**：跨服务端系统通信请使用 `BroadcastEvent`，切勿使用 `BroadcastToAllClient` 或 `NotifyToServer`）：

```python
def _register_via_event(self):
    def _on_result(ok, code):
        pass

    self.BroadcastEvent("DiagBlocksRegisterBlock", {
        "vanilla_id": "mymod:ebony_fence",
        "category": "fence",
        "material_group": "wood",
        "variants": {
            "diag1": "mymod:ebony_fence_diag1",
            "diag2l": "mymod:ebony_fence_diag2l",
            "diag2i": "mymod:ebony_fence_diag2i",
            "diag3": "mymod:ebony_fence_diag3",
            "diag4": "mymod:ebony_fence_diag4",
        },
        "callback": _on_result,
    })
```

---

## 2. 接口方法与公共事件详情

### 2.1 `RegisterBlock(cfg)` / 事件 `DiagBlocksRegisterBlock`

注册一个可斜向替换的自定义方块及其 5 个规范斜向变体（需在行为包/资源包中按 `netease:face_directional` 配置好这 5 个变体）。

- **参数 `cfg` (`dict`)**：
  - `vanilla_id` (`str`): 原始方块 ID，如 `"mymod:ebony_fence"`
  - `category` (`str`): 品类，必须为 `"fence"`、`"pane"`、`"bars"`、`"wall"` 之一
  - `material_group` (`str`): 材质隔离组，如 `"wood"`、`"nether_brick"`、`"glass_pane"`、`"metal_bars"`、`"stone_wall"` 或自定义组名
  - `variants` (`dict`): 必须包含 `"diag1"`, `"diag2l"`, `"diag2i"`, `"diag3"`, `"diag4"` 五个非空字符串键；可选提供 `"diag0"`、`"diag0_iso..diag4_iso"`（及石墙 `"diag0_flat"`、`"*_tall"`）以启用 v1.5.0 无缝正交衔接、空心三角形与双层无缝叠高特性（未提供时自动向后兼容回退到 5 态基础变体）
  - `callback` (`callable`, 仅事件模式可选): 接收 `(ok, err_code)`
- **返回值**：`tuple(bool, str)`
  - 成功：`(True, "OK")`
  - 失败：`(False, err_code)`，错误码包括 `"ERR_INVALID_ARGS"`、`"ERR_INVALID_CATEGORY"`、`"ERR_MISSING_VARIANTS"`、`"ERR_ALREADY_REGISTERED"`

### 2.2 `RegisterConnectable(category, block_id, material_group)` / 事件 `DiagBlocksRegisterConnectable`

当某第三方方块本身不需要斜向替换，但希望原版斜向栅栏/玻璃板/栏杆/石墙能与之正交或斜向连接时调用。

- **参数**：
  - `category` (`str`): `"fence"` / `"pane"` / `"bars"` / `"wall"`
  - `block_id` (`str`): 目标方块 ID
  - `material_group` (`str`): 所属材质组
- **事件 payload**：`{"category": ..., "block_id": ..., "material_group": ..., "callback": ...}`
- **返回值**：`(True, "OK")` 或 `(False, err_code)`

### 2.3 `AddBlacklist(block_id)` / 事件 `DiagBlocksAddBlacklist`

将指定方块加入黑名单，阻止其参与任何斜向连接（若该方块原本已注册，则仅保留正交连接并自动还原原版）。

- **参数**：`block_id` (`str`)，事件 payload 为 `{"block_id": str, "callback": ...}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_INVALID_ARGS")`

### 2.4 `GetApiVersion()` / 事件 `DiagBlocksGetApiVersion`

查询当前适配器接口契约版本。

- **直接调用**：`diag_sys.GetApiVersion()` 返回 `"1.5.0"`
- **事件调用**：广播 `"DiagBlocksGetApiVersion"`（可传 `{"callback": fn}`），同时服务端会广播 `"DiagBlocksApiVersion"` 事件，payload 为 `{"api_version": "1.5.0"}`。

### 2.5 `UnregisterBlock(vanilla_id)` / 事件 `DiagBlocksUnregisterBlock`

动态注销已注册方块的斜向变体映射。

- **参数**：`vanilla_id` (`str`)，事件 payload 为 `{"vanilla_id": str, "callback": ...}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_NOT_REGISTERED")` / `(False, "ERR_INVALID_ARGS")`

### 2.6 `QueryBlockState(dim, pos)` / 事件 `DiagBlocksQueryBlockState`

查询指定坐标方块的斜向管理状态。

- **参数**：`dim` (`int`), `pos` (`tuple(x, y, z)`)，事件 payload 为 `{"dim": int, "pos": (x, y, z), "callback": ...}`
- **返回值**：受管方块返回 `{"block_id": str, "vanilla_id": str, "category": str, "is_variant": bool, "diag_mask": int, "mode": str, "locked_mask": int}`；非受管或未加载返回 `None`。

### 2.7 `ForceRefreshPos(dim, pos)` / 事件 `DiagBlocksForceRefreshPos`

强制立即重算并刷新指定坐标及其 8 邻域的斜向连接。

- **参数**：`dim` (`int`), `pos` (`tuple(x, y, z)`)，事件 payload 为 `{"dim": int, "pos": (x, y, z), "callback": ...}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_INVALID_ARGS")`

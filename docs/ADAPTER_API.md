# DiagonalBlocks 第三方模组开放适配接口文档 (`ADAPTER_API`)

> 接口版本：`1.5.0` | 目标平台：网易我的世界基岩版 3.10（Python 2.7 ModSDK）

本文档说明第三方模组如何通过服务端系统直接调用或事件总线，将自定义栅栏、玻璃板、金属栏杆、石墙接入 DiagonalBlocks（斜向方块）的 8 向连接、斜向变体与阻挡判定体系，或动态管理斜连黑名单。

---

## 1. 服务端系统标识与防竞态初始化

- **Namespace**：`"diagblocks"`
- **SystemName**：`"DiagBlocksServerSystem"`

为避免不同模组 `ServerSystem.__init__` 加载顺序不确定导致 `GetSystem` 返回 `None`，请使用 **`DiagBlocksReady` 广播事件 + 立即兜底检查**，并在 `ListenForEvent` 中传入**绑定方法 (`self._on_diagblocks_ready`)**（切勿在 `ListenForEvent` 中使用 `lambda`）：

```python
# -*- coding: utf-8 -*-
import mod.server.extraServerApi as serverApi

ServerSystem = serverApi.GetServerSystemCls()


class MyModServerSystem(ServerSystem):
    def __init__(self, namespace, systemName):
        super(MyModServerSystem, self).__init__(namespace, systemName)
        self._diag_registered = False

        # 监听 DiagonalBlocks 就绪事件（使用绑定方法，禁止 lambda）
        self.ListenForEvent(
            "diagblocks",
            "DiagBlocksServerSystem",
            "DiagBlocksReady",
            self,
            self._on_diagblocks_ready
        )
        # 若 DiagonalBlocks 先于本模组加载，立即尝试注册
        self._try_register_to_diagblocks()

    def _on_diagblocks_ready(self, args):
        self._try_register_to_diagblocks()

    def _try_register_to_diagblocks(self):
        if self._diag_registered:
            return
        diag_sys = serverApi.GetSystem("diagblocks", "DiagBlocksServerSystem")
        if diag_sys is None:
            return

        ok, code = diag_sys.RegisterBlock({
            "vanilla_id": "mymod:ebony_fence",
            "category": "fence",
            "material_group": "wood",
            "variants": {
                "diag0": "mymod:ebony_fence_diag0",
                "diag1": "mymod:ebony_fence_diag1",
                "diag2l": "mymod:ebony_fence_diag2l",
                "diag2i": "mymod:ebony_fence_diag2i",
                "diag3": "mymod:ebony_fence_diag3",
                "diag4": "mymod:ebony_fence_diag4",
                "diag0_iso": "mymod:ebony_fence_diag0_iso",
                "diag1_iso": "mymod:ebony_fence_diag1_iso",
                "diag2l_iso": "mymod:ebony_fence_diag2l_iso",
                "diag2i_iso": "mymod:ebony_fence_diag2i_iso",
                "diag3_iso": "mymod:ebony_fence_diag3_iso",
                "diag4_iso": "mymod:ebony_fence_diag4_iso",
            },
        })
        if ok:
            self._diag_registered = True
```

> **事件总线说明**：若不直接调用系统方法，可通过 `self.BroadcastEvent("DiagBlocksRegisterBlock", {...})` 发送纯数据字典 payload（**切勿在事件 payload 中传递 `callable` 回调函数**，推荐使用上面的 `GetSystem` 直接调用以获取 `(ok, err_code)` 返回值）。

---

## 2. 行为包自定义变体组件要求 (BP Block Requirements)

使用 `tools/scaffold_third_party.py` 会自动生成全部合规组件；若手动编写第三方斜向变体 JSON，必须包含以下关键组件：

1. **`netease:neighborchanged_sendto_script`: `{"value": true}`**
   - 必须开启，确保邻接方块放置/破坏时触发服务端邻域重算。
2. **`netease:listen_block_remove`: `{"value": true}`**
   - 必须开启，确保斜向方块自身被移除（破坏、活塞、命令替换等）时通知服务端清理调试棒状态并刷新 8 邻域。
3. **`minecraft:loot`: `{"table": "loot_tables/empty.json"}` 与掉落规则**
   - 行为包内需提供空的 `loot_tables/empty.json`（`{"pools": []}`），所有斜向变体必须指向该空掉落表；生存模式破坏斜向变体时，由服务端统一按规则掉落原始 `vanilla_id` 物品，避免掉落内部变体或重复掉落。
4. **`netease:connection`: `{"blocks": [...]}`**
   - `*_iso` 孤立变体必须为 `[]`；常规变体需包含自身以及可连接的原版实心方块/栅栏门/玻璃板/栏杆/石墙列表（`scaffold_third_party.py` 会自动填充完整列表）。
5. **`netease:tier`**
   - 建议按品类配置挖掘工具与等级（如木栅栏 `hatchet`、下界砖栅栏/栏杆/石墙 `pickaxe`），确保生存挖掘手感与原版一致。

---

## 3. 接口方法与公共事件详情

### 3.1 `RegisterBlock(cfg)` / 事件 `DiagBlocksRegisterBlock`

注册一个可斜向替换的自定义方块及其斜向变体映射。

- **参数 `cfg` (`dict`)**：
  - `vanilla_id` (`str`): 原始方块 ID，如 `"mymod:ebony_fence"`
  - `category` (`str`): 品类，必须为 `"fence"`、`"pane"`、`"bars"`、`"wall"` 之一
  - `material_group` (`str`): 材质隔离组，如 `"wood"`、`"nether_brick"`、`"glass_pane"`、`"metal_bars"`、`"stone_wall"` 或自定义组名
  - `variants` (`dict`): 必须包含 `"diag1"`, `"diag2l"`, `"diag2i"`, `"diag3"`, `"diag4"` 五个非空字符串键；推荐同时提供 `"diag0"`、`"diag0_iso..diag4_iso"`（及石墙 `"diag0_flat"`、`"*_tall"`、`"diag2i_post_tall"`）以启用 v1.5.0 无缝正交衔接、空心三角形与双层无缝叠高特性。玻璃板可选提供同类无缝带框扩展后缀（`diag0_b1..b4`、`diag1..4_b*`、`diag1_db`、`diag2i_db1`、`diag2i_db2`），未提供时自动回退至基础 `diag*` 变体
- **返回值**：`tuple(bool, str)`
  - 成功：`(True, "OK")`
  - 失败：`(False, err_code)`，错误码包括 `"ERR_INVALID_ARGS"`、`"ERR_INVALID_CATEGORY"`、`"ERR_MISSING_VARIANTS"`、`"ERR_ALREADY_REGISTERED"`

### 3.2 `RegisterConnectable(category, block_id, material_group)` / 事件 `DiagBlocksRegisterConnectable`

将第三方**非斜向自定义方块**（如不需要斜向变体的自定义栅栏/玻璃板/栏杆/石墙）登记为可连接对象，使其参与服务端邻接匹配。

- **说明**：原版实心方块与原版栅栏门已在脚手架生成的 `netease:connection.blocks` 列表中原生支持，**无需**为普通实心方块或栅栏门调用此接口。
- **参数**：
  - `category` (`str`): `"fence"` / `"pane"` / `"bars"` / `"wall"`
  - `block_id` (`str`): 目标方块 ID
  - `material_group` (`str`): 所属材质组
- **返回值**：`(True, "OK")` 或 `(False, err_code)`

### 3.3 `AddBlacklist(block_id)` / 事件 `DiagBlocksAddBlacklist`

将指定方块加入黑名单，阻止其参与任何斜向连接（若该方块原本已注册，则仅保留正交连接并自动还原原版）。

- **参数**：`block_id` (`str`)，事件 payload 为 `{"block_id": str}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_INVALID_ARGS")`

### 3.4 `RemoveBlacklist(block_id)` / 事件 `DiagBlocksRemoveBlacklist`

将指定方块从黑名单中移除，恢复其参与斜向连接的能力。

- **参数**：`block_id` (`str`)，事件 payload 为 `{"block_id": str}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_NOT_REGISTERED")` / `(False, "ERR_INVALID_ARGS")`

### 3.5 `GetApiVersion()` / 事件 `DiagBlocksGetApiVersion`

查询当前适配器接口契约版本。

- **直接调用**：`diag_sys.GetApiVersion()` 返回 `"1.5.0"`
- **事件调用**：广播 `"DiagBlocksGetApiVersion"` 后，服务端会广播 `"DiagBlocksApiVersion"` 事件，payload 为 `{"api_version": "1.5.0"}`。

### 3.6 `UnregisterBlock(vanilla_id)` / 事件 `DiagBlocksUnregisterBlock`

动态注销已注册方块的斜向变体映射。

- **参数**：`vanilla_id` (`str`)，事件 payload 为 `{"vanilla_id": str}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_NOT_REGISTERED")` / `(False, "ERR_INVALID_ARGS")`

### 3.7 `QueryBlockState(dim, pos)` / 事件 `DiagBlocksQueryBlockState`

查询指定坐标方块的斜向管理状态。

- **参数**：`dim` (`int`), `pos` (`tuple(x, y, z)`)，事件 payload 为 `{"dim": int, "pos": (x, y, z)}`
- **返回值**：受管方块返回 `{"block_id": str, "vanilla_id": str, "category": str, "is_variant": bool, "diag_mask": int, "mode": str, "locked_mask": int}`；非受管或未加载返回 `None`。

### 3.8 `ForceRefreshPos(dim, pos)` / 事件 `DiagBlocksForceRefreshPos`

强制立即重算并刷新指定坐标及其 8 邻域的斜向连接。

- **参数**：`dim` (`int`), `pos` (`tuple(x, y, z)`)，事件 payload 为 `{"dim": int, "pos": (x, y, z)}`
- **返回值**：`(True, "OK")` 或 `(False, "ERR_INVALID_ARGS")`

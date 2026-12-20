---
name: mijia-control
description: 控制米家（Xiaomi Mijia）设备，重点是小米空调：查状态、开/关机、制冷/制热/除湿/送风、设定温度（16–31℃）、风速档位、摆风角度、睡眠、ECO、辅热、干燥、防直吹、耗电统计。用户说「开空调/关空调/调到 X 度/查空调状态/空调耗电/米家设备」时用。主通道是 MCP 工具 mcp__mijia-api__*，CLI（mijiaAPI.exe）兜底。含属性速查与实测踩坑。
agent_created: true
---

# 米家设备控制（AI Agent Skill）

## 0. 前置条件（装一次管很久）

底座是 [Do1e/mijia-api](https://github.com/Do1e/mijia-api)（v5.0.0，GPL-3.0，支持 Python API / CLI / MCP）。

```bash
# Python ≥ 3.10；建议独立 venv 或 uv tool
uv tool install "mijiaAPI[mcp]"     # 或: pip install "mijiaAPI[mcp]"
mijiaAPI login                      # 终端显示二维码；用米家APP扫码（凭证 ~/.config/mijia-api/auth.json，约 30 天自动续期）
```

接入 MCP 客户端（JSON 里加一条；Windows 建议写绝对路径的 exe）：

```json
{
  "mcpServers": {
    "mijia-api": {
      "command": "mijiaAPI",
      "args": ["mcp", "-p", "C:/Users/<你>/.config/mijia-api/auth.json"]
    }
  }
}
```

加完后记得在客户端里「信任/启用」这个 MCP，工具才会出现在会话里。**凭证 auth.json 不要提交、不要贴出来、不要外发**。

## 1. 两条通道：先 MCP，不行再 CLI

| 要做的事 | MCP 工具 | 参数要点 |
|---|---|---|
| 列设备/家庭/场景/耗材 | `list_devices` / `list_homes` / `list_scenes` / `list_consumables` | — |
| 查规格 | `get_device_spec` | `spec_type`（从 list_devices 拿） |
| 读属性 | `get_device_properties` | `did`，`prop_names`（列表；不给就全量） |
| 写属性 | `set_device_property` | `did`，`prop_name`，`value` —— **value 一律字符串**：`"true"`/`"false"`/`"25"`/`"5"` |
| 执行动作 | `run_device_action` | `did`，`action_name`，`value`（数组，可空） |
| 耗电统计 | `get_statistics` | `did`，`key`，`data_type`（如 `stat_day_v3`），`limit` |
| 重新登录 | `login` → 拿到二维码图片链接 → 用户扫 → `login_status` | 凭证失效才用 |

CLI 兜底（`mijiaAPI` 已在 PATH 或写 exe 绝对路径）：

```bash
mijiaAPI -l                                                             # 列设备
mijiaAPI get  --did <DID> --prop_name mode                               # 读一个属性
mijiaAPI set  --did <DID> --prop_name mode --value 5                     # 写一个属性
mijiaAPI action --did <DID> --action_name reset-filter-life
mijiaAPI statistics --did <DID> --key 8.6 --data_type stat_day_v3
```

## 2. 先认设备

第一步永远是 `list_devices`，按 `spec_type` 里带 `air-conditioner` 的那个找空调，**一律用 did，不用名字**（名字常带空格括号）。下面以实测机型 `<ac.model.demo>` 为例：

- model `<ac.model.demo>`，spec_type `urn:miot-spec-v2:device:air-conditioner:0000A004:demo-ac:6`
- 同账号里可能还有体重秤、路由器等，别搞混。有没有小爱音箱决定 `run_speaker_command` / `speaker_play` 能不能用。

## 3. 操作速查

**顺序很重要：先开机，再改模式/温度。** 关机状态下改 mode/target 可能报 `-704053100`（设备在当前状态下无法执行）。

开机/关机：`on-2` 写 `"true"` / `"false"`。

制热：`on-2="true"` → `mode="5"` → `target-temperature="22"`（16~31，0.5 步进）。

制热默认经验（实测）：风速至少 3 档（1 档热得慢、室温难上来）；辅热 `heater` 默认关（10℃ 左右开电辅热很耗电，室温改善有限），复核时连只读的 `real-heater-switch`（12.4，电加热实际开关）一起看。

制冷：`on-2="true"` → `mode="2"` → `target-temperature="26"`。除湿：`mode="3"` + `target-humidity="55"`（可调范围看 `humidity-range`）。送风：`mode="4"`。

| 想要 | prop_name | 值 |
|---|---|---|
| 风速档位 | `fan-level` | 0 自动，1~7 档 |
| 风速百分比 | `fan-percent` | 0~101 |
| 上下摆风 | `vertical-swing` | true/false |
| 摆风角度 | `vertical-swing-included-angle` | 0关闭 2向上 3中间 4向下 7偏上 8偏下 |
| 防直吹 | `un-straight-blowing` | true/false（**制热下写会报 -704053100**，留给制冷/除湿） |
| 睡眠 / DIY 睡眠 | `sleep-mode` / `sleep-diy` | true/false |
| 开灯变暗+睡眠 | `run-dark-sleep` | true/false |
| ECO 省电 | `eco` | true/false |
| 辅热 | `heater` | true/false |
| 干燥（关机吹干） | `dryer` | true/false |
| 显示屏开关 | `on-6` | true/false（**不是电源**） |
| 屏幕亮度 | `brightness` | 0自动 1中亮 2High |
| 提示音 | `alarm` | true/false |
| 目标湿度 | `target-humidity` | 0~100 |
| 房间面积档 | `room-size` | 0~6 |

常用读状态一把抓（m4）：

```text
get_device_properties(did="<DID>", prop_names=["on-2","mode","target-temperature","fan-level","eco","sleep-mode","target-humidity","vertical-swing","un-straight-blowing","temperature","relative-humidity","outdoor-temp"])
```

写完后**读回核对**再回话。回话用口语短句，例如「开着制热 22℃，一档风，屋里现在 23.1℃、湿度 62%」。

## 4. 动作（m4 只有两个）

- `reset-filter-life`：重置滤芯（驱蚊滤网；写 `mosquito-life-rest="true"` 同理）
- `restore-default-settings`：恢复默认设置——**危险，别主动用**

## 5. 耗电统计

`get_statistics(did="<DID>", key="8.6", data_type="stat_day_v3", limit=7)` → 每天一条，value 是字符串数组如 `"[4.32]"`（kWh/天）。
key = 属性 `total-battery` 的 `siid.piid`（m4 上是 `8.6`；别的型号查 spec，`7.1` 在 m4 上报 invalid params）。
粒度：`stat_hour_v3 / stat_day_v3 / stat_week_v3 / stat_month_v3`。

## 6. 坑（都是真实验过的）

1. **属性名带连字符原样传**：`on-2`、`target-temperature`、`fan-level`……别自作主张写成 `on`。
2. **`on-2` 是总电源，`on-6` 是显示屏/灯**。别把 on-6 当电源关空调。
3. MCP `set_device_property` 的 value 是**字符串**；bool 传 `"true"`/`"false"`，数字传 `"25"`。类型错会报 `-704220043 Property 值错误`。
4. 关机状态下改 mode/temp 会报 `-704053100` → 先开 on-2。
5. **制热不能防直吹**：`mode=5` 下写 `un-straight-blowing="true"` 报 `-704053100`（实测）。制热想不吹头：把 `vertical-swing` 关掉；制冷/除湿能否开防直吹还没实测。
6. **串行调用，间隔 ≥0.2s；同一账号不要并发**（米家风控 + 设备串行）。
7. 读不到值 ≠ 故障：m4 上 `favorite-on / favorite-type / module-temp` 报 `-704042011`，另有 19 项（`cooling-effect`、`heating-effect`、`filter-life-level`、`inner-unit-parm`、`outdoor-unit-parm-a~h` 等）报 `-704053100`。spec 有但设备不返回，别硬读。
8. `fault-value` 为负 = 旧故障已清除（如 `-11` = P2.5 CLEAR）；`fault="0"` 才表示当前无故障。
9. 协议没摸清的字符串属性：`clean`（自清洁，形如 `'0,100,1,1'`）、`examine`（`'none'`）、`timer`（`'0'`）、`auto-cooling`（`'false,28.0,26.0'`）、`automatic-heating`、`auto-dry`。要动先小步试 + 读回，别照猜的格式乱写。
10. 凭证在 auth.json（userId/passToken/serviceToken/ssecurity…），**不外发、不贴文档/回复、不进 git**。失效时调 `login`，把二维码图片链接给用户扫（2 分钟内），再 `login_status` 查。
11. 米家云延迟 110–180ms/次；刚设完立刻读，偶有旧值，稍等再读一次。
12. 传感器里 `temperature` 是室内温度、`relative-humidity` 是室内湿度、`outdoor-temp` 是室外温度；**没有室外湿度**。另有 `tp-and-humidity`（第二个温度探头）、`dew-point-temper`（露点）、`indoor-pipe-temp` / `outdoor-pipe-temp` 等，单位都不一定是 ℃ 的常规值，按描述看。

### 实测记录（<ac.model.demo>，示例日期）

| 操作 | 结果 |
|---|---|
| `target-temperature="22"`（制热 25→22） | ✅ 成功，读回 22 |
| `fan-level="1"`（二档→一档） | ✅ 成功，读回 1 |
| `un-straight-blowing="true"`（mode=5 制热） | ❌ `-704053100`，读回仍 false |
| 写后读回 on-2/mode/eco/sleep-mode/vertical-swing | 均与预期一致 |

## 7. 参考文件

- `references/ac-spec.md` —— <ac.model.demo> 的 84 个属性 + 2 个动作全表
- `references/api-endpoints.md` —— 登录流程、云端接口、错误码表
- `references/ac-state-example.md` —— 状态快照示例（虚构数值，仅供对照字段）

## 8. 夜间自动控温（脚本）

`tools/night_control.py`：交给 automation / 任务计划每小时调用（或手动），按室温微调、到点关机。

```bash
python tools/night_control.py --did <DID> --spec-type <SPEC_TYPE> \
  [--until 08:30] [--target 22] [--shutdown] [--dry-run] [--log night.log]
```

- `--target` 定基准温度（默认 22）；室温 <20℃ → target+1 兜底；其余一律 target（不按瞬时高温降档：实测室温读数分钟级抖动大）；全程制热 mode=5、1 档风、ECO、睡眠、关摆风
- 制热风向：`vertical-swing-included-angle=4`（向下）+ `vertical-swing=false`（固定向下）；默认 0 是水平平吹，热风会飘在天花板
- 设固定角度有顺序坑：`vertical-swing=false` 时直接写 `angle=4` 过 1–2 分钟会被设备回滚成 0；要先写 `vertical-swing=true` 再写 `angle=4`，设备自动把 `vertical-swing` 置回 false、角度锁在 4
- 重启/默认会重置：2 档风、ECO 关、睡眠关、屏幕亮（on-6=true）、摆风角度 0
- 改完 / 重启后要整组复核：读全 `on-2 / mode / target-temperature / fan-level / eco / sleep-mode / vertical-swing / vertical-swing-included-angle`，隔 ~1 分钟再读一遍确认没被回滚
- 到 `--until` 或 `--shutdown` → `on-2=false`；空调被手动关掉就不重开；幂等、写完读回核对
- 制热下 `eco=true` 会把设定温度**锁在 25℃ 上限**：写 30 读回 25；`eco=false` 后再写 30 才立住（sleep-mode 开着不影响 30）。要 26℃ 以上得关 ECO，且最后再写一遍 `target-temperature` + 等 40 秒读回
- 每次重新开机（`on-2=true`）摆风角度会被冲回 0（水平平吹），开完机要照上面顺序重设 4

---

底座：[Do1e/mijia-api](https://github.com/Do1e/mijia-api)（GPL-3.0）。本 Skill 是使用说明 + 实测踩坑，不包含其库代码。

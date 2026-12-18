# 米家云接口与错误码

来自对 [mijiaAPI](https://github.com/Do1e/mijia-api) v5.0.0 的实测整理。

base：`https://api.mijia.tech/app`；账号：`https://account.xiaomi.com`
单次调用 110–180ms；**同一账号禁止并发**（串行，间隔 ≥0.2s）。

## 登录（扫码，一次管约 30 天）

1. 拿码：`_get_qr_login_data()` → 请求 `account.xiaomi.com/longPolling/loginUrl` 和 `/pass/qr/login?...` → 得到 `loginUrl`（二维码内容）、`qr`（二维码图链接）、`lp`（长轮询地址）。
2. 扫码：`GET {lp}` 长轮询（最长 120 秒）→ 返回 `nonce / ssecurity / passToken / userId / cUserId`，随后 `GET {location}` 回调。
3. 落盘：`auth.json`（默认 `~/.config/mijia-api/auth.json`），写入 `expireTime` = 当前 + 30 天，以及 `pass_o / deviceId / serviceToken / ua` 等字段。
4. 续期：请求前若 token 过期会自动刷新：`GET account.xiaomi.com/pass/serviceLogin?_json=true&sid=mijia&_locale=zh_CN`（带 Cookie `deviceId; pass_o; passToken; userId; cUserId; uLocale`）→ 用返回 `location` 的 query 换新 `serviceToken`；成功就静默续期，失败才要重新扫码。
5. 重新登录：MCP 调 `login`（返回二维码图片链接 + 后台长轮询）→ 给用户扫码（2 分钟内）→ 调 `login_status` 看状态（pending / success / error）。

## 业务接口 ↔ 函数对照

| 用途 | URI（相对 base） | mijiaAPI 方法 | MCP 工具 |
|---|---|---|---|
| 家庭 + 房间 | `/v2/homeroom/gethome_merged` | `get_homes_list()` | `list_homes` |
| 设备列表 | `/v2/home/device_list_page`（另有 `/home/home_device_list`） | `get_devices_list()` | `list_devices` |
| 手动场景列表 | `/appgateway/miot/appsceneservice/AppSceneService/GetSimpleSceneList` | `get_scenes_list()` | `list_scenes` |
| 执行场景 | `/appgateway/miot/appsceneservice/AppSceneService/NewRunScene` | `run_scene()` | `run_scene` |
| 耗材 | `/v2/home/standard_consumable_items` | `get_consumable_items()` | `list_consumables` |
| 读属性 | `/miotspec/prop/get` | `get_devices_prop()` | `get_device_properties` |
| 写属性 | `/miotspec/prop/set` | `set_devices_prop()` | `set_device_property` |
| 执行动作 | `/miotspec/action` | `run_action()` | `run_device_action` |
| 统计（耗电等） | `/v2/user/statistics` | `get_statistics()` | `get_statistics` |
| 新消息检查 | `/v2/message/v2/check_new_msg` | （内部） | — |
| 设备规格 | `https://miot-spec.org/miot-spec-v2/instance?type=<spec_type>` | `get_device_info()`（缓存到 auth 同目录） | `get_device_spec` |

读/写属性的请求体都带 `{"params": [{"did","siid","piid",...}], "datasource": 1}`，由 `ssecurity` 做签名（nonce + signedNonce）。

## 错误码（照原样报，别猜）

| code | 含义 |
|---|---|
| 0 | 成功 |
| -8 | invalid params（如统计 key 不对） |
| -10030 | 无效的 token（HTTP）→ 需要重新登录/刷新 |
| -704030013 / -704030023 | Property 不可读 / 不可写 |
| -704040002 / -704040003 / -704040005 | Service / Property / Action 不存在 |
| -704042011 | 设备离线 |
| -704053100 | 设备在当前状态下无法执行此操作 |
| -704220043 | Property 值错误（类型/枚举不对） |
| -704220035 | Action 参数错误 |
| -704220025 | Action 参数个数不匹配 |

## 在 <ac.model.demo> 上实测到的「不返回」属性（不是故障）

- `favorite-on`、`favorite-type`、`module-temp` → `-704042011`
- `filter-life-level`、`cooling-effect`、`heating-effect`、`relieve-air-deflector-condensation`、`cooling-outdoor-fan-noise-reduction`、`cooling-indoor-fan-noise-reduction`、`heating-outdoor-fan-noise-reduction`、`heating-indoor-fan-noise-reduction`、`improve-heat-tar-temp-stop`、`user-defined-mode`、`inner-unit-parm`、`outdoor-unit-parm-a` ～ `-h` → `-704053100`
- 统计 `key="7.1"` → `-8 invalid params`；m4 要用 `key="8.6"`（= `total-battery` 的 siid.piid）

## 其他

- 没有小爱音箱时 `run_speaker_command` / `speaker_play` / CLI `run`、`play` 都用不上。
- 手动场景列表为空时 `run_scene` 没有东西可跑；去米家APP里建一个手动场景后才会出现。

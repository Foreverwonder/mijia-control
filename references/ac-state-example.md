# 状态快照字段示例（虚构数值，只用来对照字段含义）

跑一遍 `get_device_properties` 常见的返回长这样。数值是编的，别当真实。

| 项目 | 属性名 | 示例值 | 说明 |
|---|---|---|---|
| 电源 | `on-2` | True | 开 |
| 模式 | `mode` | 5 | 5=制热（2制冷 3除湿 4风扇 5制热） |
| 设定温度 | `target-temperature` | 22 | °C，16~31，步长 0.5 |
| 风速档位 | `fan-level` | 1 | 1=一档（0=自动，1~7 档） |
| 风速百分比 | `fan-percent` | 15 | 0~101 |
| ECO | `eco` | True | 开 |
| 辅热 | `heater` | False | 关 |
| 干燥 | `dryer` | False | 关 |
| 睡眠模式 | `sleep-mode` | True | 开 |
| 目标湿度 | `target-humidity` | 55 | %（范围 0~100） |
| 湿度可调范围 | `humidity-range` | 40-70 | 只读 |
| 防直吹 | `un-straight-blowing` | False | 制热时开不了，见 SKILL.md 坑 5 |
| 上下摆风 | `vertical-swing` | False | 关 |
| 摆风角度 | `vertical-swing-included-angle` | 0 | 0关闭 2向上 3中间 4向下 7偏上 8偏下 |
| 显示屏开关 | `on-6` | False | 屏/灯，不是电源 |
| 屏幕亮度 | `brightness` | 0 | 0自动 1中亮 2High |
| 提示音 | `alarm` | False | 关 |
| 室内温度 | `temperature` | 23.1 | °C |
| 室内湿度 | `relative-humidity` | 62 | % |
| 室外温度 | `outdoor-temp` | 14.9 | °C（室外湿度没有这个属性） |
| 故障 | `fault` | 0 | 0=当前无故障 |
| 故障上报 | `fault-value` | -11 | 负值=已清除的旧故障（-11=P2.5 CLEAR） |
| 累计耗电 | `total-battery` | 12.34 | kWh（统计 key `8.6` 的日粒度也能读到每天值） |
| 每日开机 | `time-count` | 712 | 单位以设备为准 |
| 累计运行 | `running-duration` | 6447.2 | 单位以设备为准 |
| 压缩机频率 | `compressor-frequency` | 29 | Hz，制热中 |
| 室内管温 | `indoor-pipe-temp` | 41.5 | °C |
| 自清洁 | `clean` | `0,100,1,1` | 字符串协议未完全摸清，慎写 |
| 定时 | `timer` | `0` | 字符串协议未完全摸清，慎写 |

读不到值的两类（`-704042011` / `-704053100`）见 `api-endpoints.md` 末尾。

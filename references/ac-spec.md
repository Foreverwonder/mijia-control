# 小米空调 <ac.model.demo> 属性与动作全表（84 属性 + 2 动作）

- spec_type: `urn:miot-spec-v2:device:air-conditioner:0000A004:demo-ac:6`
- 规格来源：`https://miot-spec.org/miot-spec-v2/instance?type=<spec_type>`（mijiaAPI 的 `get_device_info()` 拉取并缓存）
- 列含义：siid.piid = 服务号.属性号；rw：`rw` 可读写、`r` 只读、`w` 只写（空=未标注）
- **其他型号/固件请用 `get_device_spec` 现查现用**——名字和 siid.piid 可能不同，别照抄。

| 属性名 | siid.piid | 类型 | rw | 中文说明 | 值域 / 枚举 |
|---|---|---|---|---|---|
| `on-2` | 2.1 | bool | rw | Switch Status / 开关 |  |
| `mode` | 2.2 | uint | rw | Mode / 模式 | 2=制冷; 3=除湿; 4=风扇; 5=制热 |
| `fault` | 2.3 | string | r | Device Fault / 故障（不使用） |  |
| `target-temperature` | 2.4 | float | rw | Target Temperature / 设定温度 | range 16,31,0.5 |
| `eco` | 2.7 | bool | rw | ECO / ECO节能模式 |  |
| `heater` | 2.9 | bool | rw | Heater / 辅热功能 |  |
| `dryer` | 2.10 | bool | rw | Dryer / 干燥功能 |  |
| `sleep-mode` | 2.11 | bool | rw | Sleep Mode / 标准睡眠 |  |
| `target-humidity` | 2.14 | uint | rw | Target Humidity / 设定湿度 | range 0,100,1 |
| `un-straight-blowing` | 2.15 | bool | rw | Unstraight Blowing / 防直吹 |  |
| `favorite-on` | 2.19 | bool | rw | Favorite On / 喜好模式开关 |  |
| `favorite-type` | 2.20 | uint | rw | Favorite Type / 喜好模式类型 | 0=Cloud Recommendation; 1=Custom |
| `fan-level` | 3.2 | uint | rw | Fan Level / 风机档位 | 0=自动; 1=一档; 2=二档; 3=三档; 4=四档; 5=五档; 6=六档; 7=七档; 8=null |
| `vertical-swing` | 3.4 | bool | rw | Vertical Swing / 上下摆风 |  |
| `vertical-swing-included-angle` | 3.6 | uint | rw | Vertical Swing Included Angle /  上下扫风夹角 | 0=关闭; 2=向上; 3=中间; 4=向下; 7=偏上; 8=偏下 |
| `temperature` | 4.7 | float | r | Temperature / 温度 | range -50,150,0.1 |
| `relative-humidity` | 4.9 | uint | r | Relative Humidity / 相对湿度 | range 0,100,1 |
| `alarm` | 5.1 | bool | rw | Alarm / 提示音 |  |
| `on-6` | 6.1 | bool | rw | Switch Status / 开关 |  |
| `brightness` | 6.2 | uint | rw | Brightness / 亮度 | 0=自动; 1=中亮; 2=High |
| `filter-life-level` | 21.1 | uint | r | Filter Life Level / 滤芯剩余寿命 | range 0,101,1 |
| `cooling-effect` | 25.1 | uint | rw | Cooling Effect / 制冷效果 | 1=弱冷; 2=小冷; 3=舒适; 4=大冷; 5=强冷 |
| `heating-effect` | 25.2 | uint | rw | Heating Effect / 制热效果 | 1=弱暖; 2=小暖; 3=舒适; 4=大暖; 5=强暖 |
| `relieve-air-deflector-condensation` | 25.3 | bool | rw | Relieve Air Deflector Condensation / 缓解导风板凝水 |  |
| `cooling-outdoor-fan-noise-reduction` | 25.4 | bool | rw | Cooling Outdoor Fan Noise Reduction / 制冷室外风扇降噪 |  |
| `cooling-indoor-fan-noise-reduction` | 25.5 | bool | rw | Cooling Indoor Fan Noise Reduction / 制冷室内风扇降噪 |  |
| `heating-outdoor-fan-noise-reduction` | 25.6 | bool | rw | Heating Outdoor Fan Noise Reduction / 制热室外风扇降噪 |  |
| `heating-indoor-fan-noise-reduction` | 25.7 | bool | rw | Heating Indoor Fan Noise Reduction / 制热室内风扇降噪 |  |
| `improve-heat-tar-temp-stop` | 25.9 | bool | rw | Improve Heat Tar Temp Stop / 制热达温停机改善开关 |  |
| `time-count` | 8.5 | uint | r | time-count / 每日开机时间 | range 0,9999,1 |
| `total-battery` | 8.6 | float | r | total-battery / 总耗电量 | range 0,999999.99,0.01 |
| `clean` | 9.1 | string | rw | clean / 自清洁 |  |
| `examine` | 9.2 | string | rw | examine / 机组体检开关 |  |
| `error` | 9.3 | string |  | error / 故障 |  |
| `running-duration` | 9.5 | float | r | running-duration / 累计运行时长 | range 0,876000,0.1 |
| `clean-process` | 9.6 | uint | r | clean-process / 自清洁进度 | range 0,100,1 |
| `fan-percent` | 10.1 | uint | rw | fan-percent / 风速百分比 | range 0,101,1 |
| `timer` | 10.3 | string | rw | timer / 定时 |  |
| `sleep-diy` | 10.4 | bool | rw | sleep-diy / diy睡眠 |  |
| `secondpart-of-hswing` | 10.5 | bool | rw | secondpart-of-hswing / 左右摆风中第二个摆风分区 |  |
| `humidity-range` | 10.6 | string | r | humidity-range / 根据温度等返回可调节的湿度范围 |  |
| `off-flag` | 10.8 | bool | w | off-flag / 关机下不执行标志位 |  |
| `tp-and-humidity` | 10.9 | float | r | tp-and-humidity / 温湿度传感器中的温度 | range -50,150,0.1 |
| `room-size` | 10.16 | uint | rw | room-size / 房间面积 | 0=Default; 1=Room1; 2=Room2; 3=Room3; 4=Room4; 5=Room5; 6=Room6 |
| `maxfan-select` | 10.18 | bool |  | / MAX风挡选择开关 |  |
| `like-diy` | 10.20 | bool | w | / diy喜好模式 |  |
| `indoor-pipe-temp` | 12.1 | float | r | indoor-pipe-temp / 室内管温 | range -50,150,0.1 |
| `indoor-fan-speed` | 12.3 | uint | r | indoor-fan-speed / 室内风机转速 | range 0,2000,1 |
| `real-heater-switch` | 12.4 | bool | r | real-heater-switch / 电加热实际开关 |  |
| `realindoor-fan-lever` | 12.5 | uint | r | realindoor-fan-lever / 室内风机实际风挡 | 1=Lever1; 2=Lever2; 3=Lever3; 4=Lever4; 5=Lever5; 6=Lever6; 7=Lever7; 8=Lever8; 9=Lever9; 0=Lever0 |
| `lightactivated-level` | 12.6 | uint | r | lightactivated-level / 光敏实际档位 | 0=Off; 1=Middle Light; 2=High Light |
| `outdoor-temp` | 12.7 | float | r | outdoor-temp / 室外环境温度 | range -100,150,0.1 |
| `outdoor-pipe-temp` | 12.8 | float | r | outdoor-pipe-temp / 室外管温 | range -100,200,0.1 |
| `outdoor-exhaust-temp` | 12.9 | float | r | outdoor-exhaust-temp / 室外排气温度 | range -100,200,0.1 |
| `outdoor-fan-lever` | 12.10 | uint | r | outdoor-fan-lever / 室外风机档位 | 0=Lever0; 1=Lever1; 2=Lever2; 3=Lever3; 4=Lever4; 5=Lever5; 6=Lever6; 7=Lever7; 8=Lever8; 9=Lever9 |
| `compressor-frequency` | 12.11 | float | r | compressor-frequency / 压缩机运行频率 | range 0,200,1 |
| `fourway-valve-switch` | 12.12 | bool | r | fourway-valve-switch / 四通阀开关 |  |
| `outdoor-mach-current` | 12.13 | float | r | outdoor-mach-current / 外机电流(1A);电流变化就上报一次 | range 0,100,0.1 |
| `outdoor-mach-voltage` | 12.14 | float | r | outdoor-mach-voltage / 外机电压(1V);每10s就上报一次 | range 0,1000,1 |
| `expansion-valve` | 12.15 | uint | r | expansion-valve / 膨胀阀开关了；变化10P就上报 | range 0,1000,1 |
| `longitude-latitude` | 12.16 | string | rw | longitude-latitude / 插件所处位置经纬度 |  |
| `air-fresh-fan-speed` | 12.17 | uint | r | air-fresh-fan-speed / 新风机转速，转速变化50转就上报 | range 0,5000,1 |
| `dew-point-temper` | 12.21 | float | r | dew-point-temper / 防凝露-露点温度 | range -100,200,0.1 |
| `version` | 12.22 | string | r | version / 空调版本信息 |  |
| `external-serial-no` | 12.23 | string | r | external-serial-no / SN信息 |  |
| `bk-serial-no` | 12.24 | string | r | bk-serial-no / 板卡SN信息 |  |
| `module-temp` | 12.25 | float | r | / 模块温度（压缩机） | range 0,200,0.1 |
| `fault-value` | 13.1 | int | r | fault-value / 故障信息上报 | 0=No Failure; 4=F2.4; 5=F3.2; 6=P1; 7=P2.1; 8=P2.2; 9=P2.3; 10=P2.4; 11=P2.5; 12=P4; 13=P5; 14=P6; 15=P8; 16=PA; 17=PC; 18=U2; 19=U3; 20=U4; 21=U5; 22=U6.1; 23=U6.2; 24=U8; 25=U0; 26=C1; 27=C2; 28=C3; 29=C4; 30=C5; -4=F2.4 CLEAR; -5=F3.2 CLEAR; -6=P1 CLEAR; -7=P2.1 CLEAR; -8=P2.2 CLEAR; -9=P2.3 CLEAR; -10=P2.4 CLEAR; -11=P2.5 CLEAR; -12=P4 CLEAR; -13=P5 CLEAR; -14=P6 CLEAR; -15=P8 CLEAR; -16=PA CLEAR; -17=PC CLEAR; -18=U2 CLEAR; -19=U3 CLEAR; -20=U4 CLEAR; -21=U5 CLEAR; -22=U6.1 CLEAR; -23=U6.2 CLEAR; -24=U8 CLEAR; -25=U0 CLEAR; -26=C1 CLEAR; -27=C2 CLEAR; -28=C3 CLEAR; -29=C4 CLEAR; -30=C5 CLEAR; 31=U1.3; 32=U4; 33=E2; 34=E2; 35=E2; -31=DU4; -32=DE2; -33=DE2; -34=DE2; -35=DE2; 47=F5; -47=F5 CLEAR |
| `auto-cooling` | 16.1 | string | rw | auto-cooling / 自动制冷 |  |
| `automatic-heating` | 16.2 | string | rw | automatic-heating / 自动制热 |  |
| `auto-dry` | 16.3 | string | rw | auto-dry / 自动除湿 |  |
| `run-dark-sleep` | 16.10 | bool | rw | run-dark-sleep / 空调运行时，室内灯光变暗，开启睡眠模式 |  |
| `mosquito-life-rest` | 19.1 | bool | w | mosquito-life-rest / 驱蚊滤网重置 |  |
| `mosquito-life` | 19.2 | uint | r | mosquito-life / 驱蚊滤网剩余 | range 0,101,1 |
| `user-defined-mode` | 23.1 | string | r | / 自定义的喜好模式数据 |  |
| `inner-unit-parm` | 39.1 | string | rw | / 内机参数 |  |
| `outdoor-unit-parm-a` | 39.2 | string | rw | / 外机参数8-1 |  |
| `outdoor-unit-parm-b` | 39.3 | string | rw | / 外机参数8-2 |  |
| `outdoor-unit-parm-c` | 39.4 | string | rw | / 外机参数8-3 |  |
| `outdoor-unit-parm-d` | 39.5 | string | rw | / 外机参数8-4 |  |
| `outdoor-unit-parm-e` | 39.6 | string | rw | / 外机参数8-5 |  |
| `outdoor-unit-parm-f` | 39.7 | string | rw | / 外机参数8-6 |  |
| `outdoor-unit-parm-g` | 39.8 | string | rw | / 外机参数8-7 |  |
| `outdoor-unit-parm-h` | 39.9 | string | rw | / 外机参数8-8 |  |

## 动作（run_device_action）

- `reset-filter-life`（siid 21, aiid 1）：Reset Filter Life / 重置滤芯
- `restore-default-settings`（siid 25, aiid 1）：Restore Default Settings / 恢复默认设置

> 动作只有上面两个：重置滤芯、恢复默认设置。开关/模式/温度等都走属性，不走动作。

## 只写属性（没有读回价值）

- `off-flag`（10.8，bool）：off-flag / 关机下不执行标志位
- `like-diy`（10.20，bool）： / diy喜好模式
- `mosquito-life-rest`（19.1，bool）：mosquito-life-rest / 驱蚊滤网重置

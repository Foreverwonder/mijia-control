# mijia-control

让 AI Agent 直接控制你家米家设备的 Agent Skill —— 重点是把小米空调的开关、温度、模式、风速、摆风和状态读数交给 AI，用嘴指挥。

底座是 [Do1e/mijia-api](https://github.com/Do1e/mijia-api)（GPL-3.0，支持 Python API / CLI / MCP）。这个仓库只放「怎么用 + 实测踩过的坑 + 机型属性速查」，不包含对方的库代码。

## 能干什么

- 读：电源、模式、设定温度、风速档位、摆风角度、ECO、睡眠、辅热、干燥、防直吹、屏幕亮度、室内外温度、室内湿度、管温、压缩机频率、耗电统计……
- 写：开/关机、16–31℃ 调温（0.5 一档）、制冷/除湿/送风/制热、自动或 1–7 档风速、上下摆风与角度、睡眠、ECO、辅热、干燥、防直吹（制冷/除湿）、提示音、屏幕开关/亮度、目标湿度
- 动作：重置滤芯、恢复默认设置（危险，别乱用）
- 查询：设备清单、家庭/房间、手动场景、耗材、每日/每月耗电量

## 安装

```bash
# 需要 Python ≥ 3.10
uv tool install "mijiaAPI[mcp]"     # 或: pip install "mijiaAPI[mcp]"
mijiaAPI login                      # 用米家APP扫终端里的二维码
```

登录凭证存在 `~/.config/mijia-api/auth.json`，约 30 天自动续期。**不要提交、不要外发。**

接进支持 MCP 的客户端（例如 WorkBuddy / Claude 等）：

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

Windows 建议 `command` 写 `mijiaAPI.exe` 的绝对路径；加完记得在客户端里点「信任/启用」。

## 使用

把 `SKILL.md` 和 `references/` 放进你的 Agent Skill 目录，或者直接把 `SKILL.md` 喂给 Agent。然后说人话就行：

- 「看一下空调现在什么状态」
- 「制热调到 22 度、一档风」（如果它说防直吹开不了，正常的，制热不支持）
- 「空调关了」
- 「昨天用了多少电」
- 定时 / 夜间控温：把 `tools/night_control.py` 挂到 hourly 的 automation 或计划任务上，它会按室温调温、到点关机（见 SKILL.md 第 8 节）

## 实测学到的事（详见 SKILL.md）

- 必须先开机再改模式/温度，否则可能报 `-704053100`
- **制热模式不能开防直吹**（写 `un-straight-blowing="true"` 被拒）
- 属性名带连字符（`on-2`、`fan-level`）原样传；`on-2` 是电源，`on-6` 是显示屏
- MCP 写属性的 `value` 一律传字符串：`"true"` / `"22"`
- 同一账号别并发调用，串行、间隔 ≥0.2s
- 写完一定读回核对；不是所有 spec 属性都真的有值（有 20 多项本机不返回）

## 许可与致谢

- 底座：[Do1e/mijia-api](https://github.com/Do1e/mijia-api)（GPL-3.0）
- 本项目为第三方非官方工具，仅供学习交流；使用风险自担，与小米官方无关。

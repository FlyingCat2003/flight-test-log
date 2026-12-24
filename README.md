# 试飞记录整理 · Flight Test Log

把称重照片、多个机位的视频和现场反馈，整理成一份按架次编排的中文试飞记录。适用于 Codex，可输出本地 Markdown，也可在具备访问权限时更新飞书文档。

## 安装

在 Codex 对话里发送下面这句话。

```text
请用 $skill-installer 从 https://github.com/FlyingCat2003/flight-test-log/tree/main/flight-test-log 安装 flight-test-log。
```

也可以用 GitHub 的 **Code → Download ZIP** 下载仓库。解压后，找到直接包含 `SKILL.md` 的 `flight-test-log` 文件夹，将这一整个文件夹复制到 `$CODEX_HOME/skills/`。没有设置 CODEX_HOME 时，Windows 使用 `%USERPROFILE%\.codex\skills\`，macOS 和 Linux 使用 `~/.codex/skills/`。已有同名技能时，先比较并备份自己的修改。

安装后新开一次对话，输入 `$flight-test-log`。目录应当像这样。

```text
skills/
└── flight-test-log/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── assets/试飞记录模板.md
    └── scripts/flight_evidence.py
```

## 第一次使用

只用一段文字就能试用。以下数据均为虚构。

> 用 $flight-test-log 整理本次试飞，先给我本地草稿。试验机 X 号，实际起飞 960 g，目标 1.2 kg。两段视频是同一次手抛的不同机位。操作者反馈转弯时动力有短暂停顿，原因未知。

有附件时可以这样调用。

> 用 $flight-test-log 把今天的称重照片、飞行视频和口述反馈按架次整理。能确认的扑频才写，最后列出改进方案和复测项。

> 用 $flight-test-log 修正这份记录里的起飞总重，保留现场人员补写的内容和已有附件。

[查看中文记录模板](flight-test-log/assets/试飞记录模板.md) · [查看技能说明](flight-test-log/SKILL.md)

## 功能和依赖

| 需要做的事 | 使用条件 |
| --- | --- |
| 整理文字、更新记录、区分实测与目标 | 支持技能的 Codex |
| 核对素材、查找完全重复的文件、根据峰值时间估算局部扑频 | 可选 Python 3.10+ |
| 提取视频时长、帧率和音轨信息 | 另需 FFmpeg 或 imageio-ffmpeg |
| 核对画面和原声、匹配多个机位 | 需要能查看视频或读取相应片段的工具 |
| 更新飞书和定向分享 | 需要可用的飞书访问方式和对应文档权限 |

在仓库根目录可运行以下示例。按环境使用 `python`、`python3` 或 `py`。

```sh
python flight-test-log/scripts/flight_evidence.py cycles 1.0 1.25 1.5 1.75 2.0
python flight-test-log/scripts/flight_evidence.py media "front.mp4" "side.mp4" "scale.jpg"
```

第一条命令用 5 个同相位峰计算出 4 个完整周期，历时 1 秒，平均 4 Hz。第二条命令需替换为自己的文件路径。脚本只读取本地文件并输出 JSON，不自动识别翼拍或上传素材。

## 数据与分享

默认先整理草稿。需要写入飞书时，请指定目标位置。发布、通知对象和权限按当次要求处理。分享前请核对原片中的人员、位置和其他项目资料。飞书账号、项目文件、历史记录和 FFmpeg 均未随技能分发。


# 本地对比板

由执行任务的助手填写。用户只需要提供想法。依赖 Python 3.9+ 标准库，脚本本身不访问网络、不调用设计服务、不生成业务界面。研究、构思、画图坐标、可操作原型及渲染验收由助手完成。脚本仅负责记录提示、检查结构、排版草图和依据。没有 Python 时用同样字段在项目栈中画出对比。

命令在项目目录执行，`<skill>` 替换成安装目录，`docs/concept` 替换为项目允许的独立目录。不要在 Skill 安装目录里保存客户信息。

```sh
python -B <skill>/scripts/studio.py start "我的一句话" --topic "核心动作" --out docs/concept
python -B <skill>/scripts/studio.py check docs/concept/brief.json
python -B <skill>/scripts/studio.py build docs/concept/brief.json
```

第一步生成空白记录，按下述方式填充再检查。最后一步在相同目录写入 `board.html`。已有对比板且确认它是本次生成的文件时才加 `--force`。同目录存在 `prototype.html` 时会自动加入原型入口，其他工程另给原型链接。

| brief.json 字段 | 填写要求 |
| --- | --- |
| idea / title / job / assumptions | 原意、简短题名、核心动作和成功条件、可能改变选择的假设 |
| queries | 初始检索提示。改成实际检索的关键词，避免把敏感信息作为查询词 |
| status / limitations | researched 表示至少 3 个不同原始链接且有看图或实操依据。limited 表示只核实了部分材料。offline 允许空证据。写明未核对的信息 |
| evidence | 按引用顺序列对象，name 含产品、平台与阶段，kind 取 实操、看图、文档、用户材料。date 用 YYYY-MM-DD，url 填 HTTPS 原始来源，用户材料可省略。observed 只写观察，adopt 与 reject 写取舍和理由 |
| size | 统一的 [宽, 高]，使用目标设备的逻辑尺寸。桌面与移动需要分别研究时分开生成 |
| options | 每个对象包含 name、sources（从 1 开始的证据编号数组）、flow（首屏到完成）、cost（代价）和 zones（分区数组）。至少两个方向，最好用短标注 |
| pick / why | 推荐方案序号从 1 开始。根据当前人的任务对比最强备选，写出会改变推荐的条件 |
| direction / tools / checks | 视觉主张及落地参数、本次实际工具与仅调研项、实测结果与遗漏。验证前写待测，复核后更新 |

一个分区写作 `["primary", "确认时间", 20, 570, 350, 64]`。从左上角起按 x、y、宽、高放置，使用整数，每个方案至少两个分区，保留边距和节奏。primary 标主操作，focus 标内容焦点，support 标辅助信息，nav 标导航。层叠按数组顺序绘制。长说明写入 flow。结构检查会拒绝重复分区、无效引用和越界，无法判断设计好坏、资料真伪或操作路径是否有意义。亲自打开对比板，在目标尺寸复核并修正。

对比板默认中文。其他语言项目在项目目录创建本地化副本，保留字段与转义。不要把业务示例内置到脚本或下一个项目。

# 本地对比板

由执行任务的助手填写。用户只需要提供想法。依赖 Python 3.9+ 标准库，脚本本身不访问网络、不调用设计服务、不生成业务界面。研究、构思、画图坐标、可操作原型及渲染验收由助手完成。脚本仅负责记录提示、检查结构、排版草图和依据。没有 Python 时用同样字段在项目栈中画出对比。

在允许存放预览的独立目录执行。要求从零且不看旧版时，使用工作区交付区中的全新目录，不进入旧项目。`<skill>` 替换成安装目录，`docs/concept` 替换为该隔离位置。不要在 Skill 安装目录里保存客户信息。

```sh
python -B <skill>/scripts/studio.py start "我的一句话" --topic "核心动作" --out docs/concept
python -B <skill>/scripts/studio.py check docs/concept/brief.json --visual --review
python -B <skill>/scripts/studio.py build docs/concept/brief.json --visual --review --portable
```

第一步生成空白研究记录。助手先完成线框，再给每个 options 项补齐下方 art 字段并渲染实图，最后校验和构建。最后一步在相同目录写入 `board.html`。已有对比板且确认它是本次生成的文件时才加 `--force`。实图模式每案独立指定入口。无 art 且不传 --visual 时保留旧版线框工作流。仅有线框时会检查同目录的 prototype.html。

| brief.json 字段 | 填写要求 |
| --- | --- |
| idea / title / job / assumptions | 原意、简短题名、核心动作和成功条件、可能改变选择的假设 |
| queries | 初始检索提示。改成实际检索的关键词，避免把敏感信息作为查询词 |
| status / limitations | researched 表示至少 3 个不同原始链接且有看图或实操依据。limited 表示只核实了部分材料。offline 允许空证据。写明未核对的信息 |
| evidence | 按引用顺序列对象，name 含产品、平台与阶段，kind 取 实操、看图、文档、用户材料。date 用 YYYY-MM-DD，url 填 HTTPS 原始来源，用户材料可省略。observed 只写观察，adopt 与 reject 写取舍和理由 |
| size | 统一的 [宽, 高]，使用目标设备的逻辑尺寸。响应式项目主尺寸用桌面，另填 review.mobile_size |
| options | 每个对象包含 name、sources（从 1 开始的证据编号数组）、flow（首屏到完成）、cost（代价）和 zones（分区数组）。默认三个方向，收窄展示须写范围原因 |
| pick / why | 推荐方案序号从 1 开始。根据当前人的任务对比最强备选，写出会改变推荐的条件 |
| direction / tools / checks | 视觉主张及落地参数、本次实际工具与仅调研项、实测结果与遗漏。验证前写待测，复核后更新 |

一个分区写作 `["primary", "确认时间", 20, 570, 350, 64]`。从左上角起按 x、y、宽、高放置，使用整数，每个方案至少两个分区，保留边距和节奏。primary 标主操作，focus 标内容焦点，support 标辅助信息，nav 标导航。层叠按数组顺序绘制。长说明写入 flow。结构检查会拒绝重复分区、无效引用和越界，无法判断设计好坏、资料真伪或操作路径是否有意义。亲自打开对比板，在目标尺寸复核并修正。

对比板默认中文。其他语言项目在项目目录创建本地化副本，保留字段与转义。不要把业务示例内置到脚本或下一个项目。

## 每案的视觉资料

在每个 `options[]` 对象中加入以下 `art` 结构。用本次设计的真实规格替换示例，颜色只展示字段格式。用户无需填写。`sources` 同时引用操作依据与该方向的作品出处。

```json
{
  "intent": "这个方向优先解决的问题",
  "type": "实际加载字体、字号与行高、字重、回退、标题和正文各自的职责",
  "layout": "关键轴线、间距、位置和窄屏重排规则",
  "palette": ["#F6F5EF", "#202020", "#2B4970"],
  "color": "各色的语义、风险和实际核查",
  "detail": "哪一处细节会随哪个状态变化",
  "revision": "从初稿观察到什么、调整什么、复看结果",
  "screen": "direction-a.png",
  "prototype": "direction-a.html"
}
```

- 用浏览器、设计画布或平台模拟器导出真实关键屏 PNG，保留同一设备宽高和像素比。`size` 为逻辑尺寸。不要把宣传拼图、设备壳或线框当作实图。把独立 PNG 和可选 HTML 与 brief.json 放在同一目录，文件名只用英数、下划线和短横线。原生原型可省略 prototype，另给试用方式。发布时保留同目录的字体、图像、脚本等依赖。
- 先按 [评稿方法](art-direction.md) 检查实图。脚本检查规格是否齐全、PNG 基本标记、尺寸一致性、字节完全重复的截图、同目录入口、声明的正文色对背景色的 4.5∶1 对比。palette 依次填背景、正文、强调和其他颜色。这些检查无法辨认假截图、视觉雷同、渲染字体或叠图上的文字对比。完整性和美感都需要打开结果复核。
- 每次改版重新渲染、核对交互和规格并更新板。三个模式分别检查成品、去色后的主次关系和主尺寸结构。点图进入交互，未指定原型时打开原尺寸图片。

## 新提案检查

新设计默认使用 `--visual --review`。旧简报仍可只用 `--visual`。每个方案的 `art` 另填 `type_test`（真实内容的两种试排取舍）和 `review_result`（看过样稿后的评审意见及处理）。每个方案的 `work` 填主参考作品编号，需列在该案 sources 里。来源充分时各案选不同原始作品。交互设计再补 `art.try`（请用户试的操作）、`art.motion`（触发、时间依据、打断、返回和减少动画）和独立 `art.prototype`。桌面和手机共用简报，`art.mobile_screen` 填同目录手机截图文件名。新简报顶层示意如下。

```json
{
  "review": {
    "mode": "interactive",
    "phase": "pending",
    "mobile_size": [390, 844],
    "motion_source": 4,
    "motion_observation": "来源中能核实的动作及本次选择的改变",
    "prompt": "实际给设计者的提问重点",
    "critique": "独立评稿或自审方式、发现和修订",
    "question": "点图体验。喜欢哪一版，也可以混搭。"
  }
}
```

- 纯静态任务 mode 填 static，可省略动效、原型和 mobile_size。仅设计单端交互时，不填 mobile_size，写 single_device_reason。只做一到两案时在 review.scope_reason 写明原因。来源受限时如实填 limited 或 offline，说明缺失。不要编造资料来满足检查。
- `--portable` 将同目录 PNG 和独立 HTML 内嵌进 board.html。仅用于无需独立字体文件、相对路径、登录、存储、网络或额外服务的离线样稿。查看器在沙箱中运行脚本，仍须亲测。关闭它可返回。点击手机切换实图，结构显示主尺寸。浏览器按需加载图片时应检查实际显示。不要把私密项目公开分享。
- 提案阶段只用 pending。推荐的 pick 和用户选择分开。用户明确选择后填 phase 为 selected，review.chosen 填从 1 开始的数组，review.reply 保留与决定有关的简短原话，review.scope 写具体采用范围。授权自行决定时填 delegated，也填写 reply 和 scope。正式制作前另运行 `python -B <skill>/scripts/studio.py check docs/concept/brief.json --visual --review --ready`。pending 必须失败。脚本只检验记录和文件，人仍需核对授权、试用入口、参考真实性和审美质量。
- 混搭时 chosen 列出所用的原始方向编号，scope 说明每个部件来自哪一案，以及后来确定的配色和标志。局部变体的编号只在该轮内使用。若用户还要看合并效果再决定，保留 pending 和已确定的约束。
- 两种模式的内嵌原型都在沙箱内运行。普通模式下，可信原型如需同源存储等能力，可展开「查看设计参数」并选择「独立打开原型」。单文件模式只适用于自包含原型。

# UI from Idea　从一句话到新界面

一个让 Codex 主动做产品调研、探索布局、制作与验证原创 UI 的开源 Skill。适合还说不清具体页面、只有一个使用场景的时候。

**Give it a rough idea.** Research real products and credited design work. Compare independent, fully rendered art directions at the same scale, then test the interaction that matters.

**v1.2 · 先试用，再选定。** 先看成熟产品的真实操作和设计师的作品，再用同一份内容比较三套不同的字体、布局和动效。你可以直接选一套，也可以说「标题用第二套，结构用第一套，保留第三套的过渡」。技能会把选择合成一份可试的样稿，保留你已确定的部分。

只想再看看颜色和标志时，可以在同一画面上分别切换。响应式项目同时交付电脑和手机实图。选定设计后再按授权范围实施，发布和同步另行核对。[了解如何提案、评稿与混搭](skills/ui-from-idea/references/review.md)

[下载安装包](https://github.com/YShenc233/ui-from-idea/releases/latest/download/ui-from-idea.zip) · [下载离线案例](https://github.com/YShenc233/ui-from-idea/releases/download/v1.1.0/night-ferry-example.zip) · [查看设计方法](skills/ui-from-idea/SKILL.md) · [MIT](LICENSE)

![从一句播客想法出发，三套可交互的视觉方案](docs/preview.png)

## 只说这一句就够了

```text
$ui-from-idea 我想做个睡前听播客的小东西，早上常常找不到昨晚听到哪儿了。
```

这个例子里，定时停止的时间很容易记录。但人可能早就睡着了。于是设计中多了一个小动作 **开始播放时留下一道刻度**。早晨同时显示起点和停止处，可以直接退回去听，也可以在两者之间拖动。没有推测用户的入睡时间。

起点来自三个不同的问题。今晚想听什么？想听多久？上次听到哪？三种回答改变了最大区域给谁、第一步按哪里和第二天如何回来。所有方案使用同一个节目和设备尺寸。

实际查阅了 [Pocket Casts 的定时入口](https://support.pocketcasts.com/knowledge-base/sleep-timer/)、[Apple 播客的操作指南](https://support.apple.com/guide/iphone/play-podcasts-on-iphone-iph3a22707a5/ios)、[Libby 的位置回看](https://help.libbyapp.com/en-us/6285.htm)与[定时设置](https://help.libbyapp.com/en-us/6049.htm)。[研究记录](docs/example/brief.json)区分实际看到的界面和文档描述。视觉判断另有出处。设计过程及取舍见 [独立提案方法](skills/ui-from-idea/references/art-direction.md)。

| 方向 | 作品与判断 | 如何落在本次产品上 |
| --- | --- | --- |
| 海岛画刊 | [Pentagram · Travel + Leisure](https://www.pentagram.com/work/travel-leisure/story) 的封面为标题保留负空间 | 保留整张海景，让宋体标题从海面深色处读出 |
| 床头计时器 | [Braun · BC22](https://braun-clocks.com/collections/alarm-clocks/products/bc22-braun-classic-analogue-alarm-clock-black-1) 的表盘强调读数 | 刻度与精确数字共用同一中心，触控选项退到外侧 |
| 潮汐回放 | [Giorgia Lupi 团队 · Data Items](https://www.pentagram.com/work/data-items-a-fashion-landscape) 将记录按关系组织 | 起止时刻与进度共享一条时间轴，模拟次日后可回看区间 |

以上是本项目对公开作品的独立解读。三案并非由所提设计师或机构创作。

解压离线案例，打开 `board.html`，可切换实图、灰度盲看和线框，展开每案设计参数。点任意一张图，选择 15 分钟，播放后点「模拟次日」，再试「回到睡前」。这是无声、单次会话的交互演示。原型位于 [docs/example](docs/example)，不会随 Skill 安装。

## 安装和使用

在有 Skill Installer 的 Codex 中发送下面一行，完成后重新打开 Codex。

```text
$skill-installer 请从 https://github.com/YShenc233/ui-from-idea/tree/main/skills/ui-from-idea 安装 ui-from-idea
```

也可以解压安装包，把其中的 `ui-from-idea` 文件夹放进 `~/.codex/skills/`，确认其下直接有 `SKILL.md`。手动升级前保留自己的修改。若在其他智能体中使用，请确认宿主支持 Agent Skills。

接下来给出一个想法即可。平台、必须保留的功能或不希望使用的服务都可以顺手补充。

```text
$ui-from-idea 门店主管每周都为员工排班发愁，我希望一眼能发现冲突，主要用电脑。
$ui-from-idea 我想让第一次去美术馆的人在一小时内看到喜欢的作品，手机上用。
$ui-from-idea 给独立研究者设计一个阅读工具，有些论文之间的矛盾我总是记不住。
```

## 每个新项目都重新走一遍

| 步骤 | 实际要解决的问题 | 可核对的结果 |
| --- | --- | --- |
| 理解任务 | 用户在什么情况下打开，最怕哪一步出错 | 一条主路径、暂定假设及可推翻它的条件 |
| [调查成熟产品](skills/ui-from-idea/references/research.md) | 同类和相邻行业如何解决同一动作 | 查阅日期、原始出处、亲眼所见、推断和舍弃理由 |
| [核对设计工具](skills/ui-from-idea/references/tools.md) | 今天有什么能力可用，能否交付可编辑结果 | 官方文档、当前环境、实际调用与替代路径 |
| [推演布局与视觉](skills/ui-from-idea/references/design.md) | 该把最宝贵的空间和注意力给谁 | 两到三条不同的路径与灰度对比，包含推荐依据 |
| [试用与选择](skills/ui-from-idea/references/review.md) | 看过真实画面后，哪些部分值得保留 | 可试用的提案、独立评稿或自审、明确的选择与待定项 |
| 制作 | 怎样保留用户实际选中的效果 | 选定方案的关键流程和各目标尺寸的实现 |
| [验收](skills/ui-from-idea/references/verification.md) | 长内容、误操作和设备变化时是否仍成立 | 渲染图、操作结果、修正记录和未验证项 |

## 工具边界

联网调研由使用此 Skill 的智能体执行。每次任务都应核对近期官方资料和可用连接，例如 [Figma MCP](https://developers.figma.com/docs/figma-mcp-server/write-to-canvas/)、[Penpot](https://help.penpot.app/mcp/) 和 [Stitch](https://blog.google/innovation-and-ai/models-and-research/google-labs/stitch-updates/)。这些服务无需全部安装。离线或无权限时标记证据缺口，用本地能力继续。示例用 imagegen 生成海岛图像，HTML、CSS、SVG、FontTools 和 Playwright 完成制作与验证。

[对比板小工具](skills/ui-from-idea/references/board.md)使用 Python 3.9+ 标准库。由智能体填写记录、绘制分区和完成产品设计。脚本只在本地校验并排版，可脱离智能体重建示例。

```sh
python -B skills/ui-from-idea/scripts/studio.py check docs/example/brief.json --visual
python -B skills/ui-from-idea/scripts/studio.py build docs/example/brief.json --visual --force
```

上面的单端示例沿用旧版简报。新提案加 `--visual --review` 检查参考、试排和反馈。制作前再加 `--ready`，未选定且未授权自行决定时会提示先展示样稿。原型无需外部资源时，构建命令可加 `--portable` 输出单个离线文件。详见[参数和示例](skills/ui-from-idea/references/board.md)。

示例的离线字体子集及独立授权见 [字体来源](docs/example/fonts/NOTICE.md)。项目代码和原创文档按 [MIT 许可证](LICENSE) 开源。引用的第三方产品及服务各自保留其权利。

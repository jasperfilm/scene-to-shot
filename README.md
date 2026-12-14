# Scene to Shot · 影视创作顾问

简体中文 / [English](README.en.md)　·　[安装演示](docs/install.md)　·　[改稿对照](docs/before-after.md)　·　[版本记录](CHANGELOG.md)

**把一场戏从剧本带到排练现场，再检查拍摄计划能否落地。** Scene to Shot 是给编剧、导演和摄制组的开源工具包。用它改对白、排走位、设计镜头，或用独立的 Python 工具核算镜头时长、排期和预算。

创作指南采用 [Agent Skills 格式](scene-to-shot/SKILL.md)，可由兼容的 AI 助手读取。指南、工作表和多数终端提示以中文编写。创作时可以分别指定对白和工作笔记的语言，输出质量取决于所用模型。

> **《送修单》**　父亲明天退休。他告诉接班的女儿，九点开门，八点五十到。女儿在送修单上签了自己的名字。他把前门钥匙放到她手边，关掉闹铃。<br>
> **父亲**　那我几点来？

[从第一稿到分镜](scene-to-shot/examples/receipt.md)里，这句问话占了最后一镜。拿掉它，女儿仍然接了店，但父亲的不舍还剩多少？可以先看[前后对照](docs/before-after.md)，再跑下面的小实验。

## 一分钟试用

完整项目根目录下，使用 Python 3.9 或更新版本。只需标准库。仅体验创作也可以直接让助手读取 [SKILL.md](scene-to-shot/SKILL.md)。

~~~bash
python3 -B tools/demo.py
~~~

~~~text
PASS   720 frames / 30 s / CNY 3300.00 / 200.00 left
CAUGHT remove 12e / 576 frames / -144 frames
DEMO   temporary project only
~~~

演示把技能复制到临时项目，跑原计划，再在副本上删掉 12e，结束后清理临时文件。要装进自己的项目，按[安装指南](docs/install.md)选择完整项目或精简单包。当前候选版为 **1.0.0-rc.2**。

在支持技能的助手中选择 scene-to-shot，或让能读取项目文件的助手打开 [SKILL.md](scene-to-shot/SKILL.md) 和相关指南。试试下面的请求。

> 改一场 30 秒的交接戏。父亲想退休，又舍不得离开修理铺。两个人，一个机位，最后只留一句问话。父亲的最后一句保留英文 “What time should I come in?”。用中文写导演笔记，给我能排练的动作，再指出哪里可能拍不清。

## 从手头的问题开始

| 遇到的问题 | 先看 | 可以拿走的成果 |
|---|---|---|
| 人物直接说出了所有心思 | [单场戏与喜剧](scene-to-shot/references/scene.md) · [末班渡船](scene-to-shot/examples/ferry.md) | 可排练的对白和替代动作 |
| 第三集忘了前两集的决定 | [失物招领处](scene-to-shot/examples/series.md) | 逐集兑现表、人物知情范围 |
| 机位不够，动作容易接错 | [调度](scene-to-shot/references/direction.md) · [表演](scene-to-shot/references/acting.md) | 走位、视线与道具复位点 |
| 台词塞不进五秒 | [剪辑与声音](scene-to-shot/references/edit.md) | 试读、停顿和反应时间的检查办法 |
| 纪实素材、影评和研究 | [三种练习](scene-to-shot/examples/lab.md) · [资料与隐私](scene-to-shot/references/library.md) | 可查的材料、创作推断及仍需核实的部分 |

[技能入口](scene-to-shot/SKILL.md)按任务连接 10 份指南和 [16 张工作表](scene-to-shot/templates/)。由宿主模型做创作判断。下面三个本地工具无需联网、API 密钥或第三方包。

~~~bash
python3 scene-to-shot/scripts/plan.py scene-to-shot/examples/plan.json
python3 scene-to-shot/scripts/locate.py scene-to-shot/examples/catalog.csv 证件 --class 01
python3 scene-to-shot/scripts/workbook.py shoot
~~~

依次核算帧数、已登记资源和费用，定位一份虚构材料，输出摄制工作表。详见[制片口径](scene-to-shot/references/production.md)及[检索参数](scene-to-shot/references/library.md)。定位默认隐藏标题和正文。只向宿主提供适合分享的内容，模型处理范围取决于客户端。核算通过不能证明演员能在规定时间内说完台词。

## 开发与授权

[贡献与验证](CONTRIBUTING.md) · [MIT 许可](LICENSE)。代码、文档和示例由 AI 辅助编写。人物、情节和报价均为演示设定。包内不附第三方书库、私人剧本或成片。自备资料保留原有权利，另行确认使用范围。

# 参与贡献 · Contributing

欢迎提交一个能复现的场景、一处让演员难执行的指令、一份翻译修正或脚本测试。先读[示例对照](docs/before-after.md)，小改动只需说明它改变了哪个判断。

We welcome scene exercises, rehearsal notes, translations and tool fixes. Start with [the worked example](docs/before-after.md). For a creative change, explain which choice it changes and when the old approach would still work.

## 公开材料 / Public material

- 用自编的最小样例复现。列出限制、实际表现、期望结果和能推翻建议的测试。未试拍或试听时明确标注。
- 请勿提交书摘、真实通告、未公开剧本、工作日志、账户信息、密钥或带人物身份信息的文件。隐私或安全问题只公开概括性的复现说明，敏感细节留待私下处理。
- Use original, fictional examples. Give constraints, actual behavior, the expected result and a way to test it. Label any untested assumptions. Keep unpublished scripts, excerpts, logs, credentials and personal data out of public submissions.
- 提交前确认你有权按本项目的 [MIT 许可](LICENSE)分享改动。Only contribute material you can share under this project's MIT license. Mention significant AI assistance and what you checked.

## 本地检查 / Local checks

在完整项目根目录运行。Run from the kit root using Python 3.9+.

~~~bash
python3 -B -m unittest discover -s tests -v
python3 -B tools/demo.py
python3 -B tools/package.py ../scene-to-shot-build
~~~

第三条命令需要一个尚不存在的项目外目录。产物为两个 ZIP 和 SHA256SUMS。添加文件请同步更新 [tools/package.py](tools/package.py) 的清单，保持技能单包自足。修改计划时同时核对中文拍摄稿、英文对照、演示输出和测试。不要直接把整个工作目录压缩分发。

The build destination must be new and outside this tree. Expect two ZIPs and SHA256SUMS. Add public files to the explicit [inventory](tools/package.py) and keep standalone links inside the skill. Update affected examples, translations and tests together. Avoid committing build output. If a check cannot run, state what remains unverified.

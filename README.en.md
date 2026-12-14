# Scene to Shot

[简体中文](README.md) / English · [Install](docs/install.md) · [Before and after](docs/before-after.md) · [Release notes](CHANGELOG.md)

**Take a scene from dialogue to rehearsal, then check the cut frame by frame.** A Chinese-first Codex skill for writers, directors and small crews. Give it a draft or a production constraint. No reference library is required.

> **The Repair Slip**<br>
> Tomorrow is Dad’s first day of retirement. He tells his daughter the shop opens at nine. She should be there at ten to. She signs her own name on the repair slip. He sets the front door key beside her hand and switches off his alarm.<br>
> **DAD**   What time should I come in?

The last shot carries that question. Cut it and the shop still changes hands. What happens to the father’s part of the story? [Compare the drafts and shot choices in English](docs/before-after.md), then try the edit locally.

## Try the sample

From the full kit root, with Python 3.9 or later, run the following command. On Windows, use a Python 3 launcher such as `py -3` in place of `python3`.

~~~bash
python3 -B tools/demo.py
~~~

~~~text
PASS   720 frames / 30 s / CNY 3300.00 / 200.00 left
CAUGHT remove 12e / 576 frames / -144 frames
DEMO   temporary project only
~~~

The demo stages a temporary Codex project, checks the budget and duration, then drops the last shot from a copy. It cleans up on exit. For a persistent project install, follow the [bilingual walkthrough](docs/install.md). Release candidate **1.0.0-rc.2**.

Ask Codex in the installed project or explicitly point a compatible assistant at [SKILL.md](scene-to-shot/SKILL.md).

> Use $scene-to-shot. In a 30-second scene a father hands over his repair shop to his daughter. He wants to retire but hates leaving. Give me playable actions, a single camera position and one final question. What could get lost in the frame? Answer in English.

The guides, worksheets and most command messages are in Chinese. Ask for output in your language. The host model handles creative decisions. The scripts use only the Python standard library and work offline.

## Choose a starting point

| Problem | Resource | Deliverable |
|---|---|---|
| Everyone says exactly what they mean | [Scene craft](scene-to-shot/references/scene.md) · [The last ferry](scene-to-shot/examples/ferry.md) | Dialogue, subtext and playable alternatives |
| A later episode contradicts a choice | [Lost and found](scene-to-shot/examples/series.md) | A ledger of what each character knows |
| A setup has to go | [Blocking](scene-to-shot/references/direction.md) · [Rehearsal](scene-to-shot/references/acting.md) | Sightlines and prop resets |
| A line has five seconds | [Sound and editing](scene-to-shot/references/edit.md) | A read-through plan including reaction time |
| A factual claim needs support | [Research practice](scene-to-shot/examples/lab.md) · [Local sources](scene-to-shot/references/library.md) | Separate observations, interpretations and gaps |

[Browse 10 guides](scene-to-shot/references/) and [16 worksheets](scene-to-shot/templates/). Run the tools independently from the kit root.

~~~bash
python3 scene-to-shot/scripts/plan.py scene-to-shot/examples/plan.json --json
python3 scene-to-shot/scripts/locate.py scene-to-shot/examples/catalog.csv 证件 --class 01
python3 scene-to-shot/scripts/workbook.py shoot
~~~

The first checks cut length, registered resource conflicts and costs. The second finds a document in the fictional catalog and hides titles and excerpts by default. The third prints a production workbook. A valid schedule cannot tell you how fast an actor will deliver a line.

## Privacy and reuse

The tools require no API key. Keep sensitive material outside the kit. A connected assistant may send prompts and tool output to its provider. Use only materials you have permission to share.

[Contribute and test](CONTRIBUTING.md) · [MIT license](LICENSE). The code, documentation and fictional exercises were developed with AI assistance. Prices are illustrative. No external library, private script or film is bundled. Your own files remain subject to their original terms.

# AI adoption circuit

[Versión en español](README.md)

<a href="https://ferdinandozcc.github.io/circuito-adopcion-ia/"><img src="docs/cabecera.gif" alt="A short tour of the demo" width="100%"></a>

Getting people to use AI is important, and it is not enough. This repository is about what happens after the training, when that use has to become a new way of working and value that can be measured.

**[▶ Open the live demo](https://ferdinandozcc.github.io/circuito-adopcion-ia/)** · no install · it calls no model · the demo is in Spanish

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/en-scorecard-dark.svg"><img src="leeme/en-scorecard-light.svg" alt="211 people in 6 teams, a fictional group of agencies. 45.5% use AI every week, with 91% of staff already trained. 17 pilots, each against a bar set first, 7 scale, and code makes that call. 9 recipes published, 48.8% of their use comes from another team." width="100%"></picture>

A company can train almost all of its staff, give everyone access and still have fewer than half using AI every week. The demo has two entrances, one for each team and one for whoever runs the programme, because adoption has two sides.

## How it works

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/en-flow-dark.svg"><img src="leeme/en-flow-light.svg" alt="The circuit. A team finds its case (it picks a job of its own and says what would help), It becomes a pilot (if many look for it and it doesn&#x27;t exist yet), It is measured (against a bar set before it starts), Code decides (scale, fix, stop or keep measuring), A recipe is published (other teams use it and correct it)." width="100%"></picture>

The circuit runs both ways. What a team looks for reaches the programme without a form, and what a team publishes or corrects reaches the others.

## How it carries over to your company

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/en-adapt-dark.svg"><img src="leeme/en-adapt-light.svg" alt="Your teams. Six fictional teams here. Swap the generator for your own teams and the work they really do. Your bar. Set before the start, one for what automates and one for what augments. It doesn&#x27;t move to let a pilot pass. Your recipes. Each recipe has a team that maintains it and a version history. Credit goes to the team, never to a person. Your committee. One page that only quotes computed figures, all by team. A figure that isn&#x27;t in the facts fails the build." width="100%"></picture>

This repository has no licence, so it is used by permission. If you want to take it into your company, open an issue in the repository and we will talk.

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/strip-dark.svg"><img src="leeme/strip-light.svg" alt="Three questions, answered by tests. What can it touch, who is watching it, and how do we stop it. Each answer is the name of a test in this repo, so the names are in Spanish." width="100%"></picture>

## Try it

```bash
python -m circuito.demo        # regenerates the fictional data, always the same
python build.py                # builds the three pages in docs/, asistente.md and hechos.json
python -m pytest -q
```

Everything runs on Grupo Meridiana, a fictional group of agencies with six teams and 211 people. The data is generated for this demo. The method, the rules and the tests are real.

## What it shows and what it does not

It shows a method, and that its rules hold. The bar is set before the start, code decides each pilot, no figure is about one person and the committee page quotes only computed figures. Each rule has a test that carries its name.

It shows no results. The group and its figures are invented, so nothing here says how much AI saves or improves in a company.

It does not show that a model would keep these rules either. The tests watch a script that recognises words. A model in its place would have to pass a measure of its own, with a bar written before the first run, and that measure is not in this repository.

## The detail

<details><summary><b>What is in the demo</b></summary>

Getting people to use AI is important, and it is not enough. The real challenge is turning adoption into new ways of working, redesigned and AI-native processes, better decisions and measurable business value, by connecting technology, people and business transformation. This is a static, model-free demo of how I would run AI adoption across the teams of an agency group. Company and data are fictional. Teams discover their own use cases from their real work and get a chain of recipes (skills) to combine. A scripted, rule-based assistant handles the first conversation that would otherwise need a slot in an expert's calendar, and each conversation leaves a team-level record that shows up on the programme page, so knowledge flows from teams to the programme as well. The same catalogue and guardrails are generated as a ready-to-paste instruction file for an assistant on a real AI portal. The programme lead sees adoption by team, pilots judged against a bar fixed beforehand, what teams ask for and what moves between teams. Whole processes are shown before and after, measured in calendar days, handoffs and human decisions kept, with a rule that a redesign may never remove a human decision. Automation is measured in discounted hours. Augmentation is measured with a blind paired comparison, a second-rater agreement check and how often the person changed their own work, and it is never priced in euros. A 90-day view turns this into hypotheses, a per-team decision tree and team-level activation and retention. Code computes every number and the build fails if the committee page cites one that was not computed.

</details>

## Where it sits

It is one piece of a single way of working. The repositories are separate and none needs another to run.

| Repository | What it holds | What it does not | How it links to another |
|---|---|---|---|
| circuito-adopcion-ia, this one | The method for adoption by team, on an invented group | It runs no model | To none |
| [permeable](https://github.com/ferdinandozcc/permeable) | A map of a company with who owns each number, who decides and what each team has confirmed | It names no person, and only a team gives a confirmation | pmo-data-foundation keeps a copy of one export of it, pinned to a commit |
| [pmo-data-foundation](https://github.com/ferdinandozcc/pmo-data-foundation) | A weekly run on a fictional portfolio, with computed facts, a draft by a model, a check in code and a person's approval | Its check reads figures and dates, not words | It copies the map from permeable and proves on every change that the copy is that commit's |
| [overruled](https://github.com/ferdinandozcc/overruled) | Fixed cases that measure checkers, with what each gets right and wrong | It gives counts on few cases, never rates | It runs the check of pmo-data-foundation, pinned to a commit, and copies the number reader of Agents |
| [Agents](https://github.com/ferdinandozcc/Agents) | Small agents on one shared loop, with evals, approvals and recorded runs | Its runs with a model are started by a person | overruled copies its number reader, pinned to a commit |

The full method, the rules the code enforces and the limits are in Spanish, in [README.md](README.md) and [DETALLE.md](DETALLE.md).

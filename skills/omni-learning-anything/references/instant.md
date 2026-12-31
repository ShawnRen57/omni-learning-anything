# Instant learning · 即问即学

Use this route when the learner wants to understand **one thing now**. Teach in their language. The agent handles files and commands privately.

| Request | First move |
| --- | --- |
| “8 × 7 等于几？” | Answer in chat. No files or intake. |
| “为什么长方形的周长要乘 2？给三年级孩子讲懂。” | Show how two paths between opposite corners each add one length and one width. Let the child trace them. |
| “就按我手上的人教版第 85 页讲。” | Check volume, edition, printed page and diagram. If the page cannot be identified, ask for the page or cover. |
| “Teach me the argument in this paper in five minutes.” | Open the paper. Distinguish what the evidence shows from a stronger claim. Try one changed case. |
| “Just explain here. No file.” | Teach directly in chat with the requested source limits. No archive, automatic quiz or claims about saved progress. |
| “继续上次那一节。” | Use [study continue](study.md#resume-learning) in the original archive. |
| “做个七天学习计划。” | Use normal course intake and plan approval. |

## Teach first

1. Use the question, known background, time and language. Skip schedule, plan, goal surveys and installation menus. Ask only for a detail that changes the teaching, such as an unreadable problem or a conflicting book edition. If the requested chapter is too big, teach one coherent pass and state what remains. Never promise full coverage in five minutes.
2. Give the central insight early. Show one worked case, name the decisive observation and explain a likely wrong turn. Change one condition for an independent attempt. Reveal the reasoning after the task. Use the learner's own example when useful. Keep a no-practice request free of exercises. See [teaching checks](content.md#teach-the-deciding-detail).
3. Honor any named destination. Otherwise use one self-contained local HTML file for this lesson. Give the key explanation in chat too, so the learner need not open a file to get started. If the host cannot write or display files, give the explanation and disclose that no document or bookmark was created.

## Source and format

Use a new private folder outside the installed skill and other course archives. Keep the inputs as `lesson.json` and optional `settings.json`. Leave `config.json`, `data/Day01.json`, manifests, receipts and outputs to the helper. Use [setup](setup.md) for the selected route.

- [Textbooks](textbooks.md) require the actual edition, grade, relevant pages, verified original crop and strict binding. If the exact book is unavailable, request an accessible copy or explain the limitation. Never silently substitute another edition or invent an original.
- For a supplied reading, excerpt or exercise use [selected materials](materials.md) with exact locators. Stay strict when asked to teach from one source. Use the selected unit binding for [catalog items](courses.md). For open research, open and verify at least five relevant links, keeping optional reading separate.
- For pasted text, save just the supplied material as UTF-8 TXT. Run `OMNI materials import --file /lesson/source.txt`, then `OMNI materials select --id ID --version VERSION`. Save the returned object as `selection.json` and use it in `materials.selections` with `policy: "strict"`. Use `materials search` and `materials cite` with the selection before starting. Explain a raw locator in the learner's language while retaining its exact text.
- Follow the [document fields](commands.md#files). Author one lesson with `day: 1`, a title, an observable `objective`, positive `reading_minutes`, nonnegative `practice_minutes`, sections, sources and a [guided figure](figures.md). For practice with an answer in the handout mark `practice_flow` using **one-based authored sections**, before any automatic course header. For oral work or zero practice omit it. Omit the course calendar and tomorrow's preview.
- Settings may hold language, IANA timezone, learner baseline, daily_minutes (this session's cap), delivery and the source bindings. No time, weekdays, immediate_day01 or schedule. Use known local timezone and the learner's language, e.g. `{"language":"en","timezone":"Europe/London","daily_minutes":8,"baseline":"first encounter"}`. Without settings the helper uses the draft language or zh, UTC for source dates and the sum of the two minute estimates. Do not ask for a time zone just to create a file.

## Check and deliver

`OMNI` means the [installed command](commands.md) with this lesson's absolute project path. Omit `--config` when unneeded. Use the same settings and format flags in both calls. Repeat `--format` for extra copies.

```sh
OMNI instant check --input /lesson/lesson.json --config /lesson/settings.json --format html
OMNI instant start --input /lesson/lesson.json --config /lesson/settings.json --format html
```

Check is read-only. Solve the task yourself, confirm the diagram supports the explanation and fix any problems before starting. Start renders without a plan, approval or schedule. It never contacts a destination. Inspect each real file including all PDF pages, language, diagrams, task before solution and source locations. Repeating an identical start reuses the verified output. Use a fresh folder for a revised lesson.

For local PDF, HTML, DOCX or Markdown, run `OMNI instant finish --note "actual checks performed"` only after inspection. Return the verified primary file and requested copies. For cloud, Vault or host delivery use [the selected adapter](delivery.md) and normal `review --key Day01 --note …`, `publish --key Day01`, verify the receipt, then `delivered --day 1`. Never auto-publish or schedule. Day01 is an internal key. Complete refers to delivery only.

Offer one optional [short check](assessment.md) if appropriate. Ground the private question in the lesson and original evidence. Use a new case. Wait for the learner to start. Support feedback, a retry and [reading position](study.md#resume-learning) on this same lesson. Avoid announcing a course or promising future tasks.

## Expand a lesson

When the learner asks for a series or a course, run `OMNI instant context`. Reuse language, level, source locators, the verified edition and any relevant teaching suggestions. Read the local config to recover exact bindings. Delivery alone says nothing about understanding. If the learner needed help, model the first step on a fresh case. If they succeeded independently, shorten the recap. Keep individual answers, grades and open questions out of the plan.

Collect only missing course choices. Create a new [plan](commands.md#files) with a guided figure in the original archive's assets or a verified textbook crop. Recheck dates, citations and actual chapter boundaries. Omit `--config` to inherit settings or give overrides such as the new goal, budget and confirmed timing. To widen a reading, select units from the same snapshot and update each citation's selection hash after verifying the quote and locator. For a textbook use `textbooks bind` on the verified edition with the new pages and focus. The existing lesson’s retrieval commands stay confined to its selection. Inspect new pages directly in the verified original for the proposed plan. Use the new binding’s `selections[0].hash` for `material_ref.selection_hash`, keeping the original version and checked locator. Do not edit the original config. A different edition, source policy or destination needs a separately scoped course.

```sh
OMNI instant extend --destination /new-course --plan /work/plan.json --config /work/changes.json --consent "带我学完这一章"
```

Use the learner's actual expansion request. This creates a separate pending course with verified source assets. Switch to its project path, render and inspect the plan, send it to the learner and wait for explicit approval. Never treat the expansion request as plan approval, an automatic subscription or evidence that a day was completed.

# Learning from earlier attempts

Use for “换个例子考我”, review across days, preparing a new lesson, and questions about why a lesson changed. OMNI below means the installed `python .../scripts/omni_learning.py --project /absolute/course`. Operate the helpers yourself. The learner only needs to talk to you.

## Which idea needs attention?

Run `OMNI study concepts` for a concept history or `OMNI study plan` for today's choices. The first groups actual assessed attempts and supplies dates, effective judgments and evidence pointers. The second respects the review budget and suggests at most one item per concept. Inspect `study evidence --item ID` privately when needed to understand the learner's reasoning. A wrong choice can suggest a possible misconception. Check their explanation before asserting why they made it.

- A course-local `concept_id` names a single assessable rule, such as `task-completion`. Use the same ID and identical, scenario-independent `objective` when assessing that exact skill again. Keep different rules separate even within one section. Optionally list relevant `concept_ids` in each new plan day, including prerequisites that the day actually uses. An empty list means stay with the planned lesson. Never edit an approved plan to add tags.
- Items without an ID stay separate. Their variants inherit the original item identity. Older unreviewed schema 1 questions remain available for ordinary review. Never assign an earlier answer to a new quiz revision.
- Skips, pending feedback, excluded questions, disputed judgments and missing answers do not establish weakness. Avoid an inference while judgments or objectives conflict. Inspect and resolve the evidence first. A later correction changes the interpretation of that answer, not when it was given.
- Use the evidence in this course only. Keep IDs, mistakes, hints, exact answers, grading keys and private notes out of documents. No mastery percentages, new reminders or automatic quizzes.

## A new situation for the same rule

1. Offer only when the learner returns. If they have already asked to try one, proceed directly. `study plan` suggests a variant when a reviewed item is due on a later local day. The learner can also request it sooner. To repeat the original, use [study start](study.md#optional-review). To resume an unfinished variant, find its `review_item` in `quiz status`, call `study variant` with a new request ID and their request, omitting `--input`.
2. Use the original `id` from the plan (or `item` in `study concepts`). Privately inspect the source question in `learning/quizzes/DayNN.vR.json`, its reviewed lesson and the cited original. For a chosen goal check that the rule and premises fully support a different scenario. If the source is unavailable or a fresh question would add untaught material, explain briefly and offer to revisit the existing example.
3. Draft a private [schema 2 definition](assessment-schema.md) with one new question. Copy `key`, `revision`, `objective`, optional `concept_id` and the entire `source_refs` from that question. Supply a new ID, prompt, hints, reasoning and answer. Use `application` or `error_analysis`. Keep to the available minutes. Change the decision, representation or facts, so the learner has to apply the rule. Swapping a name or punctuation is insufficient. For example, after a booking assistant claims success with no order, try a cancellation with a verified cancelled status but no chat reply. Check that both verdicts follow from the specified goal. Follow [source and solution review](assessment.md#choose-and-verify-each-question) and solve from the public prompt alone.
4. Start with the actual request, for example
   ```sh
   OMNI study variant --item ORIGINAL_ID --input /private/fresh.json --minutes 2 --request-id try-hotel --consent "请换个情境再考我一次"
   ```
   This freezes the variant separately. Reuse the same request ID and payload on retry. Show only the returned learner-facing question and options. Wait. Use the existing [quiz answer, hint, feedback and correction controls](assessment-schema.md) with this attempt and question ID. A fresh case never replaces the original quiz or changes the reading position. Do not issue a new quiz revision just to vary a question.

## Before generating the next lesson

Run `OMNI study teaching` after `next` indicates `generate`. Match at most one option to a prerequisite or decision actually used in the approved day. With no relevant and reliable option, teach as planned. With an older plan lacking concept tags, check relevance against today's objective yourself. For a learner asking to follow the original plan, skip adaptation.

| Strategy | What to change in one existing section |
| --- | --- |
| `contrast` | Put two cases side by side, vary one decisive condition and explain why a tempting shortcut fails. |
| `fade_support` | Show a first step, then let the learner choose the deciding evidence with one fewer cue. |
| `new_context` | Give a short independent application in another setting. Avoid repeating the printed answer. |
| `advance` | Shorten familiar explanation and use the same time for today's next decision. Requires distinct, unaided applications on different local dates. |

Prepare a regular lesson draft. For a relevant adjustment, write a small private change file with exactly these fields, using the selected option's current `basis` and `strategy` and a one-based section. Supply the **whole replacement body** in the learner's language. Preserve the original citations, the section's job, the approved sources and the time budget.

```json
{"basis":"BASIS_FROM_TEACHING","strategy":"contrast","section":1,"body":"两位旅客都收到了同一个航班的报价。甲只要查价，乙要订好票。系统里没有订单。谁可以在这一步停下？甲可以。乙还要核对订单状态。现在看流程图，哪一步之后应当检查这个状态？"}
```

Run `OMNI study adapt --input /course/data/Day02.json --change /private/change.json`. Use its returned archive-relative **input** for `lesson-check`, inspection and `render`. The original draft stays intact. A changed grade, stale basis or edited draft calls for a fresh check. Review the actual new paragraph for accuracy, reading time and privacy. Maintain the approved plan and source boundaries. A new scope, pacing or course goal still needs [approval](study.md#future-plan-proposals).

For “为什么今天这样讲？”, use `OMNI study why --day 2`. Explain the earlier observation, the specific change and its purpose. If `evidence_current` is false, distinguish what informed the lesson then from the latest assessment. If unrecorded, say there is no verified decision on file. Never infer a private history from the published text. Reading a recommendation alone records no change. An applied basis is used only once in delivered lessons. Removing quiz attempts or review notes also removes saved teaching explanations.

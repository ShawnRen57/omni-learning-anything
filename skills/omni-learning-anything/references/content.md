# Teaching and evidence contract

For a focused request, follow [instant learning](instant.md) and use the teaching checks below. Curriculum and plan sections apply to courses.

## Curriculum
For vague/broad requests first use [intent.md](intent.md). Preserve explicit user intent, label assumptions, distinguish necessary prerequisites from enrichment, and map the ordered modules/days to observable outcomes. A plan should make its interpretation and boundaries visible. Concise but specific goals do not require expanding into an entire field. Check relevance, prerequisite order, examples and coherence rather than rewarding length or a large topic count.

Ask what the learner should be able to explain, distinguish or do. Divide the total duration into prerequisite-ordered phases. Every day gets a topic and a concrete output. Include retrieval practice and synthesis (e.g. every fifth day); review frequency is a design choice, not a claim of universal scientific optimality. A short course establishes a framework, not expertise in an entire field.

Choose the subject's natural forms of evidence and practice:
- Technology: systems, mechanisms, measurements, limits and societal choices.
- Economics/finance: opportunity costs, models and assumptions, data definitions and counterexamples. Educational cases are not personalized investment instructions.
- History: chronology, provenance, primary/secondary sources, competing explanations and evidential limits. Do not invent quotations or motives.
- Architecture: plan/elevation/section, material/structure/use, dated works and urban context. Images may illustrate but cannot prove a reconstruction.
- Music: listening, rhythm, pitch, timbre, form and cultural context. Western theory is one framework, not a universal description of all music.
- Career study: realistic decisions, cases and practice answers; never invent real interview questions, personal accomplishments or openings.

## Plan document
Include the learner brief, boundaries, outcomes, schedule, workload, visual overview, daily objectives, periodic review, and how to request feedback or revisions. Provide five or more useful expansion links for open-web courses. Follow the selected [material](materials.md) or [course](courses.md) source policy when one applies. Plan confirmation is distinct from delivery of Day01.

## Daily document
Suggested structure: navigation/goal; recall and motivating question; 2–3 concepts; worked example with assumptions; short practice with self-check; recap and next step. Adapt headings to subject. Word count is a diagnostic, not the objective. For 10–15 minutes, budget approximately 7–10 minutes reading/figure study plus 2–5 minutes practice. Time real reading during QA if possible, otherwise disclose estimate.

### Teach the deciding detail

Start with a decision the reader can picture. Explain unfamiliar terms where they first matter. Demonstrate the reasoning aloud in a worked case, then vary only the condition that would change the result. Point to the relevant mark on a figure or a passage. Let the reader use the idea independently in a different setting. For a factual or historical topic, compare what two sources actually establish and where an inference would overreach.

For instance, the same fare quote can complete a price check and leave a booking unfinished. Have the learner identify the two goals before introducing the term “completion criterion”. Then try a cancellation with a changed order status but no confirmation message. Name the decisive evidence in the solution and explain why a tempting alternative fails. Keep the model solution out of the question and avoid using that exact case in the private short check.

For a handout containing a worked example, an independent task and an in-document answer, mark their **one-based** section numbers in the lesson JSON, for example `"practice_flow": {"example": 2, "task": 4, "solution": 6}`. Use the actual order. The checker verifies separate sections and flags a copied solution. For an oral exercise, separate answer key or lesson without practice time, omit this field. In single-file HTML, readers can tap the diagram to enlarge it and tap again to restore it. The marked public solution starts collapsed. It begins on a new page in PDF and DOCX, and follows a divider in Markdown. Keep the heading neutral so it cannot give away the answer. Inspect the rendered order and solve the task independently in all cases.

Use [earlier evidence](adaptive.md#before-generating-the-next-lesson) only when it improves today's objective. Preserve the approved topic and the reader’s time. An answer can change an example without adding a second assignment.

### Check what the learner can now do

Answer the question in the first paragraph. Then show **why**. Give one case where a plausible shortcut would change the answer. Ask the reader to name the decisive observation before calculating or choosing. Use an example they can solve from the page alone. In feedback, point to the exact step to reconsider, then let them retry. Skip the trap if it distracts from a simpler objective.

For example, after tracing the four sides of a rectangle, ask which edges change when a bookmark gets one centimetre longer. A learner who says “one centimetre” can trace the two long edges. Someone who says “two” can explain why neither short edge changed. A fresh quiz can compare two different shapes with equal perimeter. Keep the new problem within the evidence on the page.

### Before rendering a lesson

Run `OMNI lesson-check --input /absolute/course/data/Day02.json` on the new draft, using the actual day and the course's `--project` path. It applies the normal input checks and compares the last two delivered lessons. Section numbers count authored sections from 1. Source IDs refer to today's draft. Repetition is a cue for editorial judgment. The report cannot judge understanding, factual accuracy, or the quality of a paraphrase.

1. **Name today's gain.** Use the approved outcome or derive a concrete action from the day's topic. Show what the learner will do differently. Inspect `similar_sections` as well as exact matches. Keep purposeful comparisons, especially when the reader has to make a different decision. Replace superficial renaming and stock explanations.
2. **Match the explanation to the task.** Demonstrate one example, then ask the learner to decide, calculate, point or explain using the taught evidence. Check the reasoning yourself. If a section or figure repeats, identify the new detail or comparison the learner needs. Retain the original image and page when using a textbook.
3. **Give the learner room to try.** When practice is planned, put the self-check prompt in its own section. Place any model solution later under a clearly marked heading or in a separate key. Explain why the answer follows and address one plausible error. In the rendered file check that the answer is easy to avoid while attempting the task. Keep private quiz answers out of the handout.
4. **Make the next step easy.** Include a short invitation in the learner's language, tied to this lesson. For example, “回到对话可以说‘用新情境考我一道第 2 课的题’，也可以说‘我读到反馈回路，先记在这里’。” Use [assessment](assessment.md) for optional checks within the practice budget. Keep them learner-initiated, light, and free of added reminders.

## Selected-material courses

When config contains `materials`, [materials](materials.md) governs source scope and provenance. Use exact selected versions, units and original locators. In strict mode use only bound material evidence. For material-first lessons cite that evidence and label permitted supplements. Re-read stable private sources locally. Keep teaching figures useful and distinguish original material from constructions. Check OCR and media directly before relying on them.

## Research
For open-web lessons and plans, search the web and open every cited source. For bound courses use the approved source scope. Favor original institutions, research papers, museum collections, scholarly editions, official statistics and named expert authors. Verify changing claims against current sources. Original older material may be best for established knowledge. Open extension links too. Mark paywalls or access limits. If content cannot be read, it cannot support a verified factual claim.

For each optional reading, identify the passage, example or figure and suggest a concrete action related to today's task. Put the most useful starting point first. `reused_sources` can include an authoritative source needed again. For `unchanged_source_notes`, check whether today's reader has a genuine reason to revisit that passage. Replace generic recommendations with a specific comparison or a more relevant verified source. Preserve exact material locators, approved unit mappings and required source counts. A changed note alone gives no assurance that the recommendation helps.

Use [S1] inline identifiers and matching source records: title, URL, publisher, publication date ("未标注" when genuinely unknown), checked_at ISO date, recommendation/evidence note. Fact, interpretation, simplified teaching model and hypothetical example must remain distinguishable. Keep paraphrases original; do not copy large source passages. Failure of search or source verification is not a successful new lesson.

## Images
Every document needs at least one pedagogical figure and its in-text explanation. For new plans and lessons follow [teaching figures](figures.md): set `visual_guides` in the course config, include the source-linked reading question and visible observation, and inspect the actual export at reading size. Plan visuals orient the course; lesson visuals answer a specific question. Reusing a multi-panel figure is acceptable if each lesson explicitly studies a different relevant panel. AI illustrations require real model generation, prompt provenance and a disclosure; check factual and visual errors. No AI-generated image is a primary historical source. For redistributed source images document permission/license independently of the code license. Do not bundle proprietary fonts.

## Acceptance
Inspect every page or the entire native rendered document at useful resolution. Check text, diagrams, captions, flow and clickable links; PDF additionally checks embedded fonts and LaTeX warnings. Markdown must resolve asset references; DOCX must embed them; cloud documents must have uploaded media and real readback. Save the actual inspection note. Content and visual inspection cannot be inferred from a successful exit code. User reading and mastery remain unknown unless the user supplies feedback.

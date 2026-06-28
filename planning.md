# Project 3 Planning: TakeMeter

> Write this document before collecting or labeling any data.
> Its label definitions are the spec — they're what I annotate against, what I prompt the baseline
> with, and what I evaluate the fine-tuned model's mistakes against. The more precise they are here,
> the less rework later.
> Update the Hard Edge Cases and AI Tool Plan sections during the project, and update this file before
> starting any stretch features.

---

## 1. Community

**Choice: r/soccer.**

r/soccer is one of the largest sports communities on the internet (~5M members) and it produces a huge
volume of text every single day: pre-match threads, live match threads, post-match tactical threads,
transfer-rumor discussion, and rolling general debate. That volume matters practically — I need at
least 200 collectible public examples, and a single big match weekend produces thousands.

More importantly, the *discourse quality varies enormously within the same thread*, which is exactly
what a quality classifier needs. A post-match thread will contain a 200-word breakdown of why a team's
press broke down, a one-line "he's washed, sell him" hot take, and a pure "I'M SCREAMING WHAT A GOAL"
reaction, all stacked on top of each other. The categories aren't artificially separated by subforum —
they're genuinely mixed, so the model has to learn the distinction from the text itself.

It's also a good fit because the distinction I'm measuring is one the community **already polices**.
Regulars reply with "source: trust me bro," "where's the actual analysis," or "ratio'd hot take." The
analysis / hot-take / reaction axis isn't something I'm imposing — it maps onto how r/soccer users
themselves judge whether a take is worth anything. That grounds the taxonomy in real community norms
rather than my own preferences.

---

## 2. Labels

Three labels, mutually exclusive, no "other" bucket.

### analysis
The post makes a structured argument about football backed by **specific, verifiable evidence** — a
tactical observation, a sequence of match events, a positional/system point, or a real statistic used
as part of the reasoning rather than as decoration.

- *Example 1:* "Arsenal's buildup kept stalling because Rice dropped into the back line, which emptied
  the half-spaces and let City press the centre-backs without risk. Once Arteta pushed him higher after
  the hour mark, they finally started generating open-play chances."
- *Example 2:* "United keep conceding from the same channel — on transitions both fullbacks tuck inside,
  so the far post is unmarked. Three of the last five goals against them came from a cross into exactly
  that spot. It's structural, not bad luck."

### hot_take
A bold, confident opinion or claim stated **without genuine supporting evidence** — the post asserts a
position rather than arguing for it. The claim may well be correct, but no real reasoning is offered.

- *Example 1:* "Haaland is massively overrated. Take him out of this City side and he's a mid-table
  striker."
- *Example 2:* "Vinicius is the best player in the world right now and it's not even close."

### reaction
An **immediate emotional response** to a specific moment or event — a goal, a result, a red card —
expressing a feeling in the moment with little to no argument or claim about football beyond the
emotion itself.

- *Example 1:* "WHAT A GOAL. I'm actually shaking. GET IN!!!"
- *Example 2:* "95th minute again. I'm completely done with this club, I can't keep doing this."

---

## 3. Hard Edge Cases

**Primary edge case — the "one-stat hot take" (analysis ↔ hot_take).** The single hardest boundary is a
bold opinion with a number or fact dropped in to *sound* credible, e.g. "Bruno is overrated, his pass
completion is only 75%." It cites a stat (looks like analysis) but is framed as an accusation and the
stat is cherry-picked decoration (looks like hot_take).

**Decision rule:** Mentally strip the opinion framing. If specific, verifiable evidence that *genuinely
supports the claim through reasoning* remains, label **analysis**. If the evidence is vague,
cherry-picked, or decorative — present only to make an assertion sound credible rather than to reason
toward it — label **hot_take**. A single isolated, context-free percentage attached to an accusatory
claim is decoration → hot_take.

**Secondary edge case — the emotional claim (reaction ↔ hot_take).** A short, emotionally charged line
that also contains an opinion, e.g. "Absolute disgrace, sack him now."

**Decision rule:** If the post's core is an *opinion/claim about football* (player is overrated, manager
should go, team is better than X), it's **hot_take** even when emotional. If the core is purely
*expressing a feeling about a moment* with no real claim, it's **reaction**.

**How I'll handle these during annotation:** when a post triggers either rule, I apply the rule, record
the post and my decision in a running "hard cases" log, and keep the decision consistent across the
whole dataset. At least three of these logged cases go into the README.

### Hard cases actually logged during annotation (Milestone 3)

These are real examples from the dataset that gave genuine pause, with the decision and reasoning:

1. **The one-stat hot take (analysis vs hot_take).**
   *"Why Barca is paying that much for Gordon is beyond me. He has 3 open play goals last season in the
   league and has done fuck all for England."*
   It cites a real stat, which looks like analysis. **Decision: hot_take.** Applying the rule from above:
   the stat is a single cherry-picked number attached to an accusatory "beyond me / done fuck all"
   framing, not reasoning that builds toward the claim. Strip the opinion and one isolated stat is left,
   not an argument. This is the canonical edge case the taxonomy was designed around.

2. **Reasoned-sounding complaint with no verifiable specifics (analysis vs hot_take).**
   *"It was worse than that. He called every little thing whilst swallowing his whistle for some very
   egregious and suspect contact."*
   It reads like a refereeing analysis, but **Decision: hot_take.** No specific incidents are named and
   nothing is verifiable, it's a subjective complaint dressed as observation. Contrast with the comment
   that *did* get labeled analysis: *"Ref called a foul on every little incident (except weirdly the
   stonewall penalty by Konsa), but never handed out yellows to actually deter future fouls, so the game
   was extremely stop-start"* — that one names the mechanism (no yellows to deter) and a specific
   incident, so it crosses into analysis.

3. **Emotional venting that also makes claims (reaction vs hot_take).**
   *"The shittest of the tournament. Jesus christ, England were bad, Ghana fielded a rapist, and the ref
   blowing his whistle for every little thing."*
   Tone is pure reaction, but **Decision: hot_take.** Applying the secondary rule: the core is a set of
   evaluative claims about football (England were bad, the ref was bad), not just a feeling about a
   moment, so it lands in hot_take despite the emotional delivery.

4. **Tactical-sounding hyperbole (analysis vs hot_take).**
   *"Hard to have a shot when there are 10 Ghanaian bodies in the way at all times?"*
   Gestures at a tactical reason for the no-shots stat. **Decision: hot_take.** "10 bodies in the way" is
   hyperbole, not a specific or verifiable observation, so it's an assertion rather than analysis. The
   developed low-block comments (e.g. "playing with all 11 back, they'll counter or take the draw") were
   labeled analysis by contrast.

**Annotation note / AI disclosure:** all 224 examples were pre-labeled by an AI assistant (Claude)
against these definitions and then reviewed; the `notes` column flags pre-labeled rows and the specific
hard cases. The dataset was collected from two public r/soccer threads (England v Ghana, World Cup 2026:
the post-match reaction thread `1udtcjm` and the Konsa penalty/VAR incident thread `1uduh6q`).

---

## 4. Data Collection Plan

**Source.** Public r/soccer posts and comments only — primarily post-match and match threads (richest
mix of all three categories), plus some general/discussion and transfer threads to make sure hot_take
and reaction aren't only drawn from one context. No private channels, no authenticated content.

**Method.** Manual / lightly-assisted collection into a single CSV with columns `text`, `label`,
`notes`. I'll stay close to the data by reading each example rather than bulk-scraping thousands and
skimming. Target **at least 220 examples** (buffer above the 200 minimum to absorb any I discard).

**Per-label target.** Roughly balanced — aim for **~70–80 per label** (≈ 33% each). The rubric requires
no label above 70%; my real target is much tighter than that because a balanced set gives the model a
fair shot at every boundary and makes per-class metrics meaningful.

**If a label is underrepresented after the first pass:** go back to threads that over-produce that
category. analysis is rarest, so I'll deliberately mine post-match tactical threads and r/soccer's
longer-form discussion for it; reaction is easiest to over-collect, so I'll cap it and stop adding once
it hits target. I will not let collection become a scraping engineering project — if I'm short on one
label I read more threads, I don't build tooling.

---

## 5. Evaluation Metrics

Accuracy alone is **not** sufficient here, for two reasons: (1) even a roughly balanced 3-class set lets
a lazy majority-class predictor score ~33–40% while learning nothing, and (2) the cost of confusing
*analysis ↔ hot_take* is different from confusing *reaction ↔ anything*, and a single accuracy number
hides which boundary is failing. So I'll report:

| Metric | Why it's the right one here |
|---|---|
| **Overall accuracy** | Headline comparison vs. the zero-shot baseline on the same test set. |
| **Per-class precision / recall / F1** | The core diagnostic. analysis is the label I most care about getting right (it's the "good take" signal), and it's also the rarest and hardest — per-class F1 tells me whether the model actually learned it or just learned reaction. |
| **Macro-F1** | Single summary number that weights all three classes equally, so strong performance on easy reaction can't paper over weak analysis. This is my primary success metric. |
| **Confusion matrix** | Shows *direction* of errors — specifically whether analysis is being collapsed into hot_take (the boundary I expect to be hardest). |

---

## 6. Definition of Success

"Good enough to be genuinely useful in a real r/soccer tool" means, concretely:

1. **Beats the baseline meaningfully:** fine-tuned macro-F1 at least **+0.10 absolute** above the
   llama-3.3-70b zero-shot baseline on the same test set. If fine-tuning doesn't clear this, it didn't
   earn its keep.
2. **Primary threshold:** **macro-F1 ≥ 0.70** on the held-out test set.
3. **No dead class:** every per-class **F1 ≥ 0.55** — in particular analysis must not collapse. A model
   that's great at reaction and useless at analysis is not useful for flagging quality takes.
4. **Honesty check:** if accuracy comes in **> 0.95** on this subjective task, I treat it as a red flag
   (label leakage or labels too easy) and investigate before trusting it.

These are specific enough that at the end I can objectively say pass/fail on each, rather than "it seems
to work."

---

## AI Tool Plan

There's no implementation code to generate in this project, so AI tools help in three specific places.
I've made an explicit decision about each.

**Label stress-testing — WILL USE.** Before annotating, I'll give an LLM (Claude) my three label
definitions and the one-stat-hot-take edge rule and ask it to generate 8–10 posts that deliberately sit
on the analysis/hot_take boundary. If I can't classify its outputs cleanly with my current rules, the
rules are too loose and I tighten them *before* labeling 220 examples. Done in Milestone 2.

**Annotation assistance — WILL USE, WITH FULL REVIEW.** I'll optionally use an LLM to *pre-label* a
batch of collected posts against my definitions, then read and correct every single one myself — the
pre-label is a first draft, not the final label. I'll track which rows were pre-labeled (a
`prelabeled` note/flag in the CSV) so I can disclose this in the README's AI usage section and report
how often I overrode the machine label.

**Failure analysis — WILL USE.** After fine-tuning, I'll paste the list of misclassified test examples
into an LLM and ask it to spot patterns (a specific confused label pair, post length, sarcasm,
low-information posts). I will then re-read the flagged examples myself to confirm or discard each
proposed pattern before it goes in the evaluation report — the tool surfaces candidates, I verify.

---

## Stretch Features (planned before building, per the brief)

Three stretch features are being attempted (inter-annotator reliability is skipped — no second annotator
available):

1. **Error Pattern Analysis.** Formalize the systematic error already surfaced in evaluation: hot_take
   comments that use analytical-sounding vocabulary (VAR, tactics, expansion) are misread as analysis.
   Verify the direction against the confusion matrix and the wrong-prediction list, and state it as a
   generalizable pattern with supporting evidence.
2. **Confidence Calibration.** Take the fine-tuned model's softmax confidence on each of the 34 test
   examples, bucket by confidence band, and check whether higher-confidence predictions are actually
   correct more often. Report the bucketed accuracy-vs-confidence table and interpret it.
3. **Deployed Interface.** A small Gradio app (`interface.py` + a Colab cell) that accepts a new comment
   and displays the predicted label with confidence across all three classes. Interface code committed to
   the repo and run steps documented in the README.

## Document map (planned repo structure)

| File | Purpose |
|---|---|
| `planning.md` | This file — design thinking, written before data collection. |
| `takemeter_dataset.csv` | Single labeled dataset (`text`, `label`, `notes`), not pre-split. |
| `README.md` | Final report: build summary, evaluation, error analysis, reflections, AI usage. |
| `evaluation_results.json` | Downloaded from Colab — metrics for both models. |
| `confusion_matrix.png` | Downloaded from Colab — supplementary copy of the matrix. |

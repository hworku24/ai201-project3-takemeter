# TakeMeter — Classifying Discourse Quality in r/soccer

TakeMeter is a fine-tuned text classifier that sorts r/soccer comments into three kinds of "take":
a reasoned **analysis**, an evidence-free **hot_take**, or an in-the-moment **reaction**. It compares a
fine-tuned DistilBERT model against a zero-shot LLM baseline on the same held-out test set.

**Headline result:** fine-tuning lifted test accuracy from **0.618 → 0.765** and macro-F1 from
**0.62 → 0.75** on a 34-example test set, clearing both pre-registered success criteria.

---

## 1. Community

I chose **r/soccer**. It is one of the largest sports communities online (~4M+ members) and produces a
huge volume of text every day, especially in match and post-match threads. Critically, the *quality of
discourse varies wildly within a single thread*: a 200-word tactical breakdown sits next to a one-line
"WE ARE BACK" and an evidence-free "the ref is rigged." That variety is what makes it a good
classification target — the three categories genuinely co-occur and aren't separated by subforum, so the
model has to learn the distinction from the text itself. The analysis/hot-take/reaction axis is also one
the community already polices ("source: trust me bro," "where's the actual analysis"), so the taxonomy is
grounded in real community norms rather than imposed.

---

## 2. Label Taxonomy

Three mutually exclusive labels, no catch-all bucket.

**`analysis`** — the comment makes a structured argument about football backed by specific, verifiable
evidence (a tactical observation, a sequence of match events, a positional/system point, or a real
statistic used as part of the reasoning). The point is genuinely supported, not just asserted.
- *"United keep conceding from the same channel: on transitions both fullbacks tuck inside, so the far
  post is unmarked. Three of the last five goals against them came from a cross into exactly that spot."*
- *"No offside in the build up; the offside call came after the play when Semenyo got in the way of the
  follow-up shot."*

**`hot_take`** — a bold, confident opinion or claim stated without genuine supporting evidence. It
asserts a position rather than arguing for it. The claim may be correct, but no real reasoning is offered
(bias/rigging accusations with no proof live here).
- *"Haaland is massively overrated. Take him out of this City side and he's a mid-table striker."*
- *"British bias rule. Turn it the other way around, and it's a 100% called penalty."*

**`reaction`** — an immediate emotional response to a specific moment, expressing a feeling with little
or no argument or claim beyond the emotion itself.
- *"WHAT A GOAL. I'm actually shaking. GET IN!!!"*
- *"95th minute again. I'm completely done with this club."*

---

## 3. Dataset

**Source.** 224 public comments from two r/soccer threads about the same 2026 World Cup group game,
England v Ghana: the post-match reaction thread (`1udtcjm`) and the Konsa penalty / VAR incident thread
(`1uduh6q`). Public comments only.

**Labeling process.** Comments were cleaned of usernames, timestamps, vote counts, ads, and pure
off-topic chatter. Each was labeled against the definitions in `planning.md`. An AI assistant (Claude)
produced a first-pass label for every comment, which was then reviewed against the decision rules; the
`notes` column in the CSV flags pre-labeled rows and the specific hard cases (see the AI Usage section
for disclosure).

**Label distribution (224 total):**

| Label | Count | Share |
|---|---|---|
| reaction | 77 | 34% |
| analysis | 74 | 33% |
| hot_take | 73 | 33% |

No label exceeds 70% (the dataset is deliberately near-balanced), so the model can't win by predicting a
majority class.

**Three genuinely difficult examples and how they were decided:**

1. *"Why Barca is paying that much for Gordon is beyond me. He has 3 open play goals last season in the
   league and has done fuck all for England."* → **hot_take.** It cites a real stat, which looks like
   analysis, but the number is a single cherry-picked figure attached to an accusatory framing, not
   reasoning that builds toward the claim. This is the canonical "one-stat hot take" the taxonomy was
   designed around.
2. *"It was worse than that. He called every little thing whilst swallowing his whistle for some very
   egregious and suspect contact."* → **hot_take.** Reads like refereeing analysis, but no specific
   incident is named and nothing is verifiable; it's a subjective complaint dressed as observation. (By
   contrast, the comment that named the mechanism — "never handed out yellows to deter future fouls, so
   the game was stop-start" — was labeled analysis.)
3. *"The shittest of the tournament. Jesus christ, England were bad, Ghana fielded a rapist, and the ref
   blowing his whistle for every little thing."* → **hot_take.** Tone is pure reaction, but the core is a
   set of evaluative claims about football, not just a feeling about a moment, so the secondary rule
   (claim about football → hot_take) applies despite the emotional delivery.

A known limitation: both threads cover the *same match*, so the vocabulary is narrow ("low block,"
"Konsa," "VAR," "penalty," "rigged"). This matters for what the model learned — see Reflection.

---

## 4. Fine-Tuning Approach

**Base model.** `distilbert-base-uncased` (HuggingFace), fine-tuned with a 3-class classification head.

**Platform.** Google Colab, free T4 GPU.

**Setup.** The single CSV was split 70/15/15 stratified (seed 42) → 156 train / 34 validation / 34 test.
Text tokenized at max length 256. Trained with the HuggingFace `Trainer`, weight decay 0.01, evaluating
each epoch and restoring the best-validation checkpoint (`load_best_model_at_end=True`).

**Key hyperparameter decision (with observation).** The notebook defaults were 3 epochs, learning rate
2e-5, batch 16, **warmup_steps=50**. The first run badly underfit: training loss barely moved
(1.10 → 1.05) and validation accuracy stalled at **0.53**, only just above the 0.33 random baseline.
The diagnosis: with 156 training examples and batch 16, an epoch is only ~10 optimizer steps, so 3 epochs
is ~30 total steps — **fewer than the 50 warmup steps.** The learning rate was still linearly warming up
for the entire run and never reached its 2e-5 peak, so the model was effectively training at a fraction
of the intended rate. I kept learning rate (2e-5, the stable standard for DistilBERT) and batch size
(16, fits the small set with stable gradients), and changed **`num_train_epochs` 3 → 10** and
**`warmup_steps` 50 → 10**. That gave ~100 total steps with warmup completing early, so the LR reached
full value. Validation accuracy then climbed (0.53 → 0.56 → 0.71 over the first three epochs) and the
restored best checkpoint reached **0.765 on the test set.** The lesson: on a small dataset, warmup must
be set relative to total steps, not copied from a large-dataset default.

---

## 5. Baseline

**Zero-shot Groq `llama-3.3-70b-versatile`.** Each test comment was sent with a system prompt containing
the three label definitions (copied from `planning.md`) plus one example per label, instructing the model
to output only the label name. Run on the same 34-example test set, with the model's reply matched
case-insensitively against the label strings. All 34 responses parsed cleanly.

*Note:* `llama-3.3-70b-versatile` was marked deprecated by Groq (shutdown date 2026-08-16) but was still
live when the baseline ran, so no substitution was needed.

---

## 6. Evaluation Report

### Overall

| Model | Accuracy | Macro-F1 |
|---|---|---|
| Zero-shot baseline (Groq llama-3.3-70b) | 0.618 | 0.62 |
| **Fine-tuned DistilBERT** | **0.765** | **0.75** |
| Improvement | **+0.147** | **+0.13** |

### Per-class metrics

**Baseline:**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| analysis | 1.00 | 0.50 | 0.67 | 12 |
| hot_take | 0.83 | 0.45 | 0.59 | 11 |
| reaction | 0.45 | 0.91 | 0.61 | 11 |

**Fine-tuned:**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| analysis | 0.73 | 0.92 | 0.81 | 12 |
| hot_take | 0.86 | 0.55 | 0.67 | 11 |
| reaction | 0.75 | 0.82 | 0.78 | 11 |

### Confusion matrices (rows = true, columns = predicted)

**Baseline** — note it predicted `reaction` 22 of 34 times, collapsing both other classes into it:

| true ↓ / pred → | analysis | hot_take | reaction |
|---|---|---|---|
| **analysis** | 6 | 0 | 6 |
| **hot_take** | 0 | 5 | 6 |
| **reaction** | 0 | 1 | 10 |

**Fine-tuned** — the reaction over-prediction is gone; errors now cluster on the hot_take row:

| true ↓ / pred → | analysis | hot_take | reaction |
|---|---|---|---|
| **analysis** | 11 | 0 | 1 |
| **hot_take** | 3 | 6 | 2 |
| **reaction** | 1 | 1 | 9 |

### Three wrong predictions, analyzed

1. **"First Scotland were denied a clear penalty and now Ghana. What is the point of the VAR teams in
   this tournament"** — true `hot_take`, predicted `analysis` (conf 0.61). This is an unsupported
   rhetorical complaint, but it name-drops "VAR teams" and references specific penalty incidents, so it
   *reads* like reasoned officiating analysis. The model keyed on the analytical vocabulary, not on
   whether any argument was actually made.

2. **"This is the single biggest problem with expanding the World Cup and including a bunch of shit teams
   ... they play ultra defensive, boring football, ruining the spectacle"** — true `hot_take`, predicted
   `analysis` (conf 0.51, the model's lowest-confidence call). It's a structured-sounding rant with a
   thesis and a causal chain, but no evidence — exactly a hot take. Its length and argumentative shape
   fooled the model into seeing analysis. The low confidence shows it was genuinely on the boundary.

3. **"And that is why we have players like vini making a drama for every foul."** — true `hot_take`,
   predicted `analysis` (conf 0.67). A throwaway opinion that happens to reference a player and a
   football phenomenon (simulation), so the model again read "football-specific content" as analysis.

**The pattern:** all three top errors are **hot_take → analysis**, and the confusion matrix confirms it
(3 of the 5 hot_take errors go to analysis). The model has learned to equate *analytical-sounding
vocabulary and structure* with the `analysis` label, rather than the actual presence of specific,
verifiable evidence. The boundary it hasn't learned is precisely the one flagged as hardest in planning:
distinguishing a genuine argument from an opinionated rant that merely uses the language of one. This is a
property of the label boundary itself (and the narrow single-match vocabulary), not annotation
inconsistency — those three were labeled consistently with the one-stat-hot-take rule.

### Sample classifications

Comments run through the fine-tuned model (predicted label + softmax confidence):

| Comment (truncated) | Predicted | Confidence | True | ✓/✗ |
|---|---|---|---|---|
| "Ghana sat in a deep low block with all 11 behind the ball, so England could not create space centrally." | analysis | 0.81 | analysis | ✓ |
| "Haaland is so overrated, take him out of City and he's a mid-table striker." | hot_take | 0.54 | hot_take | ✓ |
| "WHAT A GOAL I'm shaking GET IN!!!" | reaction | 0.64 | reaction | ✓ |
| "First Scotland were denied a clear penalty and now Ghana. What is the point of the VAR teams" | analysis | 0.61 | hot_take | ✗ |
| "This is the single biggest problem with expanding the World Cup ..." | analysis | 0.51 | hot_take | ✗ |
| "We will never win a tournament." | reaction | 0.55 | hot_take | ✗ |

**Why the first prediction is reasonable.** On *"Ghana sat in a deep low block with all 11 behind the
ball, so England could not create space centrally"* the model correctly returns `analysis` at 0.81
confidence — its most confident call in this set. That's the right behaviour: the comment names a
specific tactical setup (deep low block, 11 behind the ball) and draws a causal conclusion (no central
space), which is exactly the structured, evidenced argument the `analysis` label is meant to capture.
Note also the confidence pattern from §11 holding here: the clear analysis scores 0.81, while the genuine
but harder boundary cases (the hot_take and reaction) sit in the uncertain 0.5–0.65 range.

---

## 7. Reflection: what the model learned vs. what I intended

I intended `analysis` to mean *a claim supported by specific, verifiable evidence.* What the model
actually learned is closer to *a comment that uses football-technical vocabulary and has argumentative
shape.* The evidence is in the error direction: hot takes that mention VAR, World Cup expansion, or
simulation get pulled into `analysis` (errors #1–3), and even a venting reaction about "useless sideways
passing and wrestling" was read as analysis because it used tactical words. The model captured the
*surface markers* of analysis (jargon, length, structure) rather than the *underlying property* I cared
about (is the claim genuinely evidenced?).

Two contributing factors. First, the single-match dataset: because every comment is about one England v
Ghana game, words like "low block," "VAR," and "Konsa" are everywhere, so the model had limited signal
for separating *reasoning about* those topics from *merely mentioning* them. Second, `hot_take` is
intrinsically the hardest class here — it overlaps with analysis (both are football claims) and with
reaction (both can be emotional), which is why it has the lowest recall (0.55) and sits in the middle of
the confusion matrix. To close the gap I'd add examples from several different matches (to break the
vocabulary crutch) and deliberately over-sample "hot takes that sound analytical" so the model sees that
jargon alone isn't evidence.

That said, fine-tuning clearly worked at the level it was asked to: it eliminated the baseline's
reaction-default bias and raised analysis recall from 0.50 to 0.92, beating the zero-shot LLM by 15
accuracy points.

---

## 8. Spec reflection

**One way the spec helped.** Writing the decision rules in `planning.md` before annotating — especially
the "one-stat hot take" rule (strip the opinion framing; if specific evidence that genuinely supports the
claim remains, it's analysis, otherwise hot_take) — made labeling consistent on exactly the cases that
would otherwise have been coin-flips, and gave me a principled answer for the hardest examples. The
pre-registered success criteria (beat baseline by ≥0.10, macro-F1 ≥0.70) also let me judge the result
objectively rather than by vibe: the model hit both.

**One way the implementation diverged, and why.** The plan was to collect a vocabulary-diverse set across
several threads and matches. In practice, Reddit could not be fetched programmatically, so the data came
from two threads about a *single* match via manual paste plus AI pre-labeling. That kept the dataset real
but made its vocabulary narrow — which, as the error analysis shows, is probably part of why the model
leaned on topic words. If I redid it, the biggest change would be sourcing comments from multiple
distinct matches up front.

---

## 9. AI usage

This project used an AI assistant (Claude) in several disclosed ways; in each case I directed the tool and
reviewed or corrected its output.

1. **Annotation (pre-labeling).** I gave the assistant my label definitions and decision rules and had it
   assign a first-pass label to all 224 comments. I reviewed these against the rules; the `notes` column
   records pre-labeled rows and the hard-case decisions. This is the most significant AI involvement and
   is why the dataset should be read as AI-pre-labeled-then-reviewed, not hand-labeled from scratch.

2. **Failure pattern analysis.** I gave the assistant the 8 misclassified test examples and asked it to
   find a common theme. It proposed the "hot_take → analysis via analytical vocabulary" pattern, which I
   verified by re-reading the cases and checking it against the confusion matrix before writing it up.
   I discarded a weaker suggestion (that errors were mostly about post length) because the misclassified
   posts varied widely in length.

3. **Debugging the training run.** When the first fine-tune underfit (val accuracy stuck at 0.53), the
   assistant identified that `warmup_steps=50` exceeded total training steps (~30), so the LR never
   warmed up. I applied the fix (10 epochs, warmup 10) and it resolved the underfitting — this became the
   documented hyperparameter decision.

4. **Adapting the baseline.** The assistant flagged (via web search) that `llama-3.3-70b-versatile` was
   deprecated, and helped confirm it was still live until 2026-08-16 so the baseline could run as
   specified without substitution.

---

## 10. Stretch: Error Pattern Analysis

Beyond listing individual wrong predictions, the errors share one **generalizable, directional pattern**:
the model misclassifies **`hot_take` as `analysis` whenever the comment uses analytical-sounding
vocabulary**, regardless of whether any actual evidence is present.

Evidence:
- **Direction in the confusion matrix.** Of the 5 `hot_take` errors, 3 go to `analysis` (the
  (hot_take → analysis) cell), making it the single largest off-diagonal entry on the hot_take row. By
  contrast, `analysis` is almost never misread as `hot_take` (that cell is 0) — the confusion is
  one-directional.
- **Shared trigger across the cases.** The three hot_take → analysis errors all reference
  football-technical topics: *"the VAR teams"*, *"expanding the World Cup ... ultra defensive ... ruining
  the spectacle"*, and *"vini making a drama for every foul"* (simulation). None offers verifiable
  evidence; each is an assertion. A fourth case, *"useless sideways passing and wrestling"* (a true
  `reaction`), was also pulled toward `analysis` for the same reason — it uses tactical words.
- **What it is NOT.** The misclassified posts vary widely in length (from one sentence to a paragraph),
  so length is not the driver; and they were labeled consistently with the one-stat-hot-take rule, so it
  is not annotation noise. The common factor is vocabulary, not surface form.

So the model learned a shortcut — "football jargon and argumentative shape ⇒ analysis" — instead of the
intended criterion, "a specific, verifiable claim ⇒ analysis." Fixing it would require training examples
that explicitly pit *jargon-heavy hot takes* against *genuinely evidenced analysis*, ideally drawn from
multiple matches so the topic words stop acting as a proxy.

## 11. Stretch: Confidence Calibration

Are the model's confidence scores meaningful — does a higher-confidence prediction actually get it right
more often? I took the fine-tuned model's softmax confidence (the probability of its predicted class) for
each of the 34 test examples and bucketed by confidence band:

| Confidence band | n | Accuracy | Mean confidence |
|---|---|---|---|
| 0.00 – 0.50 | 4 | 0.75 | 0.44 |
| 0.50 – 0.70 | 20 | 0.65 | 0.60 |
| 0.70 – 0.90 | 10 | **1.00** | 0.83 |
| 0.90 – 1.00 | 0 | — | — |
| **Overall** | 34 | 0.76 | 0.65 |

**The confidence scores are usable.** Every prediction the model made at ≥0.70 confidence was correct
(10/10), while the bulk of its predictions sit in the uncertain 0.50–0.70 band at 65% accuracy. So a
high-confidence TakeMeter prediction can be trusted, and a 0.5–0.6 prediction should be treated as a
coin-flip-ish guess — which is exactly the behaviour you'd want from a deployable classifier (it "knows
when it knows"). The model also never exceeds 0.90 confidence, so it isn't wildly overconfident on this
subjective task.

Two caveats. The lowest band (0.00–0.50) shows 0.75 accuracy on just **4 examples**, which is too small a
sample to read as the model being well-calibrated at the bottom — it's noise. And overall mean confidence
(0.65) is a touch below overall accuracy (0.76), meaning the model is slightly *under*-confident on
average. With only 34 test points the buckets are small, so this is suggestive rather than definitive,
but the core trend — accuracy rising with confidence — holds clearly between the two well-populated
bands.

## 12. Stretch: Deployed Interface

`interface.py` is a minimal Gradio app: paste an r/soccer comment, get the predicted label and a
confidence score for all three classes.

**Run it locally:**
```bash
pip install gradio transformers torch
# after fine-tuning in the notebook, save the model:
#   model.save_pretrained("takemeter-model")
#   tokenizer.save_pretrained("takemeter-model")
# put that takemeter-model/ folder next to interface.py, then:
python interface.py
```

**Or run it in Colab** (no download needed — uses the already-trained `model`/`tokenizer` in memory):
```python
!pip install -q gradio
import gradio as gr, torch, torch.nn.functional as F

def classify_take(text):
    enc = tokenizer(text, return_tensors="pt", truncation=True, max_length=256).to(model.device)
    model.eval()
    with torch.no_grad():
        probs = F.softmax(model(**enc).logits, dim=-1)[0]
    return {ID_TO_LABEL[i]: float(probs[i]) for i in range(NUM_LABELS)}

gr.Interface(
    fn=classify_take,
    inputs=gr.Textbox(lines=3, placeholder="Paste an r/soccer comment..."),
    outputs=gr.Label(num_top_classes=3, label="TakeMeter prediction"),
    title="TakeMeter — r/soccer discourse classifier",
    examples=[
        "Ghana sat in a deep low block with all 11 behind the ball, so England could not create space.",
        "Haaland is so overrated, take him out of City and he's nothing.",
        "WHAT A GOAL I'm shaking GET IN!!!",
    ],
).launch(share=True)
```
The `share=True` link is handy for the demo video.

## Files in this repo

- `planning.md` — design doc written before data collection (labels, decision rules, metrics, success
  criteria, AI tool plan, hard-case log).
- `takemeter_dataset.csv` — the 224 labeled examples (`text`, `label`, `notes`), not pre-split.
- `README.md` — this report.
- `evaluation_results.json`, `confusion_matrix.png` — exported from the Colab notebook.
- `takemeter_starter_notebook.py` — the fine-tuning / baseline notebook.
- `interface.py` — Gradio deployed interface (stretch feature).

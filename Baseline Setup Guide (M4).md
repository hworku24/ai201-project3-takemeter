# Milestone 4 — Zero-Shot Baseline (Groq llama-3.3-70b-versatile)

This is everything you need to run the baseline in your Colab notebook. The baseline is a zero-shot
LLM: it classifies each test example with no task-specific training, which tells us how hard the task
is for a general model and gives the fine-tuned model's score real meaning.

## Order of operations in Colab
1. Runtime → Change runtime type → **T4 GPU** → Save.
2. Run **Section 1**: keep the default `LABEL_MAP` (it's already `analysis / hot_take / reaction`,
   which matches our data), then upload `takemeter_dataset.csv` when prompted.
3. Run **Section 2**: it splits 70/15/15 (stratified) and tokenizes. Check the printed split sizes —
   test set should be ~34 examples, roughly balanced across the three labels.
4. **Section 5**: add your Groq key via the Secrets panel (🔑 → `GROQ_API_KEY`), then paste the
   `SYSTEM_PROMPT` below over the placeholder one. Run the baseline cells.
5. Record the printed **baseline accuracy** and the **per-class report** (you'll need both in the README).

> Do NOT run Section 3/4 (fine-tuning) yet — that's Milestone 5. Run the baseline on the locked test
> set first, before training touches anything.

## Paste this into the `SYSTEM_PROMPT = """ ... """` cell in Section 5

```python
SYSTEM_PROMPT = """
You are classifying comments from r/soccer, an online football (soccer) discussion community. Assign each comment to exactly one of these three categories.

analysis: The comment makes a structured argument about football backed by specific, verifiable evidence such as a tactical observation, a sequence of match events, a positional or system point, or a real statistic used as part of the reasoning. The point is genuinely supported, not just asserted.
Example: "United keep conceding from the same channel: on transitions both fullbacks tuck inside, so the far post is unmarked. Three of the last five goals against them came from a cross into exactly that spot."

hot_take: A bold, confident opinion or claim about football stated without genuine supporting evidence. The comment asserts a position rather than arguing for it. The claim might be correct, but no real reasoning or specific evidence is offered. Bias, rigging, and favouritism accusations with no proof belong here.
Example: "Haaland is massively overrated. Take him out of this City side and he's a mid-table striker."

reaction: An immediate emotional response to a specific moment or event, expressing a feeling in the moment with little or no argument or claim about football beyond the emotion itself.
Example: "WHAT A GOAL. I'm actually shaking. GET IN!!!"

Respond with ONLY the label name: exactly one of analysis, hot_take, or reaction.
Use the underscore in hot_take. Do not explain. Do not add punctuation or any other words.

Valid labels:
analysis
hot_take
reaction
"""
```

### Why it's written this way
- **Definitions copied from planning.md** so the baseline is judged on the same boundary the dataset
  was labeled on (a fair comparison).
- **One example per label** — enough to anchor the model without turning it into a few-shot prompt
  (the assignment specifies zero-shot, so we keep it to definitions + one illustrative example).
- **"Use the underscore in hot_take"** matters: the notebook's parser matches the model's reply against
  the exact strings `analysis / hot_take / reaction`. If the model writes "hot take" (space), it won't
  match and gets counted as unparseable. The explicit instruction prevents that.
- **The bias/rigging line** is added to `hot_take` because our dataset has many "ref is rigged / British
  bias" comments; without it the model tends to dump those into `reaction`.

## What to record (for the evaluation report)
- Overall baseline accuracy: `__.__`
- Per-class precision / recall / F1 for analysis, hot_take, reaction (copy the classification_report).
- Unparseable count (should be under ~10%; if higher, the prompt needs tightening).

## Hypothesis to write down before fine-tuning
Prediction: the baseline will do **best on reaction** (emotion is easy to spot from tone/punctuation)
and **worst on the analysis vs hot_take boundary** — both are opinionated football claims, and the only
difference is whether specific evidence is present, which is subtle. Expect analysis↔hot_take to be the
main confusion. We'll check this against the fine-tuned model's confusion matrix in Milestone 5.

# Milestone 5 — Fine-Tune DistilBERT (Colab)

Run this in the same Colab session, after the baseline (Milestone 4). Training takes ~5-15 min on the
free T4 GPU.

## Order of operations
- If your runtime is still alive from Milestone 4 (Sections 1, 2, 5 already run): just run Section 3.
- If the runtime reset: re-run Section 1 (re-upload `takemeter_dataset.csv`), Section 2, and Section 5
  (re-add Groq key + prompt) first — Section 6's comparison needs the baseline numbers from Section 5.

Then:
1. **Section 3** — loads `distilbert-base-uncased` and fine-tunes. Watch the per-epoch validation
   accuracy that prints during training (you'll use it to justify your hyperparameters, see below).
2. **Section 4** — evaluates on the locked test set: prints per-class precision/recall/F1, saves
   `confusion_matrix.png`, and lists the wrong predictions with confidences. **Copy the full output**
   and screenshot/keep the wrong-prediction list — you need 3 of them for the README error analysis.
3. **Section 6** — prints the baseline-vs-fine-tuned comparison and writes `evaluation_results.json`.
4. Download `evaluation_results.json` and `confusion_matrix.png` (Files panel → right-click → Download)
   and put them in this project 3 folder / your repo.

## The hyperparameter decision to document (rubric requires this)

The defaults are `num_train_epochs=3`, `learning_rate=2e-5`, `per_device_train_batch_size=16`. "I used
the defaults" does NOT earn the point — you need a decision with reasoning or an observation. Here's a
defensible one, grounded in our specific dataset, that you can put in the README:

> **Decision: kept learning rate at 2e-5 and batch size at 16, and treated epochs as the variable to
> tune.** With only ~156 training examples, batch 16 gives ~10 steps per epoch — small enough that
> gradients stay stable and large enough to avoid noisy single-example updates, and 2e-5 is the standard
> stable starting LR for DistilBERT (higher risks the small dataset diverging). Epochs is the real
> lever: too few and the model can't learn the subtle analysis-vs-hot_take boundary, too many and it
> overfits 156 examples. The notebook already sets `load_best_model_at_end=True` with per-epoch
> validation, so it automatically restores the best-validation checkpoint rather than the last one —
> meaning I let it run 3+ epochs and rely on that mechanism to pick the best, rather than guessing.

**To make it evidence-based (do this):** read the validation-accuracy line printed each epoch in
Section 3. Then write one concrete sentence of observation, e.g.:
- If val accuracy peaks at epoch 2 then dips → *"val accuracy peaked at epoch 2 and fell at epoch 3, a
  sign of overfitting on 156 examples; load_best_model_at_end restored the epoch-2 checkpoint."*
- If it's still rising at epoch 3 → *"val accuracy was still climbing at epoch 3, so I increased to 5
  epochs and it plateaued at epoch 4."* (To change it, edit `num_train_epochs` in Section 3 and re-run.)

That observation is what turns a default into a documented, defensible decision.

## What to capture for Milestone 6 (the evaluation report)
- Fine-tuned overall accuracy + per-class precision/recall/F1 (Section 4 output).
- The confusion matrix — both the PNG and the raw numbers (you'll rewrite it as a markdown table).
- The full wrong-prediction list from Section 4 (text, true label, predicted label, confidence) — pick 3
  to analyze.
- 3-5 example posts run through the model with predicted label + confidence for the "Sample
  Classifications" table.
- The Section 6 comparison line (baseline vs fine-tuned accuracy + the delta).

## Things to watch (so the error analysis writes itself)
- **analysis ↔ hot_take confusion** is the boundary we expect to be hardest (both are opinionated
  football claims; the only difference is whether specific evidence is present). Check that cell of the
  confusion matrix first.
- **Single-match vocabulary.** Our 224 examples come from one match (England v Ghana), so words like
  "low block", "Konsa", "VAR", "penalty", "rigged" are everywhere. If the model nails hot_take partly by
  spotting "rigged/bias/CONCACAF", that's it learning *this match's vocabulary*, not the general
  analysis/hot_take distinction — exactly the "what it learned vs what I intended" gap to discuss in your
  reflection.

## After you run it
Paste me the Section 4 + Section 6 output (and the baseline numbers from Milestone 4). I'll turn the real
numbers into the full README evaluation report, confusion-matrix table, error analysis, and reflections
for Milestone 6.

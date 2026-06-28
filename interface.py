"""
TakeMeter — minimal deployed interface (stretch feature).

Accepts an r/soccer comment and displays the predicted label (analysis / hot_take /
reaction) with a confidence score for each class.

Setup:
    pip install gradio transformers torch
    # The fine-tuned model must be saved to ./takemeter-model first. In the Colab
    # notebook, after training, run:
    #     model.save_pretrained("takemeter-model")
    #     tokenizer.save_pretrained("takemeter-model")
    # then download that folder into this repo (or point MODEL_DIR at it).

Run:
    python interface.py
    # opens a local Gradio app in your browser
"""

import torch
import torch.nn.functional as F
import gradio as gr
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_DIR = "takemeter-model"

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

# id2label comes from the saved model config (set during fine-tuning)
ID_TO_LABEL = model.config.id2label


def classify_take(text: str):
    if not text or not text.strip():
        return {}
    enc = tokenizer(text, return_tensors="pt", truncation=True, max_length=256)
    with torch.no_grad():
        probs = F.softmax(model(**enc).logits, dim=-1)[0]
    return {ID_TO_LABEL[i]: float(probs[i]) for i in range(len(ID_TO_LABEL))}


demo = gr.Interface(
    fn=classify_take,
    inputs=gr.Textbox(lines=3, placeholder="Paste an r/soccer comment..."),
    outputs=gr.Label(num_top_classes=3, label="TakeMeter prediction"),
    title="TakeMeter — r/soccer discourse classifier",
    description="Classifies a comment as analysis, hot_take, or reaction, with confidence.",
    examples=[
        "Ghana sat in a deep low block with all 11 behind the ball, so England could not create space centrally.",
        "Haaland is so overrated, take him out of City and he's a mid-table striker.",
        "WHAT A GOAL I'm shaking GET IN!!!",
    ],
)

if __name__ == "__main__":
    demo.launch()

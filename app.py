
import streamlit as st
import torch
import torch.nn as nn
from transformers import AutoTokenizer

st.set_page_config(page_title="AI Spam Detector", page_icon="📩")

st.title("📩 AI Spam Detector")
st.write("Check whether your message is Spam or Not Spam.")

class SpamModel(nn.Module):
    def __init__(self, input_dim):
        super().__init__()

        self.embedding = nn.Embedding(
            input_dim, 32, padding_idx=0
        )

        self.layer_1 = nn.Linear(32, 64)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.layer_2 = nn.Linear(64, 1)

    def forward(self, x):
        x = self.embedding(x)
        x = torch.mean(x, dim=1)
        x = self.layer_1(x)
        x = self.relu(x)
        x = self.dropout(x)
        x = self.layer_2(x)

        return x.squeeze(1)


@st.cache_resource
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(
        "bert-base-uncased"
    )

    model = SpamModel(tokenizer.vocab_size)

    model.load_state_dict(
        torch.load("spam_model.pth", map_location="cpu")
    )

    model.eval()

    return tokenizer, model


tokenizer, model = load_model()

text = st.text_area("Enter your message")

if st.button("Detect Spam"):
    if text.strip():

        tokens = tokenizer(
            text,
            padding="max_length",
            truncation=True,
            max_length=50,
            return_tensors="pt"
        )

        with torch.inference_mode():
            output = model(tokens["input_ids"])
            probability = torch.sigmoid(output).item()

        st.write(f"Spam probability: {probability * 100:.2f}%")

        if probability >= 0.5:
            st.error("Spam Message")
        else:
            st.success("Not Spam")

    else:
        st.warning("Please enter a message.")

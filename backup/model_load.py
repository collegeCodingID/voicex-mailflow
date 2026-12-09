
import torch
from transformers import AutoTokenizer
import torch.nn as nn
# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

class SpamModel(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.embedding = nn.Embedding(
            input_dim, 32, padding_idx=0
        )

        self.layer_1 = nn.Linear(32, 64)
        self.ReLU = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.layer_2 = nn.Linear(64, 1)

    def forward(self, x):
        x = self.embedding(x)
        x = torch.mean(x, dim=1)
        x = self.layer_1(x)
        x = self.ReLU(x)
        x = self.dropout(x)
        x = self.layer_2(x)

        return x.squeeze(1)

model = SpamModel(tokenizer.vocab_size)

model.load_state_dict(
    torch.load("spam_model.pth", map_location="cpu")
)

def predict(text):
    model.eval()

    token = tokenizer(
        text,
        padding="max_length",
        truncation=True,
        max_length=50,
        return_tensors="pt"
    )

    with torch.inference_mode():
        output = model(token["input_ids"])
        probability = torch.sigmoid(output).item()

    if probability >= 0.5:
        return {
            "label" : "Spam",
            "probability": (f"{probability * 100:.2f}%")
        }
    else:
        return {
            "label" : "Not Spam",
            "probability": (f"{probability * 100:.2f}%")
        }


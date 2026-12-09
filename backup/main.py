from transformers import AutoTokenizer
import pandas as pd
import torch
import torch.nn as nn

df = pd.read_csv("spam_500.csv")

tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

token = tokenizer(df["text"].tolist(), padding="max_length", return_tensors="pt", max_length=50, truncation=True)

X = token["input_ids"]
y = torch.tensor(df["label"].values, dtype=torch.float32)

print(X.shape)
print(y.shape)
print(X.dtype)
print(y.dtype)

print(type(X))
print(type(y))

train_split = int(0.8 * len(X))

x_train = X[:train_split]
y_train = y[:train_split]

x_test = X[train_split:]
y_test = y[train_split:]

print(len(x_train), len(y_train))
print(len(x_test), len(y_test))

class SpamModel(nn.Module):
    def __init__(self, input_dim):
        super(). __init__()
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

loss_fn = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

epochs = 500

for epoch in range(epochs):
    model.train()
    prediction = model(x_train)
    loss = loss_fn(prediction.squeeze(), y_train)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    model.eval()
    if epoch % 50 == 0:
        with torch.inference_mode():
            test_prediction = model(x_test)
            test_loss = loss_fn(test_prediction.squeeze(), y_test)
            print(f"Epoch: {epoch} | Loss: {loss.item():.4f} | Test_loss: {test_loss.item():.4f}")


def predict(text):
    model.eval()

    token = tokenizer(
        text,
        padding="max_length",
        return_tensors="pt",
        max_length=50,
        truncation=True
    )

    with torch.inference_mode():
        output = model(
            token["input_ids"]
        )

        predict = torch.sigmoid(output).item()

    if predict >= 0.5:
        return "Spam"
    else:
        return "Not Spam"

torch.save(model.state_dict(), "spam_model.pth")

print(predict("Clike here to complet you sign up"))
print("model saved")
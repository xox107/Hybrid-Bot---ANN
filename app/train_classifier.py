import pandas as pd
import re
import joblib
import torch

from sklearn.preprocessing import LabelEncoder
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
    DataCollatorWithPadding
)
from torch.utils.data import Dataset

# Step 1: Load and clean the dataset
df = pd.read_csv("data/classifier_training_data.csv")

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return re.sub(r'\s+', ' ', text).strip()

df['text'] = df['text'].astype(str).apply(clean_text)
df['label'] = df['label'].str.lower().str.strip()

# Step 2: Encode labels
label_encoder = LabelEncoder()
df['label_id'] = label_encoder.fit_transform(df['label'])
joblib.dump(label_encoder, "app/label_encoder.joblib")

# Step 3: Tokenize using DistilBERT
tokenizer = DistilBertTokenizerFast.from_pretrained('distilbert-base-uncased')
encodings = tokenizer(df['text'].tolist(), truncation=True, padding=True)

# Step 4: Create PyTorch Dataset
class IntentDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item

dataset = IntentDataset(encodings, df['label_id'].tolist())

# Step 5: Initialize model
model = DistilBertForSequenceClassification.from_pretrained(
    'distilbert-base-uncased',
    num_labels=len(label_encoder.classes_)
)

# Step 6: Training arguments and trainer setup
training_args = TrainingArguments(
    output_dir='./results',
    num_train_epochs=5,
    per_device_train_batch_size=8,
    logging_dir='./logs',
    logging_steps=10
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    tokenizer=tokenizer,
    data_collator=DataCollatorWithPadding(tokenizer=tokenizer)
)

# Step 7: Train
trainer.train()

# Step 8: Save model and tokenizer
model.save_pretrained("app/text_classifier_model")
tokenizer.save_pretrained("app/text_classifier_model")

print("✅ Transformer-based classifier trained and saved to: app/text_classifier_model")

# Step 9: Inference function
def classify_intent(text):
    model = DistilBertForSequenceClassification.from_pretrained("app/text_classifier_model")
    tokenizer = DistilBertTokenizerFast.from_pretrained("app/text_classifier_model")
    label_encoder = joblib.load("app/label_encoder.joblib")

    text = clean_text(text)
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        predicted_class_id = logits.argmax().item()

    intent = label_encoder.inverse_transform([predicted_class_id])[0]
    return intent

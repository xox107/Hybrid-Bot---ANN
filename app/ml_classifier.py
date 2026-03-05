import pandas as pd
import re
import joblib
import numpy as np
from sklearn.preprocessing import LabelEncoder
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification, Trainer, TrainingArguments
from transformers import DataCollatorWithPadding
from torch.utils.data import Dataset
import torch

# Load and preprocess dataset
df = pd.read_csv("data/classifier_training_data.csv")

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return re.sub(r'\s+', ' ', text).strip()

df['text'] = df['text'].astype(str).apply(clean_text)
df['label'] = df['label'].str.lower().str.strip()

# Encode labels
label_encoder = LabelEncoder()
df['label_id'] = label_encoder.fit_transform(df['label'])

# Save label encoder for inference
joblib.dump(label_encoder, "app/label_encoder.joblib")

# Tokenization
tokenizer = DistilBertTokenizerFast.from_pretrained('distilbert-base-uncased')
encodings = tokenizer(df['text'].tolist(), truncation=True, padding=True)

# Dataset class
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

# Create dataset
dataset = IntentDataset(encodings, df['label_id'].tolist())

# Model
model = DistilBertForSequenceClassification.from_pretrained('distilbert-base-uncased', num_labels=len(label_encoder.classes_))

# Training setup
training_args = TrainingArguments(
    output_dir='./results',
    num_train_epochs=5,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    logging_dir='./logs',
    logging_steps=10,                                              
    # evaluation_strategy='epoch'
)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    tokenizer=tokenizer,
    data_collator=data_collator
)

# ...existing code...

def classify_intent(text):
    """
    Classifies the intent of the input text using the trained model.
    """
    # Load model and tokenizer
    model = DistilBertForSequenceClassification.from_pretrained("app/text_classifier_model")
    tokenizer = DistilBertTokenizerFast.from_pretrained("app/text_classifier_model")
    label_encoder = joblib.load("app/label_encoder.joblib")

    # Preprocess and tokenize
    cleaned_text = clean_text(text)
    inputs = tokenizer(cleaned_text, return_tensors="pt", truncation=True, padding=True)

    # Predict
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        predicted_class_id = logits.argmax().item()

    # Decode label
    intent = label_encoder.inverse_transform([predicted_class_id])[0]
    return intent

# Train
trainer.train()

# Save model and tokenizer
model.save_pretrained("app/text_classifier_model")
tokenizer.save_pretrained("app/text_classifier_model")

print("\n✅ Transformer-based classifier trained and saved to: app/text_classifier_model")

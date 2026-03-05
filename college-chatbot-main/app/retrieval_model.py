# import csv
# import os
# from difflib import get_close_matches
# from sentence_transformers import SentenceTransformer, util

# # Load model
# model = SentenceTransformer('all-MiniLM-L6-v2')

# # Load FAQ data from CSV
# csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'faq.csv')
# faq_data = []
# questions = []

# with open(csv_file, "r", encoding="utf-8") as file:
#     reader = csv.DictReader(file)
#     for row in reader:
#         question = row["question"].strip().lower()
#         answer = row["answer"].strip()
#         faq_data.append({"question": question, "answer": answer})
#         questions.append(question)

# # Precompute embeddings once
# question_embeddings = model.encode(questions, convert_to_tensor=True)


# def retrieval_based_response(user_message):
#     user_message = user_message.strip().lower()

#     # 1. Fuzzy match (fast)
#     match = get_close_matches(user_message, questions, n=1, cutoff=0.85)
#     if match:
#         for faq in faq_data:
#             if faq["question"] == match[0]:
#                 return faq["answer"]

#     # 2. Partial keyword match
#     for faq in faq_data:
#         if any(word in faq["question"] for word in user_message.split()):
#             return faq["answer"]

#     # 3. Semantic similarity (transformer-based)
#     user_embedding = model.encode(user_message, convert_to_tensor=True)
#     scores = util.cos_sim(user_embedding, question_embeddings)[0]
#     top_score_idx = scores.argmax().item()
#     best_score = scores[top_score_idx].item()

#     if best_score > 0.6:  # Semantic threshold
#         return faq_data[top_score_idx]["answer"]

#     return None


import csv
import os
from difflib import get_close_matches
from sentence_transformers import SentenceTransformer, util

# Load model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Load FAQ data from CSV
csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'faq.csv')
faq_data = []
questions = []

with open(csv_file, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        question = row["question"].strip().lower()
        answer = row["answer"].strip()
        faq_data.append({"question": question, "answer": answer})
        questions.append(question)

# Precompute embeddings
question_embeddings = model.encode(questions, convert_to_tensor=True)


def retrieval_based_response(user_message):
    user_message = user_message.strip().lower()

    # 1. Try fuzzy match first (if highly similar phrasing)
    match = get_close_matches(user_message, questions, n=1, cutoff=0.90)
    if match:
        for faq in faq_data:
            if faq["question"] == match[0]:
                return faq["answer"]

    # 2. Semantic match using SentenceTransformer
    user_embedding = model.encode(user_message, convert_to_tensor=True)
    scores = util.cos_sim(user_embedding, question_embeddings)[0]
    top_score_idx = scores.argmax().item()
    best_score = scores[top_score_idx].item()

    if best_score > 0.70:  # Adjust threshold to be more strict
        return faq_data[top_score_idx]["answer"]

    return None  # No confident match

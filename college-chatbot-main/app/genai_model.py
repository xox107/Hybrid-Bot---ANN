# app/genai_model.py

import os
from google import genai

# 🔐 Use environment variable (recommended)
# setx GEMINI_API_KEY "your_api_key_here"   (Windows)
# export GEMINI_API_KEY="your_api_key_here" (Linux/Mac)

client = genai.Client(
    api_key='AIzaSyDnpn2aNvY2SK_BlYNWL6J1IJO1otLYcwE'
)

SYSTEM_PROMPT = """
You are Campus Connect, a friendly college assistant.
Answer short, greetings, professional, and general and academic related questions politely.
"""

def gemini_response(user_input: str) -> str:
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{SYSTEM_PROMPT}\nUser: {user_input}"
        )
        return response.text.strip()

    except Exception as e:
        print("❌ Gemini Error:", e)
        return "Hello! How can I help you with college information?"





# from transformers import AutoModelForCausalLM, AutoTokenizer
# import torch

# # Load the DialoGPT-medium model and tokenizer once
# tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
# model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")

# # Keep history if needed
# chat_history_ids = None

# def dialogpt_response(user_input, chat_history=None):
#     global chat_history_ids

#     # Encode user input and append to chat history
#     new_input_ids = tokenizer.encode(user_input + tokenizer.eos_token, return_tensors='pt')

#     # Append tokens to the chat history
#     if chat_history is not None:
#         bot_input_ids = torch.cat([chat_history, new_input_ids], dim=-1)
#     else:
#         bot_input_ids = new_input_ids

#     # Generate a response
#     chat_history_ids = model.generate(
#         bot_input_ids,
#         max_length=1000,
#         pad_token_id=tokenizer.eos_token_id,
#         do_sample=True,
#         top_p=0.92,
#         top_k=50
#     )

#     # Decode and return the response
#     response = tokenizer.decode(chat_history_ids[:, bot_input_ids.shape[-1]:][0], skip_special_tokens=True)
#     return response


import csv
import os
import re
from datetime import datetime

now = datetime.now()

# Load rule-based FAQs
csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'faq.csv')

faq_data = []
with open(csv_file, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        faq_data.append({
            "question": row["question"].strip().lower(),
            "answer": row["answer"].strip()
        })

def rule_based_response(user_message):
    user_message = user_message.strip().lower()
    now = datetime.now()  # Refresh time on every call

    # Greetings
    if user_message in ["hi", "hello", "hey", "hola"]:
        return "Hi, how can I help you?"

    # Collect multiple matching responses
    datetime_responses = []

    if any(keyword in user_message for keyword in ["time now", "current time", "time"]):
        datetime_responses.append(f"The current time is {now.strftime('%I:%M %p')}.")

    if "date" in user_message:
        datetime_responses.append(f"Today's date is {now.strftime('%B %d, %Y')}.")

    if re.search(r'\bday\b', user_message):
        datetime_responses.append(f"Today is {now.strftime('%A')}.")

    if "year" in user_message:
        datetime_responses.append(f"The current year is {now.strftime('%Y')}.")

    if "month" in user_message:
        datetime_responses.append(f"The current month is {now.strftime('%B')}.")

    if "week" in user_message or "week number" in user_message:
        datetime_responses.append(f"This is week number {now.strftime('%U')} of the year.")

    # if "hour" in user_message:
    #     datetime_responses.append(f"The current hour is {now.strftime('%H')}.")

    if "minute" in user_message:
        datetime_responses.append(f"The current minute is {now.strftime('%M')}.")

    if "second" in user_message:
        datetime_responses.append(f"The current second is {now.strftime('%S')}.")

    # Leap year handling
    if "leap year" in user_message:
        # Check if a specific year is mentioned (4-digit number)
        match = re.search(r'\b(19|20)\d{2}\b', user_message)
        if match:
            year = int(match.group())
        else:
            year = now.year

        is_leap = (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0))
        return f"Yes, {year} is a leap year." if is_leap else f"No, {year} is not a leap year."

    # Return combined response if any datetime info was matched
    if datetime_responses:
        return ' '.join(datetime_responses)

    # Exact match fallback to CSV FAQ
    for faq in faq_data:
        if faq["question"] == user_message:
            return faq["answer"]

    return None  # No match


# import csv
# import os
# import re
# from datetime import datetime
# from textblob import TextBlob

# now = datetime.now()

# # Load FAQs from CSV
# csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'faq.csv')
# faq_data = []
# with open(csv_file, "r", encoding="utf-8") as file:
#     reader = csv.DictReader(file)
#     for row in reader:
#         faq_data.append({
#             "question": row["question"].strip().lower(),
#             "answer": row["answer"].strip()
#         })

# def autocorrect_sentence(sentence):
#     blob = TextBlob(sentence)
#     return str(blob.correct())

# def rule_based_response(user_message):
#     user_message = user_message.strip().lower()

#     # Greetings
#     if user_message in ["hi", "hello", "hey", "hola"]:
#         return "Hi, how can I help you?"

#     now = datetime.now()
#     if any(keyword in user_message for keyword in ["time now", "current time", "time"]):
#         return f"The current time is {now.strftime('%I:%M %p')}."
#     if "date" in user_message:
#         return f"Today's date is {now.strftime('%B %d, %Y')}."
#     if "day" in user_message:
#         return f"Today is {now.strftime('%A')}."
#     if "year" in user_message:
#         return f"The current year is {now.strftime('%Y')}."
#     if "month" in user_message:
#         return f"The current month is {now.strftime('%B')}."
#     if "week" in user_message:
#         return f"This is week number {now.strftime('%U')} of the year."
#     if "hour" in user_message:
#         return f"The current hour is {now.strftime('%H')}."
#     if "minute" in user_message:
#         return f"The current minute is {now.strftime('%M')}."
#     if "second" in user_message:
#         return f"The current second is {now.strftime('%S')}."
#     if "leap year" in user_message:
#         match = re.search(r'\b(19|20)\d{2}\b', user_message)
#         year = int(match.group()) if match else now.year
#         is_leap = (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0))
#         return f"Yes, {year} is a leap year." if is_leap else f"No, {year} is not a leap year."

#     # Check exact match from CSV
#     for faq in faq_data:
#         if faq["question"] == user_message:
#             return faq["answer"]

#     return None

# def get_bot_response(user_input):
#     # First attempt without correction
#     response = rule_based_response(user_input)
#     if response:
#         return response

#     # Autocorrect input and try again
#     corrected_input = autocorrect_sentence(user_input)  # <-- Correct function
#     if corrected_input != user_input:
#         corrected_response = rule_based_response(corrected_input)
#         if corrected_response:
#             return corrected_response

#     # Still nothing
#     return "I'm sorry, I couldn't find an answer to your question."


# # Example usage
# if __name__ == "__main__":
#     while True:
#         user_input = input("You: ")
#         if user_input.lower() in ["exit", "quit"]:
#             break
#         bot_response = get_bot_response(user_input)
#         print("Bot:", bot_response)

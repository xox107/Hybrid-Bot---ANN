from flask import Flask, request, jsonify
from flask_cors import CORS
from ml_classifier import classify_intent
from app.rule_bot import rule_based_response
from app.retrieval_model import retrieval_based_response
# from app.genai_model import dialogpt_response 
from app.genai_model import gemini_response

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET", "POST"])
def index():
    return "College Chatbot is running!"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"response": "Please enter a valid message."})

    response = get_bot_response(message)
    return jsonify({"response": response})

def get_bot_response(user_message):
    #Check for greeting
    msg = user_message.strip().lower()
    words = msg.split()
    greetings = {"hi", "hello", "hey", "vanakam"}
    if any(word in greetings for word in words):
        return "Hello, how can I help you?"

    # Step 1: Classify intent
    intent = classify_intent(user_message)
    print("ML_Classifier Triggered: Intent =", intent)

    # Step 2: Handle academic intent
    if intent == "academic":
        # Try rule-based first (for FAQs like timings, holidays, etc.)
        response = rule_based_response(user_message)
        if response:
            print("Rule_Based Triggered (Academic)")
            return response
        
        # Then try retrieval-based (for subject-specific Q&A)
        response = retrieval_based_response(user_message)
        if response:
            print("Retrieval_Based Triggered (Academic)")
            return response
        
        #try with DialogGPT as a fallback
        response = gemini_response(user_message)
        if response:
            print("DialoGPT Triggered (Casual)")
            return response

    # Step 3: Handle casual intent
    elif intent == "casual":
        response = gemini_response(user_message)
        if response:
            print("Gemini Triggered (Casual)")
            return response


    # Step 4: Handle abusive messages
    elif intent == "abusive":
        return "Your message contains inappropriate language. Please communicate respectfully."

    # Step 5: Unknown intent — fallback to rule-based or generic
    elif intent == "unknown":
        response = rule_based_response(user_message)
        if response:
            print("Rule_Based Triggered (Unknown)")
            return response

    return "I'm sorry, I didn't understand that. Please try rephrasing or ask something else."

if __name__ == "__main__":
    app.run(debug=True)

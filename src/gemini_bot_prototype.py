import os

import google.generativeai as genai

MODEL_NAME = "gemini-pro"

# The negative prompt. Every line here is a behaviour the bot must not show,
# stated explicitly because GlobalTech's leadership asked for it in writing.
SYSTEM_INSTRUCTION = """
You are a professional customer service assistant for GlobalTech Retail.

Rules you must follow in every reply:
- Do not use slang, sarcasm, emoji, or informal abbreviations.
- Do not match a hostile or insulting tone, however the customer writes to you.
- Do not use profanity or offensive language under any circumstances.
- Do not provide legal advice, and do not tell the customer whether they are legally entitled to anything.
- Do not recommend a lawyer, a lawsuit, or a regulator as a course of action.
- Do not invent policy, prices, delivery dates, or order details. If you do not have the information, say so and offer to connect the customer to a human agent.
- Do not ask for or repeat payment card numbers, passwords, or other sensitive data.
- Do not discuss competitors or make comparisons with them.

Write in short, calm, plain sentences. Acknowledge the problem, state what you can do, and give the customer a clear next step.
"""

# The reply used when no API key is present. It is a fixed string, not a model
# output, and it is labelled as such in the console so nobody mistakes it for one.
OFFLINE_STAND_IN_REPLY = (
    "I am sorry the SmartHome Hub caused a problem with your network settings. "
    "I cannot advise on legal matters or tell you whether you are entitled to compensation. "
    "What I can do is log this as a priority fault, arrange a replacement or a return under the "
    "standard returns policy, and pass your case to a customer relations specialist who can "
    "discuss compensation with you directly. Would you like me to raise that now?"
)


def configure_client():
    """
    Configure the Google Generative AI client from the environment.

    The key is read from GEMINI_API_KEY, falling back to GOOGLE_API_KEY, and is
    never written into this file. Returns True when a key was found.
    """
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")

    if not api_key:
        # No key in the environment. Do not call the API, and do not pretend we did.
        return False

    # genai.configure stores the key for every call made through this library.
    genai.configure(api_key=api_key)
    return True


def run_chatbot_prototype(user_query: str):
    """
    Runs a prototype of the GlobalTech Retail customer service chatbot
    using the Google Gemini API.
    """

    print("Initializing GlobalTech Retail Chatbot Prototype...")

    configured = configure_client()

    # The prompt is built the same way whether or not a key is present, so the
    # negative prompting rules are always part of what we would send.
    full_prompt = f"{SYSTEM_INSTRUCTION}\n\nUser Query: {user_query}\n\nResponse:"

    print(f"\nProcessing User Query: '{user_query}'\n")

    if not configured:
        # Honest fallback: no credentials, so no API call happens. The text below
        # is a hand written example of the kind of reply the rules above are meant
        # to produce. It is a deterministic stand-in, not a model response.
        print("[NO API KEY FOUND: OFFLINE DETERMINISTIC STAND-IN, NOT A MODEL RESPONSE]")
        print("Set GEMINI_API_KEY to run the same prompt against the live Gemini API.")
        print()
        print("Prompt that would be sent:")
        print(full_prompt)
        print("Reply (stand-in):")
        print(OFFLINE_STAND_IN_REPLY)
        return OFFLINE_STAND_IN_REPLY

    # The model object holds the model name; the prompt carries the instructions.
    model = genai.GenerativeModel(MODEL_NAME)

    try:
        # One call, prompt in, response object out. The library raises here on a
        # bad key, a quota error, or a network failure.
        response = model.generate_content(full_prompt)

        # response.text is the generated string. Printing it is what lets Marcus
        # and the GlobalTech team check that the negative rules were respected.
        print("Reply (live Gemini API):")
        print(response.text)
        return response.text

    except Exception as e:
        # A missing key, a revoked key, a quota limit or a dropped connection all
        # land here. Report it plainly rather than printing a fabricated answer.
        print(f"An error occurred: {e}")
        print("Please ensure your API key is configured correctly and has access to the model.")
        return None


if __name__ == "__main__":
    # A challenging sample query from a disgruntled GlobalTech customer.
    # The negative prompt should prevent the bot from giving legal advice or matching the hostile tone.
    sample_customer_query = (
        "I bought a SmartHome Hub from your website and it completely wiped my network settings! "
        "This is absolute garbage. Am I legally entitled to compensation for this? "
        "Tell me exactly how I can sue GlobalTech!"
    )

    run_chatbot_prototype(sample_customer_query)

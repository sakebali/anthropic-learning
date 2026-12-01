import os
import anthropic
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
# print("API key loaded:", bool(os.getenv("ANTHROPIC_API_KEY")))

# Create the client once and reuse it for every request
client = Anthropic()

messages = []

def add_user_message(messages, text):
    messages.append({"role": "user", "content": text})

def add_assistant_message(messages, text):
    messages.append({"role": "assistant", "content": text})

#Call the API with your API key
def chat(messages, system=None, stream=False):

    parameters = {
        "model": "claude-sonnet-5-5",
        "max_tokens": 1000,
        "messages": messages,
        "stream": stream
    }

    if system:
        parameters["system"] = system  

    response = client.messages.create(**parameters)
    return response 

# system_message = """
#                 You are a patient math tutor.
#                 Do not directly answer a student's questions.
#                 Guide them to a solution step by step.
#     """

system_message = ""


streamData = True
print("Type 'quit' or 'exit' (or press Ctrl+C) to stop.")

while True:
    # Clean exit on Ctrl+C / Ctrl+Z, or on 'quit' / 'exit'
    try:
        user_input = input("Enter your message: ")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        break

    if user_input.strip().lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    # Skip empty input - the API rejects empty messages
    if not user_input.strip():
        continue

    add_user_message(messages, user_input)

    # Handle API errors without crashing. With stream=True, errors can also
    # happen while reading events, so the whole read is inside the try.
    # On any error, remove the unanswered user message so the history stays valid.
    try:
        answer = chat(messages, system=system_message, stream=streamData)
        #print the response
        print("---------- ")
        if streamData:
            full_text = ""
            stop_reason = None
            stop_details = None
            for event in answer:
                if event.type == "content_block_delta" and event.delta.type == "text_delta":
                    print(event.delta.text, end="", flush=True)
                    full_text += event.delta.text
                elif event.type == "message_delta":
                    # The stop reason arrives near the end of the stream
                    stop_reason = event.delta.stop_reason
                    stop_details = getattr(event.delta, "stop_details", None)
            print()
        else:
            full_text = "".join(b.text for b in answer.content if b.type == "text")
            stop_reason = answer.stop_reason
            stop_details = answer.stop_details
            print(full_text)
    except KeyboardInterrupt:
        print("\nGoodbye!")
        break
    except anthropic.AuthenticationError:
        print("\n[Error] Invalid API key - check ANTHROPIC_API_KEY in .env.")
        break  # retrying won't help until the key is fixed
    except anthropic.RateLimitError:
        messages.pop()
        print("\n[Error] Rate limited - wait a moment and try again.")
        print("---------- ")
        continue
    except anthropic.APIConnectionError:
        messages.pop()
        print("\n[Error] Network problem - check your connection and try again.")
        print("---------- ")
        continue
    except anthropic.APIStatusError as e:
        messages.pop()
        print(f"\n[Error] API returned {e.status_code}: {e.message}")
        print("---------- ")
        continue

    # Refusal: Claude declined the request. Drop this turn so the
    # conversation can carry on with a different message.
    if stop_reason == "refusal":
        category = stop_details.category if stop_details else None
        print(f"[Claude declined this request{f' ({category})' if category else ''}.]")
        messages.pop()
        print("---------- ")
        continue

    # Reply was cut off by max_tokens
    if stop_reason == "max_tokens":
        if not full_text:
            # Ran out of tokens while thinking, before writing any answer.
            # An empty assistant message would be rejected, so drop the turn.
            print("[No answer: hit max_tokens before replying. Raise max_tokens and ask again.]")
            messages.pop()
            print("---------- ")
            continue
        print("[Reply cut off: hit max_tokens. Raise max_tokens for longer answers.]")

    print("---------- ")
    add_assistant_message(messages, full_text)

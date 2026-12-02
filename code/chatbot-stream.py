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

def add_assistant_message(messages, content):
    messages.append({"role": "assistant", "content": content})

# Returns the stream manager WITHOUT opening it.
# The request is only sent when the caller enters it with `with`.
def chat(messages, system=None, stop_sequences=None):

    parameters = {
        "model": "claude-sonnet-5-5",
        "max_tokens": 1000,
        "messages": messages,
    }

    if system:
        parameters["system"] = system

    # Claude stops as soon as its output contains any of these strings.
    # The matched string itself is not included in the reply.
    if stop_sequences:
        parameters["stop_sequences"] = stop_sequences

    return client.messages.stream(**parameters)

# Opens the stream, prints text as it arrives, and returns the complete Message.
def print_reply(stream_manager):
    with stream_manager as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        print()
        final_message = stream.get_final_message()

    return final_message

# system_message = """
#                 You are a patient math tutor.
#                 Do not directly answer a student's questions.
#                 Guide them to a solution step by step.
#     """

system_message = ""

# Example: stop_sequences = ["5"] makes "count to 10" stop at "1, 2, 3, 4, "
stop_sequences = []


print("Type 'quit' or 'exit' (or press Ctrl+C) to stop.")

while True:
    # 5. Clean exit on Ctrl+C / Ctrl+Z, or on 'quit' / 'exit'
    try:
        user_input = input("Enter your message: ")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        break

    if user_input.strip().lower() in ("quit", "exit"):
        print("Goodbye!")
        break

    # 1. Skip empty input - the API rejects empty messages
    if not user_input.strip():
        continue

    add_user_message(messages, user_input)
    print("---------- ")

    # 2. Handle API errors without crashing. On any error, remove the
    #    unanswered user message so the history stays valid.
    try:
        final_message = print_reply(
            chat(messages, system=system_message, stop_sequences=stop_sequences)
        )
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

    # print(final_message.content)

    # 4. Refusal: Claude declined the request. Drop this turn so the
    #    conversation can carry on with a different message.
    if final_message.stop_reason == "refusal":
        category = final_message.stop_details.category if final_message.stop_details else None
        print(f"[Claude declined this request{f' ({category})' if category else ''}.]")
        messages.pop()
        print("---------- ")
        continue

    # 3. Reply was cut off by max_tokens
    if final_message.stop_reason == "max_tokens":
        has_text = any(b.type == "text" for b in final_message.content)
        if not has_text:
            # Ran out of tokens while thinking, before writing any answer
            print("[No answer: hit max_tokens before replying. Raise max_tokens and ask again.]")
            messages.pop()
            print("---------- ")
            continue
        print("[Reply cut off: hit max_tokens. Raise max_tokens for longer answers.]")

    # 6. Reply ended because it hit one of our stop sequences
    if final_message.stop_reason == "stop_sequence":
        print(f"[Stopped at stop sequence: {final_message.stop_sequence!r}]")

    print("---------- ")
    # Save the full list of content blocks (text + thinking), not just the text
    add_assistant_message(messages, final_message.content)

ANTHROPIC LEARNING - CLAUDE CHATBOTS
====================================

Two small command-line chatbots that talk to Claude through the Anthropic
Python SDK. Both keep the conversation history, so Claude remembers what was
said earlier in the chat.


FILES
-----

code/chatbot.py
    Chatbot using client.messages.create().
    - Set streamData = True to print the reply as it arrives (raw stream
      events), or False to wait and print the whole reply at once.
    - Saves only the reply text to the conversation history.

code/chatbot-stream.py
    Chatbot using the SDK's streaming helper, client.messages.stream().
    - Always streams. stream.text_stream gives the text pieces, and
      stream.get_final_message() gives the complete reply at the end.
    - Saves the full reply (text + thinking blocks) to the history, so
      Claude can reuse its earlier thinking on later turns.
    - Also prints the raw content blocks after each reply (debug line).

requirements.txt
    Python packages needed: anthropic, python-dotenv.

.env
    Holds your API key (ANTHROPIC_API_KEY). Private - never share or commit it.

chatbot-env/
    The Python 3.13 virtual environment. Don't edit it; rebuild it from
    requirements.txt if needed.


SETUP (one time)
----------------

1. Get an API key from the Claude Console (Settings -> API Keys).
   It starts with "sk-ant-api".

2. Put it in .env at the project root, with no quotes or spaces:

       ANTHROPIC_API_KEY=sk-ant-api...

3. Install the packages (from the project root, in PowerShell):

       .\chatbot-env\Scripts\python.exe -m pip install -r requirements.txt


HOW TO RUN
----------

From the project root, in PowerShell:

    .\chatbot-env\Scripts\python.exe code\chatbot.py
or
    .\chatbot-env\Scripts\python.exe code\chatbot-stream.py

Type a message and press Enter. Claude's reply appears between two
"----------" lines.

To stop: type quit or exit, or press Ctrl+C.


SETTINGS YOU CAN CHANGE
-----------------------

In both files, inside chat():
    "model"       Which Claude model to use (currently claude-sonnet-5-5).
    "max_tokens"  Longest reply allowed (currently 1000). Claude's thinking
                  counts toward this limit, so raise it if replies get cut off.

Near the bottom of both files:
    system_message  Instructions that shape how Claude behaves. Uncomment the
                    "patient math tutor" example to try it out.

In chatbot.py only:
    streamData    True = print as the reply arrives, False = print at the end.


WHAT HAPPENS WHEN SOMETHING GOES WRONG
-------------------------------------

Both chatbots handle these without crashing:

    Empty message          Ignored; you're asked again.
    Invalid API key        Prints a message and stops. Fix the key in .env.
    Rate limit / network   Prints a message; you can try again.
    Other API errors       Prints the error code and message; you can continue.
    Reply cut off          Prints a note that max_tokens was reached.
    Claude declines        Prints a note; that message is dropped from the
                           history so you can carry on.

Note: temperature is no longer supported by this SDK version (2.15.0), so it
isn't used.

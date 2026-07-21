import os
from dotenv import load_dotenv
load_dotenv()
S=os.getenv("S")

import os
from anthropic import Anthropic

client = Anthropic(auth_token=S)

def add_user_message(messages, text):
    user_message = {"role": "user", "content": text}
    messages.append(user_message)

def add_assistant_message(messages, text):
    assistant_message = {"role": "assistant", "content": text}
    messages.append(assistant_message)

try:
    def chat(messages, system=None, stop_sequences=[]): #, temperature=1.0):
        params = {
                "model":"claude-sonnet-5",
                "max_tokens":1000,
                "thinking":{"type": "disabled"},
                "system":[
                    {"type": "text", "text": "You are Claude Code, Anthropic's official CLI for Claude."}#,
                    #{"type": "text", "text": "You are a patient math tutor. Do not directly answer a student's questions. Guide them to a solution step by step."}
                    ],
                "stop_sequences":stop_sequences,
                "messages":messages #,

                #"temperature":temperature
                #temperature not supported in sonnet-5
                }

        if system:
            system_message = {"type": "text", "text": system}
            params["system"].append(system_message);

        message = client.messages.create(**params)
        return message.content[0].text

    #############################
    ## actual code starts here ##
    #############################
    messages = []

    #while True:
     #   user_input = input("> ")
      #  add_user_message(messages, user_input)

       # answer = chat(messages, "You are a Python engineer who writes very concise code")

        #add_assistant_message(messages, answer)
        #print("---")
        #print(answer)
        #print("---")

    add_user_message(messages, "Count from 1 to 10")
    #answer = chat(messages, temperature=1.0)

    answer = chat(messages, stop_sequences=[", 5"])
    print(answer)

except Exception as e:
    print(f"Execution Error: {e}")

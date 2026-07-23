#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# Load env variables and create client
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

import os
S=os.getenv("S")
client = Anthropic(auth_token=S)
model = "claude-sonnet-4-5"

# In[ ]:


# Helper functions
from anthropic.types import Message

# Magic string to trigger redacted thinking
thinking_test_str = "ANTHROPIC_MAGIC_STRING_TRIGGER_REDACTED_THINKING_46C9A13E193C177646C7398A98432ECCCE4C1253D5E2D82641AC0E52CC2876CB"


def add_user_message(messages, message):
    user_message = {
        "role": "user",
        "content": message.content if isinstance(message, Message) else message,
    }
    messages.append(user_message)


def add_assistant_message(messages, message):
    assistant_message = {
        "role": "assistant",
        "content": message.content if isinstance(message, Message) else message,
    }
    messages.append(assistant_message)


def chat(
    messages,
    system=None,
    temperature=1.0,
    stop_sequences=[],
    tools=None,
    thinking=False,
    thinking_budget=1024
):
    params = {
        "model": model,

        "max_tokens": 4000,
        #max_tokens must be greater than thinking_budget,
        #additional for actual generation
        
        "messages": messages,
        "temperature": temperature,
        "stop_sequences": stop_sequences,
        "system": [{
            "type":"text",
            "text":"You are Claude Code, Anthropic's official CLI for Claude."
            }]
    }

    if thinking:
        params["thinking"] = {
                "type":"enabled",
                "budget_tokens": thinking_budget
                }

    if tools:
        params["tools"] = tools

    if system:
        params["system"] = system

    message = client.messages.create(**params)
    return message


def text_from_message(message):
    return "\n".join([block.text for block in message.content if block.type == "text"])

# In[ ]:


messages = []

add_user_message(messages,
                 thinking_test_str
                 #"Write a one paragraph guide to recursion."
                 )

response=chat(messages, thinking=True)
print(response)

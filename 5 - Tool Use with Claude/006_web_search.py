#!/usr/bin/env python
# coding: utf-8

# In[1]:


# Load env variables and create client
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

import os
S=os.getenv("S")

client = Anthropic(auth_token=S)
model = "claude-sonnet-5"

# In[2]:


# Helper functions
from anthropic.types import Message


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


def chat(messages, system=None, temperature=1.0, stop_sequences=[], tools=None, tool_choice=None):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
        "temperature": temperature,
        "stop_sequences": stop_sequences,
        "thinking": {"type":"disabled"},
        "system":[{
            "type":"text",
            "text":"You are Claude Code, Anthropic's official CLI for Claude."
            }]
    }

    if tools:
        params["tools"] = tools

    if tool_choice:
        params["tool_choice"] = tool_choice

    if system:
        params["system"] = system

    message = client.messages.create(**params)
    return message


def text_from_message(message):
    return "\n".join(
        [block.text for block in message.content if block.type == "text"]
    )

# In[ ]:

web_search_schema = {
        "type": "web_search_20250305",
        "name": "web_search",
        "max_uses": 5,
        "allowed_domains": ["nih.gov"] #optional to restrict
        }

messages = []
add_user_message(
    messages,
    """
    What's the best exercise for gaining leg muscle?
    """,
)
response = chat(messages, tools=[web_search_schema],
                tool_choice={"type":"tool", "name":"web_search"}) #had to force as Claude was not using tool
print(response)

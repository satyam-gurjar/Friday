import asyncio
import json
import os
import sys
from openai import OpenAI

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
from src.systemcontrol.browser import open_website   # 🔥 import your tool

client = OpenAI(
    base_url="http://10.169.167.118:8080/v1",
    api_key="not-needed"
)

messages = [
    {"role": "system", "content": "You are a helpful assistant. Use tools when needed."}
]

tools = [
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Open a website like YouTube, Google, Amazon, GitHub, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "site_name": {"type": "string"}
                },
                "required": ["site_name"]
            }
        }
    }
]


async def main():
    while True:
        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit"]:
            break

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="Qwen2.5-1.5B-Instruct",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        msg = response.choices[0].message

        # 🔥 TOOL CALL
        if msg.tool_calls:
            tool_call = msg.tool_calls[0]
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            if name == "open_website":
                # ✅ CALL ASYNC TOOL
                result = await open_website(None, **args)

            messages.append(msg)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

            second = client.chat.completions.create(
                model="Qwen2.5-1.5B-Instruct",
                messages=messages
            )

            final_reply = second.choices[0].message.content
            print("AI:", final_reply)

            messages.append({"role": "assistant", "content": final_reply})

        else:
            reply = msg.content
            print("AI:", reply)
            messages.append({"role": "assistant", "content": reply})


# 🔥 run async loop
asyncio.run(main())
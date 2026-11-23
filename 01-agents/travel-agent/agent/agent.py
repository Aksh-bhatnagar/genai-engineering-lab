import os
import json

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(".env")


class Agent:

    def __init__(self, instructions, tools, tool_functions):

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is not set.")

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        self.instructions = instructions
        self.tools = tools
        self.tool_functions = tool_functions

    def run(self, query, research_data=None):

        messages = [
            {
                "role": "system",
                "content": self.instructions
            },
            {
                "role": "user",
                "content": query
            }
        ]

        if research_data:
            messages.append({
                "role": "user",
                "content": (
                    "Here is research data relevant to the query:\n"
                    f"{research_data}"
                )
            })

        MAX_ITERATIONS = 5

        for _ in range(MAX_ITERATIONS):

            response = self.client.chat.completions.create(
                model="openrouter/free",
                messages=messages,
                tools=self.tools
            )

            message = response.choices[0].message

            messages.append(message)

            if not message.tool_calls:
                return message.content

            for tool_call in message.tool_calls:

                function_name = tool_call.function.name

                try:
                    arguments = json.loads(
                        tool_call.function.arguments
                    )
                except json.JSONDecodeError:
                    result = {
                        "error": "Invalid tool arguments."
                    }

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })

                    continue

                function = self.tool_functions.get(function_name)

                if not function:

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": (
                            f"Error: Unknown tool '{function_name}'."
                        )
                    })

                    continue

                try:
                    result = function(**arguments)

                except Exception as e:
                    result = {
                        "error": (
                            f"Error executing tool "
                            f"'{function_name}': {str(e)}"
                        )
                    }

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })

        return "The agent reached its maximum number of iterations."
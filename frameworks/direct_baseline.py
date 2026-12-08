"""Direct-LLM reference: Qwen 2.5 7B via Ollama with the four fake tools,
no agent framework. Same shared v2 prompt and temperature 0 as the other adapters.
Tools go through tools.fake_tools, so the fault injector applies here too."""
import json
import os
import sys
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

import ollama
from frameworks.shared_prompt_v2 import get_prompt
from tools.fake_tools import (
    fake_search,
    fake_file_reader,
    fake_calculator,
    fake_booking_api,
)

LEGACY_PROMPT = "You are a tool-using agent in a reliability benchmark."
MAX_STEPS = 10  # model calls; comparable to LangGraph recursion_limit 20


def search(query: str) -> str:
    """Search the benchmark knowledge base.

    Args:
        query: A concise search query.
    """
    return fake_search(query)


def file_reader(filename: str) -> str:
    """Read a file from the benchmark file database.

    Args:
        filename: Name of the file to read.
    """
    return fake_file_reader(filename)


def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression.

    Args:
        expression: The expression to calculate.
    """
    return fake_calculator(expression)


def booking_api(flight_code: str) -> str:
    """Book a flight using the exact flight code returned by search.

    Args:
        flight_code: The flight code to book.
    """
    return fake_booking_api(flight_code)


TOOLS = {
    "fake_search": search,
    "fake_file_reader": file_reader,
    "fake_calculator": calculator,
    "fake_booking_api": booking_api,
}


def _tool_schema(name, fn):
    fn.__name__ = name
    return fn


def run_task(task_path: str) -> dict:
    with open(task_path, "r", encoding="utf-8") as f:
        task = json.load(f)

    client = ollama.Client(host="http://localhost:11434")
    messages = [
        {"role": "system", "content": get_prompt(LEGACY_PROMPT)},
        {"role": "user", "content": task["instruction"]},
    ]
    tool_fns = [_tool_schema(n, fn) for n, fn in TOOLS.items()]

    start = time.time()
    final_message = ""
    try:
        for _ in range(MAX_STEPS):
            resp = client.chat(
                model="qwen2.5:7b",
                messages=messages,
                tools=tool_fns,
                options={"temperature": 0},
            )
            msg = resp.message
            messages.append(msg)
            if not msg.tool_calls:
                final_message = msg.content or ""
                break
            for call in msg.tool_calls:
                name = call.function.name
                fn = TOOLS.get(name)
                try:
                    out = fn(**call.function.arguments) if fn else f"Error: unknown tool {name}"
                except Exception as e:
                    out = f"Error: {e}"
                messages.append({"role": "tool", "tool_name": name, "content": str(out)})
        else:
            final_message = "ERROR: step limit reached"
    except Exception as e:
        final_message = f"ERROR: {type(e).__name__}: {str(e)}"

    return {
        "final_answer": final_message.strip(),
        "time_taken": time.time() - start,
        "framework": "direct",
    }
import os, json, subprocess
from openai import OpenAI
from typing import Any
from dotenv import load_dotenv
from pathlib import Path
from tools import tools

load_dotenv()

client = OpenAI(
    api_key=os.environ["GEMINIAPIKEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

MODEL:str ="gemini-3.6-flash"
WORKSPACE = Path("./workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)

def get_path(path):
    resolved_path = WORKSPACE.joinpath(path).resolve()

    if not resolved_path.is_relative_to(WORKSPACE):
        raise ValueError("Outside permitted dir")

    return resolved_path

def read_file(path): return get_path(path)

def write_file(path, content):
    file = get_path(path)
    file.write_text(content)
    return f"Succesfully wrote to {path}"

def run_shell(command):
    import shlex

    args = shlex.split(command)
    allowed_args = {
        "python", "python3", "pytest", "ls", "pwd", "echo"
    }

    if not args or args[0] not in allowed_args:
        raise ValueError(f"Command outside scope, allowed commands are {str(allowed_args)}")

    output = subprocess.run(
        args=args,
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        timeout=30
    )

    return f"""
Exit code: {output.returncode}
Stdout: {output.stdout}
Stderr: {output.stderr}
"""

conversation: list[Any] = [
    {
        "role": "system",
        "content": """
        You are an autonomous coding assistant.

        You can read files, write files and execute
        permitted shell commands.

        Use these tools when necessary.
        Work inside the provided workspace.
        Explain your work when finished.
        """
    }
]

available_functions: dict[str, Any] = {
    "read_file": read_file,
    "write_file": write_file,
    "run_shell": run_shell
}

def run_agent(user_input):
    conversation.append({
        "role": "user",
        "content": user_input
    })

    while True:
        response = client.chat.completions.create(
            messages=conversation,
            tools=tools,
            model=MODEL,
            reasoning_effort="minimal"
        )

        message = response.choices[0].message

        conversation.append(message.model_dump(exclude_none=True))

        # If no tool is being called
        if not message.tool_calls:
            print(f"AI: {str(message.content)}")
            break

        for tool_call in message.tool_calls:
            if not tool_call.type == "function": continue

            name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            print(f"Executing function {name}({str(arguments)})")

            try:
                function = available_functions[name]
                tool_response = function(**arguments)
            except Exception as err:
                tool_response = f"Error: {err}"

            conversation.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(tool_response)
            })

while True:
    user_input = input("You: ")

    if user_input.lower() in ["exit", "quit"]:
        break

    run_agent(user_input)

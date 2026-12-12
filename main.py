import os, json, subprocess
from openai import OpenAI, APIStatusError
from dotenv import load_dotenv
from pathlib import Path
from tools import tools
from typing import TypedDict, Any

load_dotenv()

client = OpenAI(
    api_key=os.environ["GEMINIAPIKEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

MODEL="gemini-3.6-flash"
WORKSPACE = Path("./workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)

def get_path(path):
    resolved = (WORKSPACE / path).resolve()

    if not resolved.is_relative_to(WORKSPACE):
        raise ValueError("Path outside workspace")

    return resolved

def read_file(path): return get_path(path).read_text()

def write_file(path, content):
    file = get_path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content)

    return f"Successfully wrote {path}"

def run_shell(command):
     # Deliberately restrict executable names.
    import shlex

    args = shlex.split(command)

    if not args or args[0] not in {
        "python", "python3", "pytest", "ls", "pwd"
    }:
        raise ValueError("Command not allowed")

    result = subprocess.run(
        args,
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        timeout=30
    )

    return (
        f"Exit code: {result.returncode}\n"
        f"STDOUT: {result.stdout}\n"
        f"STDERR: {result.stderr}"
    )

available_functions = {
    "read_file": read_file,
    "write_file": write_file,
    "run_shell": run_shell
}

class Message(TypedDict):
    role: str
    content: str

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

def run_agent(user_input):
    conversation.append({
        "role": "user",
        "content": user_input
    })

    while True:
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=conversation,
                reasoning_effort="minimal",
                tools=tools
            )

        except APIStatusError as e:
            print("Status:", e.status_code)
            print("Error:", e.response.text)
            raise

        message = response.choices[0].message

        # Save the assistant's response.
        conversation.append(message.model_dump(exclude_none=True))

        # No tool calls means the agent is finished.
        if not message.tool_calls:
            print(message.content)
            break

        # Execute every requested tool.
        for tool_call in message.tool_calls:
            if not tool_call.type == "function":
                continue

            name = tool_call.function.name
            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nExecuting: {name}({arguments})")

            try:
                function = available_functions[name]
                result = function(**arguments)
            except Exception as error:
                result = f"Error: {error}"

            # Return the result to the model.
            conversation.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })


while True:
    prompt = input("\nYou: ")

    if prompt.lower() in ["exit", "quit"]:
        break

    run_agent(prompt)
import logging
import os
from typing import Literal

from openai import OpenAI, OpenAIError
from pydantic import BaseModel, ConfigDict

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

# -----------------------------
# 1. Command Schema
# -----------------------------

class ParsedCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal[
        "press_key",
        "type_text",
        "hotkey",
        "unknown"
    ]

    key: str | None
    text: str | None
    keys: list[str] | None


# -----------------------------
# 2. Allowed Keyboard Keys
# -----------------------------

ALLOWED_KEYS = {
    "enter", "esc", "space", "tab",
    "backspace", "delete",
    "up", "down", "left", "right",
    "home", "end", "pageup", "pagedown"
}

ALLOWED_MODIFIERS = {
    "ctrl", "shift", "alt", "win"
}


def is_valid_key(key: str) -> bool:
    key = key.lower()

    if key in ALLOWED_KEYS:
        return True

    if len(key) == 1 and key.isascii() and key.isalnum():
        return True

    if key.startswith("f") and key[1:].isdigit():
        number = int(key[1:])
        return 1 <= number <= 12

    return False


# -----------------------------
# 3. Command Validation
# -----------------------------

def validate_command(command: ParsedCommand) -> dict:

    if command.action == "unknown":
        return {"action": "unknown"}

    if command.action == "press_key":
        key = command.key

        if not isinstance(key, str) or not is_valid_key(key):
            return {"action": "unknown"}

        return {
            "action": "press_key",
            "key": key.lower()
        }

    if command.action == "type_text":
        text = command.text

        if not isinstance(text, str) or not text:
            return {"action": "unknown"}

        if len(text) > 5000:
            return {"action": "unknown"}

        return {
            "action": "type_text",
            "text": text
        }

    if command.action == "hotkey":
        keys = command.keys

        if not isinstance(keys, list) or not 2 <= len(keys) <= 4:
            return {"action": "unknown"}

        if not all(isinstance(key, str) for key in keys):
            return {"action": "unknown"}

        keys = [key.lower() for key in keys]

        if keys[0] not in ALLOWED_MODIFIERS:
            return {"action": "unknown"}

        if not all(
            key in ALLOWED_MODIFIERS or is_valid_key(key)
            for key in keys
        ):
            return {"action": "unknown"}

        return {
            "action": "hotkey",
            "keys": keys
        }

    return {"action": "unknown"}


# -----------------------------
# 4. AI Configuration
# -----------------------------

SYSTEM_PROMPT = """
You are a voice command parser for a keyboard automation app.

The input may be Persian or English.

Classify the transcript into:

1. press_key:
   Press one keyboard key.

2. type_text:
   Type the exact recognized text.

3. hotkey:
   Press a keyboard shortcut.

4. unknown:
   Use when the command is unclear.

Rules:
- A single English letter means press_key.
- Normal words and sentences mean type_text.
- Preserve the exact text when typing.
- Never invent missing text.
- Never execute commands.
- Return the required structured output.
"""


# -----------------------------
# 5. Main Parser Function
# -----------------------------


def parse_command(transcript: str) -> dict:

    # Check input
    if not isinstance(transcript, str) or not transcript.strip():
        return {"action": "unknown"}

    # Read API configuration
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")

    if not api_key or not model:
        logger.warning("OpenAI configuration is missing.")
        return {"action": "unknown"}

    try:
        client = OpenAI(
            api_key=api_key,
            timeout=20.0,
            max_retries=2
        )

        response = client.responses.parse(
            model=model,
            input=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": transcript
                }
            ],
            text_format=ParsedCommand
        )

        command = response.output_parsed

        if command is None:
            logger.warning("AI returned no parsed command.")
            return {"action": "unknown"}

        return validate_command(command)

    except OpenAIError:
        logger.exception("OpenAI API request failed.")
        return {"action": "unknown"}

    except Exception:
        logger.exception("Unexpected parser error.")
        return {"action": "unknown"}

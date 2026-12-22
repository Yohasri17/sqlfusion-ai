"""Loads the AI model and sends messages to it."""

from functools import lru_cache
from threading import Lock

from huggingface_hub import hf_hub_download
from langchain_core.messages import convert_to_openai_messages
from llama_cpp import Llama

import config

# The model can answer only one question at a time, so other visitors wait here.
model_lock = Lock()


def find_model_file():
    """Use the model in the models folder. If there is none, download it (about 1.1 GB)."""
    local_files = sorted(config.MODEL_FOLDER.glob("*.gguf"))
    if local_files:
        return str(local_files[0])
    return hf_hub_download(repo_id=config.MODEL_REPO, filename=config.MODEL_FILE)


@lru_cache(maxsize=1)  # load once, then share the same model with every visitor
def load_model():
    return Llama(model_path=find_model_file(), n_ctx=config.MODEL_CONTEXT, verbose=False)


def ask_model(prompt):
    """Send a LangChain prompt to the model and return its reply as text."""
    with model_lock:
        reply = load_model().create_chat_completion(
            messages=convert_to_openai_messages(prompt.to_messages()),
            temperature=0,  # always choose the most likely words, for steady answers
            max_tokens=config.MAX_ANSWER_TOKENS,
        )
    return reply["choices"][0]["message"]["content"]

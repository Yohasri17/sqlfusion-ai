"""Loads the AI model and sends messages to it."""

from threading import Lock

import streamlit as st
from huggingface_hub import hf_hub_download
from langchain_core.messages import convert_to_openai_messages
from llama_cpp import Llama

import config

# After a push, Streamlit loads these files again without restarting. st.cache_resource keeps
# its content, so there is still one model and one lock. A second model would fill the memory.


@st.cache_resource(show_spinner=False)
def get_lock():
    """The model can answer only one question at a time, so other visitors wait for this lock."""
    return Lock()


def find_model_file():
    """Use the model in the models folder. If there is none, download it (about 1.1 GB)."""
    local_files = sorted(config.MODEL_FOLDER.glob("*.gguf"))
    if local_files:
        return str(local_files[0])
    return hf_hub_download(repo_id=config.MODEL_REPO, filename=config.MODEL_FILE)


@st.cache_resource(show_spinner=False)  # load once, then share the same model with every visitor
def load_model():
    return Llama(
        model_path=find_model_file(),
        n_ctx=config.MODEL_CONTEXT,
        n_threads=config.MODEL_THREADS,
        n_threads_batch=config.MODEL_THREADS,
        verbose=False,
    )


def ask_model(prompt):
    """Send a LangChain prompt to the model and return its reply as text."""
    with get_lock():
        reply = load_model().create_chat_completion(
            messages=convert_to_openai_messages(prompt.to_messages()),
            temperature=0,  # always choose the most likely words, for steady answers
            max_tokens=config.MAX_ANSWER_TOKENS,
        )
    return reply["choices"][0]["message"]["content"]
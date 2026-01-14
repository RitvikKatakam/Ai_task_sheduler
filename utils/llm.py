import os
try:
    from langchain_groq import ChatGroq
except Exception:
    ChatGroq = None


def _get_api_key():
    """Try Streamlit secrets first, then environment variable GROK_API_KEY."""
    try:
        import streamlit as st
        return st.secrets.get("grok_api_key")
    except Exception:
        return os.environ.get("GROK_API_KEY")


def generate_llm_summary(tasks):
    """Generate a concise summary of tasks using Grok via langchain_groq.
    This function is resilient: if the backend or key is missing it returns a helpful message.
    """
    if not tasks:
        return "No tasks available."

    if ChatGroq is None:
        # Backend not available — do not display a message in the UI
        return ""

    api_key = _get_api_key()
    if not api_key:
        # No API key — silently return empty summary so UI stays clean
        return ""

    llm = ChatGroq(groq_api_key=api_key, model="openai/gpt-oss-120b")

    task_text = "\n".join([f"- {t.get('raw', '')}" for t in tasks])
    prompt = f"""
You are an intelligent assistant that helps summarize task lists.
Given the following tasks:
{task_text}

Please provide a concise summary of these tasks, grouping them by category or priority if possible.
"""
    try:
        response = llm.invoke(prompt)
        return getattr(response, "content", str(response))
    except Exception as e:
        return f"Error generating summary. Details: {e}"

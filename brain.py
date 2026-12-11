"""Step 1 Brain — pluggable LLM.

If OPENAI_API_KEY is set, it calls an OpenAI-compatible chat API.
If no key is set, it uses DummyBrain so Step 1 can be tested
without spending money or sharing a key. Swap DummyBrain for the
real API later — agent.py does not change.
"""
import os
import json
import urllib.request


class DummyBrain:
    """Test brain: echoes intent in the agent's style, no API call."""
    def reply(self, system_prompt, memory, history, user_text):
        name = "bro"
        # Use memory if user told us their name later — simple check
        if "mera naam" in user_text.lower():
            return "Ok, naam yaad rakh liya hai. Aage se usi naam se bulaunga."
        return (
            f"[DummyBrain test reply] Tumne bola: '{user_text}'. "
            "Main Step 1 agent hoon — system prompt aur memory load karke jawab de raha hoon. "
            "Asli LLM key lagate hi yehi jagah real reply dega."
        )


class OpenAICompatibleBrain:
    def __init__(self, api_key=None, base_url=None, model="gpt-4o-mini"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.model = os.environ.get("AGENT_MODEL", model)
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY missing")

    def reply(self, system_prompt, memory, history, user_text):
        messages = [{"role": "system", "content": system_prompt + "\n\nMemory:\n" + memory}]
        messages += history[-10:]
        messages.append({"role": "user", "content": user_text})
        body = json.dumps({"model": self.model, "messages": messages}).encode()
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
        return data["choices"][0]["message"]["content"]


def make_brain():
    if os.environ.get("OPENAI_API_KEY"):
        return OpenAICompatibleBrain()
    return DummyBrain()

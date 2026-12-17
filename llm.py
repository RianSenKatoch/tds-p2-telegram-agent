"""Ask an AI, and move to the next one by itself when one fails. Used by the P2 agent and the GA6 watcher."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HOME = Path.home() / ".p2-agent"
PLACES = {  # name -> (address, key file in HOME, name of the setting that can hold the key instead)
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "gemini", "GEMINI_API_KEY"),
    "openai": ("https://aipipe.org/openai/v1/chat/completions", "aipipe", "AIPIPE_TOKEN"),
}
REST = {}   # model -> time until which it is left alone after a failure
CLAUDE = Path.home() / ".local/bin/claude"
USED = {}   # model -> [input tokens, output tokens]


class LLMError(Exception):
    pass


def key(place):
    """Read fresh each time, so a renewed key needs no restart."""
    if place == "claude":       # your own Claude Pro/Max through Claude Code (installed and logged in once); only its presence is checked
        if sys.platform == "win32":
            return "login" if claude_exe() else ""
        return "login" if CLAUDE.exists() and (Path.home() / ".claude/.credentials.json").exists() else ""
    _, name, env = PLACES[place]
    f = HOME / name
    if sys.platform != "win32" and f.exists():
        return f.read_text().strip()
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                return winreg.QueryValueEx(k, env)[0].strip()
        except OSError:
            pass
    return os.environ.get(env, "").strip()


def claude_exe():
    import shutil
    return shutil.which("claude") or next((str(p) for p in (Path.home() / ".local/bin/claude.exe",) if p.exists()), None)


def fit(messages, place):
    """Gemini signs its tool calls and wants the signature back; other AIs refuse it. Both must accept a talk started by the other."""
    out = []
    for m in messages:
        if m.get("tool_calls"):
            calls = [{k: v for k, v in c.items() if k in ("id", "type", "function")} for c in m["tool_calls"]]
            if place == "gemini":
                for c, old in zip(calls, m["tool_calls"]):
                    c["extra_content"] = old.get("extra_content") or {"google": {"thought_signature": "skip_thought_signature_validator"}}
            m = {**m, "tool_calls": calls}
        m = {k: v for k, v in m.items() if k in ("role", "content", "tool_calls", "tool_call_id")}
        out.append(m)
    return out


def send(url, body, k, timeout):
    req = urllib.request.Request(url, body, {"Authorization": "Bearer " + k, "Content-Type": "application/json", "User-Agent": "python"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def claude(messages, tools, name, effort, timeout):
    """One step by Claude Code with all its own tools off: it only names the tool this program should run."""
    system, blocks = "", []
    for m in messages:
        c = m.get("content")
        if m["role"] == "system":
            system += c
            continue
        for x in (c if isinstance(c, list) else [{"type": "text", "text": c}] if c else []):
            if x["type"] == "image_url":
                head, data = x["image_url"]["url"].split(",", 1)
                blocks.append({"type": "image", "source": {"type": "base64", "media_type": head[5:].split(";")[0], "data": data}})
            else:
                blocks.append({"type": "text", "text": {"tool": "RESULT: ", "assistant": "YOU SAID: "}.get(m["role"], "") + x["text"]})
        for t in m.get("tool_calls") or []:
            blocks.append({"type": "text", "text": f"YOU CALLED {t['function']['name']}: {t['function']['arguments']}"})
    blocks.append({"type": "text", "text": "Give the next tool call or calls now."})
    system += ("\n\nYou work step by step. In each answer you only name the next call(s) to these tools; another program runs them and "
               "shows you the RESULT in the next step. Tools:\n" + json.dumps([t["function"] for t in tools]))
    schema = {"type": "object", "required": ["calls"], "properties": {"calls": {"type": "array", "minItems": 1, "items": {
        "type": "object", "required": ["name", "arguments"], "properties": {
            "name": {"type": "string", "enum": [t["function"]["name"] for t in tools]}, "arguments": {"type": "object"}}}}}}
    empty = HOME / "empty"
    empty.mkdir(exist_ok=True)
    exe = claude_exe() if sys.platform == "win32" else str(CLAUDE)
    cmd = [exe, "-p", "--model", name, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands",
           "--no-session-persistence", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--system-prompt", system, "--json-schema", json.dumps(schema)] + (["--effort", effort] if effort else [])
    line = json.dumps({"type": "user", "message": {"role": "user", "content": blocks}}) + "\n"
    r = subprocess.run(cmd, input=line, capture_output=True, text=True, encoding="utf8", timeout=timeout, cwd=empty,
                       env=({k: v for k, v in os.environ.items() if not any(w in k.upper() for w in ("KEY", "TOKEN", "SECRET"))} | {"DISABLE_AUTOUPDATER": "1"})
                       if sys.platform == "win32" else {"HOME": str(Path.home()), "PATH": "/usr/bin:/bin", "DISABLE_AUTOUPDATER": "1"})
    last = next((j for j in (json.loads(x) for x in reversed(r.stdout.splitlines()) if x.startswith("{")) if j.get("type") == "result"), None)
    if not last or last.get("is_error") or not (last.get("structured_output") or {}).get("calls"):
        raise ValueError("Claude: " + str((last or {}).get("result") or r.stderr or "no answer")[:150])
    u = last.get("usage") or {}
    return {"choices": [{"message": {"role": "assistant", "tool_calls": [
        {"id": "call_" + uuid.uuid4().hex[:20], "type": "function", "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
        for c in last["structured_output"]["calls"]]}}],
        "usage": {"prompt_tokens": sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
                  "completion_tokens": u.get("output_tokens")}}


def ask(messages, tools, models, say=print, timeout=100, rounds=3):
    """models: best first, like "gemini:gemini-4-hydrogen" or "openai:gpt-5.4-mini@medium". Raises LLMError when none answers."""
    problems = []
    for turn in range(rounds):
        for model in models:
            place, _, rest = model.partition(":")
            name, _, effort = rest.partition("@")
            k = key(place)
            if not k:
                problems.append(f"{model}: no key"); continue
            if REST.get(model, 0) > time.time():
                continue
            data = {} if place == "claude" else {"model": name, "messages": fit(messages, place), "tools": tools, "max_completion_tokens": 8000}
            if place == "gemini":
                data["max_tokens"] = data.pop("max_completion_tokens") * 2      # its hidden thinking counts too
            if effort:
                data["reasoning_effort"] = effort
            try:
                j = claude(messages, tools, name, effort, 240) if place == "claude" else send(PLACES[place][0], json.dumps(data).encode(), k, min(timeout, 45) if place == "gemini" else timeout)
                m = j["choices"][0]["message"]
                if not (m.get("content") or m.get("tool_calls")):
                    raise ValueError("empty answer")
                u, t = j.get("usage") or {}, USED.setdefault(model, [0, 0])
                t[0] += u.get("prompt_tokens") or 0; t[1] += u.get("completion_tokens") or 0
                return {"role": "assistant", **m}
            except urllib.error.HTTPError as e:
                why = f"{model}: HTTP {e.code} {e.read()[:200]!r}"
                REST[model] = time.time() + {429: 65, 401: 1800, 402: 1800, 403: 1800, 404: 1800, 400: 0}.get(e.code, 20)
            except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.TimeoutExpired) as e:
                why = f"{model}: {type(e).__name__} {str(e)[:100]}"
                REST[model] = time.time() + (1800 if "limit" in str(e).lower() else 120 if "timed out" in str(e) else 10)      # a slow AI must not eat the task's time
            why = why.replace(k, "[key]")
            problems.append(why); say("AI failed, trying the next one:", why[:200])
        if turn < rounds - 1:
            ready = [REST.get(x, 0) for x in models if key(x.partition(":")[0])]
            if not ready:
                break
            time.sleep(min(70, max(2, min(ready) - time.time())))
    raise LLMError("; ".join(problems[-6:])[:700])

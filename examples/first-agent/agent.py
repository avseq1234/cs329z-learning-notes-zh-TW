"""A minimal agent loop: a local model proposes tool calls, and this program runs them.

  python3 agent.py                     # ask the default question
  python3 agent.py "your question"     # ask your own
  python3 agent.py --replay            # print the recorded run; no Ollama needed

Requires Python 3.9+ and the standard library. Live runs need Ollama with the model pulled.
"""
import argparse
import ast
import json
import operator
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
GLOSSARY = HERE.parent.parent / "GLOSSARY.md"
RECORDED = HERE / "recorded_run.json"
MODEL = "qwen2.5:3b"
HOST = "http://localhost:11434"
MAX_TURNS = 6
QUESTION = (
    "Look up pass^k in the glossary. If an agent succeeds on a task 90% of the time "
    "and its trials are independent, what is its pass^3?"
)
SYSTEM = (
    "You answer questions with the help of tools. Use lookup_term to read the glossary "
    "definition of a term, and calculator for any arithmetic. Once you have what you need, "
    "answer in one or two sentences."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_term",
            "description": "Return the definition of a term from this wiki's glossary.",
            "parameters": {
                "type": "object",
                "properties": {"term": {"type": "string", "description": "The term, such as ReAct or pass^k."}},
                "required": ["term"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate an arithmetic expression using + - * / ** and parentheses.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "For example: 0.9 ** 3"}},
                "required": ["expression"],
            },
        },
    },
]

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def calculator(expression):
    """Evaluate arithmetic without eval(): only numbers and the operators in _OPS are accepted."""
    def ev(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")
            return _OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("only numbers and + - * / ** ( ) are allowed")

    value = ev(ast.parse(expression.replace("^", "**"), mode="eval").body)
    return str(round(value, 10)) if isinstance(value, float) else str(value)


def _norm(text):
    return re.sub(r"[^a-z0-9^@\u4e00-\u9fff]", "", text.lower())


def lookup_term(term):
    """Find a '### Term' heading in GLOSSARY.md, matching the name or the text in parentheses."""
    want = _norm(term)
    for entry in re.split(r"^### ", GLOSSARY.read_text(encoding="utf8"), flags=re.M)[1:]:
        heading, _, body = entry.partition("\n")
        names = [heading] + [name for name in re.split(r"[()（），]", heading) if name.strip()]
        if want in {_norm(name) for name in names}:
            definition = body.strip().splitlines()[0].lstrip("- ").strip()
            definition = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", definition).replace("`", "")
            return f"{heading.strip()}: {definition}"
    return f'No glossary entry for "{term}".'


TOOL_FUNCS = {"lookup_term": (lookup_term, "term"), "calculator": (calculator, "expression")}


def run_tool(name, arguments):
    """Check a proposed call before running it; problems go back to the model as text."""
    if name not in TOOL_FUNCS:
        return f'error: unknown tool "{name}". Available tools: {", ".join(TOOL_FUNCS)}.'
    func, param = TOOL_FUNCS[name]
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return f"error: arguments for {name} are not valid JSON."
    if not isinstance(arguments, dict) or not isinstance(arguments.get(param), str):
        return f'error: {name} needs a string argument "{param}".'
    try:
        return func(arguments[param])
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as error:
        return f"error: {error}"


def ollama_chat(model, host):
    def chat(messages):
        body = {"model": model, "messages": messages, "tools": TOOLS, "stream": False,
                "options": {"temperature": 0, "seed": 1}}
        request = urllib.request.Request(f"{host}/api/chat", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)["message"]
    return chat


def run(question, chat, max_turns=MAX_TURNS, on_event=lambda event: None):
    """The loop: ask the model, run any tool calls it proposes, return the results, repeat."""
    events = []

    def emit(**event):
        events.append(event)
        on_event(event)

    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    for turn in range(1, max_turns + 1):
        reply = chat(messages)
        calls = reply.get("tool_calls") or []
        messages.append({"role": "assistant", "content": reply.get("content", ""), "tool_calls": calls})
        if not calls:
            emit(type="answer", turn=turn, text=reply.get("content", "").strip())
            emit(type="stop", reason="answered")
            return events
        for call in calls:
            name = call.get("function", {}).get("name", "")
            arguments = call.get("function", {}).get("arguments", {})
            emit(type="proposal", turn=turn, tool=name, arguments=arguments)
            result = run_tool(name, arguments)
            emit(type="observation", turn=turn, tool=name, result=result)
            messages.append({"role": "tool", "tool_name": name, "content": result})
    emit(type="stop", reason="turn_limit", max_turns=max_turns)
    return events


def _short(text, width=96):
    text = " ".join(str(text).split())
    return text if len(text) <= width else text[: width - 1] + "…"


def render(event):
    kind = event["type"]
    if kind == "proposal":
        arguments = event["arguments"]
        shown = arguments if isinstance(arguments, str) else json.dumps(arguments, ensure_ascii=False)
        return f"Turn {event['turn']}  model proposes  {event['tool']}({shown})"
    if kind == "observation":
        return f"        program runs    {event['tool']} -> {_short(event['result'])}"
    if kind == "answer":
        return f"Turn {event['turn']}  model answers   {event['text'] or '(empty reply)'}"
    if event["reason"] == "answered":
        return "Stopped: the model answered instead of proposing another tool call."
    return f"Stopped: reached the {event['max_turns']}-turn limit without an answer."


def header(question, model):
    return f"Question: {question}\nModel:    {model} (Ollama, temperature 0)\n"


def replay(path=RECORDED):
    run_data = json.loads(Path(path).read_text(encoding="utf8"))
    lines = [header(run_data["question"], run_data["model"])]
    lines += [render(event) for event in run_data["events"]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("question", nargs="?", default=QUESTION)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--host", default=HOST)
    parser.add_argument("--max-turns", type=int, default=MAX_TURNS)
    parser.add_argument("--replay", action="store_true", help="print the recorded run instead of calling a model")
    parser.add_argument("--record", metavar="PATH", help="save this run's events as JSON")
    args = parser.parse_args(argv)

    if args.replay:
        print(replay(), end="")
        return 0

    print(header(args.question, args.model))
    try:
        events = run(args.question, ollama_chat(args.model, args.host), args.max_turns,
                     on_event=lambda event: print(render(event), flush=True))
    except urllib.error.HTTPError as error:
        print(f"Ollama returned {error.code}. If the model is missing, run: ollama pull {args.model}",
              file=sys.stderr)
        return 1
    except urllib.error.URLError:
        print(f"Could not reach Ollama at {args.host}. Install it from https://ollama.com, run "
              f"'ollama pull {args.model}', and try again.\nTo read a recorded run instead: "
              f"python3 agent.py --replay", file=sys.stderr)
        return 1
    if args.record:
        record = {"model": args.model, "question": args.question, "events": events}
        Path(args.record).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

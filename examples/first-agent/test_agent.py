import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent

_README = Path(__file__).resolve().parent / "README.md"
_START = "<!-- recorded-run:start -->"
_END = "<!-- recorded-run:end -->"


def scripted(*replies):
    """A stand-in for the model: returns the given replies in order and keeps what it was sent."""
    seen = []

    def chat(messages):
        seen.append([dict(message) for message in messages])
        return replies[len(seen) - 1]

    chat.seen = seen
    return chat


def call(name, arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": name, "arguments": arguments}}]}


def answer(text):
    return {"role": "assistant", "content": text}


class CalculatorTest(unittest.TestCase):
    def test_lecture_4_example(self):
        self.assertEqual(agent.calculator("17423 * 892"), "15541316")

    def test_power_and_caret(self):
        self.assertEqual(agent.calculator("0.9 ** 3"), "0.729")
        self.assertEqual(agent.calculator("0.9^3"), "0.729")

    def test_rejects_anything_but_arithmetic(self):
        for expression in ["__import__('os').system('ls')", "abs(-1)", "x + 1", "'a' * 3"]:
            with self.assertRaises(ValueError):
                agent.calculator(expression)

    def test_rejects_huge_exponent(self):
        with self.assertRaises(ValueError):
            agent.calculator("10 ** 10000")


class LookupTest(unittest.TestCase):
    def test_finds_pass_k(self):
        result = agent.lookup_term("pass^k")
        self.assertTrue(result.startswith("pass^k:"))
        self.assertIn("k 次試驗是否全部成功", result)
        self.assertNotIn("](", result)

    def test_matches_name_or_expansion(self):
        self.assertTrue(agent.lookup_term("react").startswith("ReAct（推理與行動，Reasoning and Acting）:"))
        self.assertTrue(agent.lookup_term("Reasoning and Acting").startswith("ReAct"))
        self.assertTrue(agent.lookup_term("思維鏈").startswith("CoT"))

    def test_unknown_term(self):
        self.assertEqual(agent.lookup_term("pass^3"), 'No glossary entry for "pass^3".')


class RunToolTest(unittest.TestCase):
    def test_unknown_tool_is_reported_not_run(self):
        self.assertIn('unknown tool "search"', agent.run_tool("search", {"query": "x"}))

    def test_missing_or_wrong_argument(self):
        self.assertIn('needs a string argument "expression"', agent.run_tool("calculator", {"expr": "1+1"}))
        self.assertIn('needs a string argument "expression"', agent.run_tool("calculator", {"expression": 2}))

    def test_json_string_arguments(self):
        self.assertEqual(agent.run_tool("calculator", '{"expression": "2 + 3"}'), "5")
        self.assertIn("not valid JSON", agent.run_tool("calculator", "{oops"))

    def test_tool_errors_become_text(self):
        self.assertEqual(agent.run_tool("calculator", {"expression": "1 / 0"}), "error: division by zero")


class LoopTest(unittest.TestCase):
    def test_observation_shapes_the_next_call(self):
        chat = scripted(call("lookup_term", {"term": "pass^k"}),
                        call("calculator", {"expression": "0.9 ** 3"}),
                        answer("pass^3 is 0.729."))
        events = agent.run(agent.QUESTION, chat)
        kinds = [event["type"] for event in events]
        self.assertEqual(kinds, ["proposal", "observation", "proposal", "observation", "answer", "stop"])
        self.assertIn("k 次試驗是否全部成功", events[1]["result"])
        self.assertEqual(events[3]["result"], "0.729")
        self.assertEqual(events[-1]["reason"], "answered")
        second_request = chat.seen[1]
        self.assertEqual(second_request[-1]["role"], "tool")
        self.assertIn("k 次試驗是否全部成功", second_request[-1]["content"])

    def test_bad_call_goes_back_to_the_model(self):
        chat = scripted(call("search", {"query": "pass^k"}), answer("I could not find it."))
        events = agent.run("What is pass^k?", chat)
        self.assertIn("unknown tool", events[1]["result"])
        self.assertIn("unknown tool", chat.seen[1][-1]["content"])
        self.assertEqual(events[-1]["reason"], "answered")

    def test_turn_limit_stops_the_loop(self):
        chat = scripted(*[call("calculator", {"expression": "1 + 1"})] * 3)
        events = agent.run("Keep adding.", chat, max_turns=3)
        self.assertEqual(sum(event["type"] == "proposal" for event in events), 3)
        self.assertEqual(events[-1], {"type": "stop", "reason": "turn_limit", "max_turns": 3})
        self.assertIn("3-turn limit", agent.render(events[-1]))


class RecordedRunTest(unittest.TestCase):
    def test_readme_shows_the_recorded_run(self):
        readme = _README.read_text(encoding="utf8")
        start = readme.index(_START) + len(_START)
        block = readme[start:readme.index(_END, start)].strip("\n").splitlines()
        shown = "\n".join(line for line in block if not line.startswith("```")) + "\n"
        self.assertEqual(shown, agent.replay())

    def test_recorded_run_used_the_documented_model_and_question(self):
        recorded = json.loads(agent.RECORDED.read_text(encoding="utf8"))
        self.assertEqual(recorded["model"], agent.MODEL)
        self.assertEqual(recorded["question"], agent.QUESTION)


if __name__ == "__main__":
    unittest.main()

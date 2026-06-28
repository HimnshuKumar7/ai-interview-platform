"""
All LLM calls for the interview platform go through this module:

- generate_question(...)  -> a fresh coding question as structured JSON
- review_code(...)        -> score + feedback on a final submission
- get_hint(...)           -> a single progressive hint, never the full solution
- chat_reply(...)         -> free-form interviewer chat during the session

If GROQ_API_KEY is not set, or the API call fails for any reason, every
function falls back to a small built-in deterministic response so the rest
of the app (sockets, DB, leaderboard, frontend) stays demoable without a key.
"""

import json
import random
from typing import Any, Optional

from .config import settings

_client = None
if settings.groq_api_key:
    from groq import Groq

    _client = Groq(api_key=settings.groq_api_key)


def _chat_json(system_prompt: str, user_prompt: str) -> Optional[dict[str, Any]]:
    """Call the Groq chat completion endpoint and parse a JSON object back.
    Returns None if no client is configured or the call/parse fails."""
    if _client is None:
        return None
    try:
        resp = _client.chat.completions.create(
            model=settings.groq_model,
            temperature=0.5,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = resp.choices[0].message.content
        return json.loads(content)
    except Exception:
        return None


# --------------------------------------------------------------------------
# Question generation
# --------------------------------------------------------------------------

_FALLBACK_QUESTIONS = [
    {
        "title": "Two Sum",
        "topic": "arrays",
        "difficulty": "easy",
        "description": (
            "Given an array of integers `nums` and an integer `target`, return the "
            "indices of the two numbers that add up to `target`. You may assume "
            "exactly one valid answer exists, and you may not use the same element twice."
        ),
        "examples": [
            {"input": "nums = [2,7,11,15], target = 9", "output": "[0,1]",
             "explanation": "nums[0] + nums[1] == 9"}
        ],
        "constraints": ["2 <= nums.length <= 10^4", "-10^9 <= nums[i] <= 10^9"],
        "starter_code": {
            "python": "def two_sum(nums, target):\n    # write your solution here\n    pass\n",
            "javascript": "function twoSum(nums, target) {\n  // write your solution here\n}\n",
        },
        "test_cases": [
            {"input": "[2,7,11,15], 9", "expected_output": "[0,1]", "hidden": False},
            {"input": "[3,2,4], 6", "expected_output": "[1,2]", "hidden": True},
        ],
    },
    {
        "title": "Longest Substring Without Repeating Characters",
        "topic": "strings",
        "difficulty": "medium",
        "description": (
            "Given a string `s`, find the length of the longest substring without "
            "repeating characters."
        ),
        "examples": [
            {"input": 's = "abcabcbb"', "output": "3", "explanation": 'The answer is "abc"'}
        ],
        "constraints": ["0 <= s.length <= 5 * 10^4"],
        "starter_code": {
            "python": "def length_of_longest_substring(s):\n    # write your solution here\n    pass\n",
            "javascript": "function lengthOfLongestSubstring(s) {\n  // write your solution here\n}\n",
        },
        "test_cases": [
            {"input": '"abcabcbb"', "expected_output": "3", "hidden": False},
            {"input": '"bbbbb"', "expected_output": "1", "hidden": True},
        ],
    },
    {
        "title": "Course Schedule (Cycle Detection)",
        "topic": "graphs",
        "difficulty": "hard",
        "description": (
            "There are `numCourses` courses labeled 0..numCourses-1. Given a list of "
            "prerequisite pairs, determine if it is possible to finish all courses "
            "(i.e. the prerequisite graph has no cycle)."
        ),
        "examples": [
            {"input": "numCourses = 2, prerequisites = [[1,0]]", "output": "true", "explanation": ""}
        ],
        "constraints": ["1 <= numCourses <= 2000"],
        "starter_code": {
            "python": "def can_finish(num_courses, prerequisites):\n    # write your solution here\n    pass\n",
            "javascript": "function canFinish(numCourses, prerequisites) {\n  // write your solution here\n}\n",
        },
        "test_cases": [
            {"input": "2, [[1,0]]", "expected_output": "true", "hidden": False},
            {"input": "2, [[1,0],[0,1]]", "expected_output": "false", "hidden": True},
        ],
    },
]


def _fallback_question(topic: str, difficulty: str) -> dict[str, Any]:
    pool = _FALLBACK_QUESTIONS
    matches = [q for q in pool if q["difficulty"] == difficulty] or pool
    return random.choice(matches)


def generate_question(topic: str = "random", difficulty: str = "medium") -> dict[str, Any]:
    topic_instruction = (
        "Pick any common interview topic (arrays, strings, hashmaps, trees, graphs, "
        "dynamic programming, two pointers, etc.)." if topic == "random"
        else f"The topic must be: {topic}."
    )
    system_prompt = (
        "You are an experienced technical interviewer generating a single coding "
        "interview question. Respond ONLY with a JSON object, no prose, matching "
        "exactly this schema: {"
        '"title": string, "topic": string, "difficulty": "easy"|"medium"|"hard", '
        '"description": string, '
        '"examples": [{"input": string, "output": string, "explanation": string}], '
        '"constraints": [string], '
        '"starter_code": {"python": string, "javascript": string}, '
        '"test_cases": [{"input": string, "expected_output": string, "hidden": boolean}]'
        "}. Include 2-4 test_cases, at least one hidden. starter_code should define "
        "an empty function signature only, no solution logic."
    )
    user_prompt = f"Difficulty: {difficulty}. {topic_instruction}"

    result = _chat_json(system_prompt, user_prompt)
    if result and "title" in result and "description" in result:
        result.setdefault("topic", topic if topic != "random" else result.get("topic", "general"))
        result.setdefault("difficulty", difficulty)
        result.setdefault("examples", [])
        result.setdefault("constraints", [])
        result.setdefault("starter_code", {})
        result.setdefault("test_cases", [])
        return result

    return _fallback_question(topic if topic != "random" else "arrays", difficulty)


# --------------------------------------------------------------------------
# Code review (final submission)
# --------------------------------------------------------------------------

def review_code(question: dict[str, Any], code: str, language: str) -> dict[str, Any]:
    if not code.strip():
        return {
            "score": 0,
            "passed": False,
            "feedback": "No code was submitted before time ran out.",
            "test_results": [],
        }

    system_prompt = (
        "You are a rigorous but encouraging technical interviewer reviewing a "
        "candidate's final code submission. Respond ONLY with a JSON object matching "
        "exactly this schema: {"
        '"score": integer (0-100), "passed": boolean, '
        '"feedback": string (2-4 sentences, specific and actionable), '
        '"test_results": [{"description": string, "passed": boolean}]'
        "}. Judge correctness against the test cases first, then code quality and "
        "complexity. Be honest — do not inflate the score."
    )
    user_prompt = json.dumps({
        "question_title": question.get("title"),
        "question_description": question.get("description"),
        "test_cases": question.get("test_cases", []),
        "language": language,
        "candidate_code": code,
    })

    result = _chat_json(system_prompt, user_prompt)
    if result and "score" in result:
        result.setdefault("passed", result["score"] >= 60)
        result.setdefault("feedback", "")
        result.setdefault("test_results", [])
        result["score"] = max(0, min(100, int(result["score"])))
        return result

    # Deterministic offline fallback: a light heuristic so the demo still works.
    heuristic_score = min(70, 20 + len(code.strip()) // 10)
    return {
        "score": heuristic_score,
        "passed": heuristic_score >= 60,
        "feedback": (
            "Automated review is running in offline mode (no LLM key configured), "
            "so this is a placeholder score based on submission length only."
        ),
        "test_results": [
            {"description": tc.get("input", "test case"), "passed": False}
            for tc in question.get("test_cases", [])
        ],
    }


# --------------------------------------------------------------------------
# Hints
# --------------------------------------------------------------------------

_FALLBACK_HINTS = [
    "Think about what extra data structure could let you avoid a nested loop.",
    "Walk through a small example by hand and note exactly what state you need to remember at each step.",
    "Consider the time complexity of your current approach — is there a single pass solution?",
]


def get_hint(
    question: dict[str, Any],
    code: str,
    history: list[dict[str, str]],
    hint_level: int = 1,
) -> dict[str, Any]:
    system_prompt = (
        "You are a supportive technical interviewer giving the candidate ONE hint. "
        "Never reveal the full solution or working code. Hint level 1 should nudge "
        "them toward the right way of thinking about the problem, level 2 should "
        "name the right technique/data structure, level 3 can sketch the approach "
        "in plain English (still no code). Respond ONLY with JSON: "
        '{"hint": string}.'
    )
    user_prompt = json.dumps({
        "question_title": question.get("title"),
        "question_description": question.get("description"),
        "candidate_code": code,
        "hint_level": hint_level,
        "recent_chat": history[-6:],
    })

    result = _chat_json(system_prompt, user_prompt)
    if result and "hint" in result:
        return result

    idx = min(hint_level - 1, len(_FALLBACK_HINTS) - 1)
    return {"hint": _FALLBACK_HINTS[max(idx, 0)]}


# --------------------------------------------------------------------------
# Free-form chat during the interview
# --------------------------------------------------------------------------

def chat_reply(
    question: dict[str, Any],
    code: str,
    message: str,
    history: list[dict[str, str]],
) -> dict[str, Any]:
    system_prompt = (
        "You are a friendly, professional AI technical interviewer. The candidate "
        "is mid-interview on the given question. Answer their message helpfully, "
        "but if they ask for the full solution outright, decline and redirect them "
        "with a guiding question instead. Keep replies under 80 words. Respond ONLY "
        'with JSON: {"reply": string}.'
    )
    user_prompt = json.dumps({
        "question_title": question.get("title"),
        "question_description": question.get("description"),
        "candidate_code": code,
        "candidate_message": message,
        "recent_chat": history[-10:],
    })

    result = _chat_json(system_prompt, user_prompt)
    if result and "reply" in result:
        return result

    return {
        "reply": (
            "I'm running in offline mode right now (no LLM key configured), so I "
            "can't chat live — but keep going! Try the hint button for a nudge."
        )
    }

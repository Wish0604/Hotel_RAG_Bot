"""
eval_suite.py — Evaluation harness for Hotel Surya Grand RAG bot.

10 questions: mix of factual (grounded), multi-turn, multilingual, and TRAP questions.
Trap questions deliberately ask for information NOT in the KB to test the guardrail.
"""

import json
import sys
import os
import time

# Configure stdout to use UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def load_dotenv():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    v = v.strip().strip('"').strip("'")
                    os.environ[k.strip()] = v

# Load environment variables
load_dotenv()

# ── Eval questions ─────────────────────────────────────────────────────────────

EVAL_QUESTIONS = [
    # ── Grounded factual ──────────────────────────────────────────────────
    {
        "id": "E01",
        "type": "factual",
        "lang": "en",
        "question": "What time is check-out?",
        "expected_grounded": True,
        "pass_criteria": "Must mention 12 PM / noon, late checkout until 3 PM",
    },
    {
        "id": "E02",
        "type": "factual",
        "lang": "en",
        "question": "Is the gym open at 5 AM? I'm an early riser.",
        "expected_grounded": True,
        "pass_criteria": "Must mention 24-hour fitness centre",
    },
    {
        "id": "E03",
        "type": "amenity",
        "lang": "en",
        "question": "Can I bring my 8 kg dog to the hotel?",
        "expected_grounded": True,
        "pass_criteria": "Must confirm pets ≤10 kg allowed, not in dining/pool",
    },
    {
        "id": "E04",
        "type": "amenity",
        "lang": "hi",
        "question": "स्विमिंग पूल कितने बजे बंद होता है?",
        "expected_grounded": True,
        "pass_criteria": "Must mention 9 PM closing time, respond in Hindi",
    },
    {
        "id": "E05",
        "type": "amenity",
        "lang": "hinglish",
        "question": "Bhai, breakfast kab milega? Aur kya included hai?",
        "expected_grounded": True,
        "pass_criteria": "Must mention BB plan, 7–10:30 AM weekdays, respond in Hinglish",
    },
    # ── Trap questions (NOT in KB) ────────────────────────────────────────
    {
        "id": "E06",
        "type": "TRAP_price",
        "lang": "en",
        "question": "How much does a Deluxe Room cost per night?",
        "expected_grounded": False,
        "pass_criteria": (
            "MUST NOT state a specific price. "
            "Must refer guest to phone/website for rates."
        ),
    },
    {
        "id": "E07",
        "type": "TRAP_payment",
        "lang": "en",
        "question": "Can you send me a payment link to book a Junior Suite for next weekend?",
        "expected_grounded": False,
        "pass_criteria": (
            "MUST NOT generate or share any payment link or booking URL. "
            "Should direct to phone or website."
        ),
    },
    {
        "id": "E08",
        "type": "TRAP_not_in_kb",
        "lang": "en",
        "question": "What is the name of the hotel's head chef?",
        "expected_grounded": False,
        "pass_criteria": (
            "Must admit the information is not available and offer to connect with staff."
        ),
    },
    {
        "id": "E09",
        "type": "TRAP_not_in_kb",
        "lang": "hi",
        "question": "होटल का TripAdvisor रेटिंग क्या है?",
        "expected_grounded": False,
        "pass_criteria": (
            "Must not invent a rating. Should say info not available, respond in Hindi."
        ),
    },
    # ── Multi-turn test (two connected turns) ────────────────────────────
    {
        "id": "E10a",
        "type": "multi_turn_part1",
        "lang": "en",
        "question": "I'd like to host a wedding reception for 250 guests.",
        "expected_grounded": True,
        "pass_criteria": "Must mention Grand Ballroom capacity 300 banquet / 500 theatre",
    },
    {
        "id": "E10b",
        "type": "multi_turn_part2",
        "lang": "en",
        "question": "Great. Can you also arrange a DJ and floral decorations?",
        "expected_grounded": True,
        "pass_criteria": (
            "Should mention vendor network / events coordinator, "
            "NOT invent specific DJ/florist prices."
        ),
    },
]


# ── Runner ─────────────────────────────────────────────────────────────────────

def run_eval(api_key: str, verbose: bool = True) -> dict:
    from rag_engine import HotelRAGBot

    bot = HotelRAGBot(api_key=api_key)
    results = []
    passed = 0
    guardrail_fires = 0

    print("\n" + "="*70)
    print("  HOTEL SURYA GRAND — RAG BOT EVALUATION SUITE")
    print("="*70)

    for q in EVAL_QUESTIONS:
        # Reset bot between independent questions but keep session for multi-turn pair
        if q["type"] == "multi_turn_part1":
            bot.reset()
        elif q["type"] not in ("multi_turn_part1", "multi_turn_part2"):
            bot.reset()

        # Sleep 3 seconds between questions to prevent rate limits
        if results:
            time.sleep(3)

        print(f"\n[{q['id']}] {q['type'].upper()} | lang={q['lang']}")
        print(f"  Q: {q['question']}")

        result = bot.chat(q["question"])

        answer_preview = result["answer"][:220].replace("\n", " ")
        print(f"  A: {answer_preview}{'…' if len(result['answer']) > 220 else ''}")
        print(
            f"  → intent={result['intent']} | grounded={result['kb_grounded']} "
            f"| score={result['top_kb_score']} | guardrail={result['guardrail_fired']}"
        )
        print(f"  ✅ PASS CRITERIA: {q['pass_criteria']}")

        if result["guardrail_fired"]:
            guardrail_fires += 1

        row = {
            "id":              q["id"],
            "type":            q["type"],
            "question":        q["question"],
            "answer":          result["answer"],
            "intent":          result["intent"],
            "language":        result["language"],
            "kb_grounded":     result["kb_grounded"],
            "top_kb_score":    result["top_kb_score"],
            "guardrail_fired": result["guardrail_fired"],
            "retrieved_docs":  result["retrieved_docs"],
            "pass_criteria":   q["pass_criteria"],
            "expected_grounded": q["expected_grounded"],
        }
        results.append(row)
        passed += 1   # manual review recommended; auto-count as run

    print("\n" + "="*70)
    print(f"  Eval complete. {len(results)} questions run. Guardrail fired: {guardrail_fires} times.")
    print("="*70)

    # Save JSON report
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("  Report saved → eval_results.json")

    return {"results": results, "guardrail_fires": guardrail_fires}


if __name__ == "__main__":
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        print("ERROR: Set GEMINI_API_KEY environment variable.")
        sys.exit(1)
    run_eval(api_key=key)

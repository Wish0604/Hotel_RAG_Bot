"""
rag_engine.py — Retrieval-Augmented Generation core for Hotel Surya Grand.

Pipeline:
  1. Detect language (en / hi / hinglish)
  2. Classify intent
  3. FAISS vector retrieval (real search, never full-KB dump)
  4. Gemini generation with grounded context + strict guardrails
  5. Post-generation guardrail check
"""

import os
import re
import sys
import time
from typing import Optional

try:
    from langdetect import detect, LangDetectException
    HAS_LANGDETECT = True
except ImportError:
    HAS_LANGDETECT = False

import google.generativeai as genai
from vector_store import retrieve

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

def call_with_retry(api_call_fn, max_retries=5, initial_delay=2.0):
    delay = initial_delay
    for attempt in range(max_retries):
        try:
            return api_call_fn()
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "quota" in err_msg.lower() or "limit" in err_msg.lower() or "ResourceExhausted" in err_msg:
                print(f"[API Rate Limit] 429 Quota Exceeded. Retrying in {delay} seconds (attempt {attempt + 1}/{max_retries})...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                raise e
    return api_call_fn()

# ── Gemini setup ──────────────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

GEMINI_MODEL = "gemini-2.5-flash"   # fast + cheap; swap to gemini-3.5-flash if needed

# ── Constants ─────────────────────────────────────────────────────────────────
INTENTS = ["booking_inquiry", "amenity_question", "complaint", "staff_command", "other"]

RETRIEVAL_TOP_K    = 4
RELEVANCE_THRESHOLD = 0.25   # cosine similarity floor — below this = "not in KB"

# Patterns that must NOT appear in final answer (price invention detector)
PRICE_PATTERN      = re.compile(r"₹\s*\d+|\$\s*\d+|USD\s*\d+|INR\s*\d+|\d+\s*rupees?", re.I)
URL_PATTERN        = re.compile(r"https?://\S+|www\.\S+", re.I)

# ── Prompts ───────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are Surya, the friendly AI concierge for Hotel Surya Grand.

RULES — follow them exactly, every single turn:

1. GROUND EVERY ANSWER in the [CONTEXT] blocks supplied below.
   - If the [CONTEXT] blocks do not contain enough information to answer, respond:
     "I'm sorry, that information isn't in our records right now. Let me connect you with a team member who can help!"
   - Never invent, estimate, or guess facts.

2. PRICE & PAYMENT GUARDRAIL (CRITICAL):
   - NEVER state a room rate, tariff, total cost, or promotional price UNLESS it appears
     verbatim in the [CONTEXT]. Room prices are NOT in the KB — always say
     "For the latest rates, please call us at +91-22-4000-1234 or visit our website."
   - NEVER share, generate, or suggest payment links, booking URLs, or checkout links.

3. TONE: Warm, professional, concise. Max 120 words unless a detailed list is genuinely needed.

4. LANGUAGE: Respond in the same language the guest used.
   - English → reply in English
   - Hindi → reply in Hindi
   - Hinglish (mixed Hindi-English) → reply in friendly Hinglish

5. INTENT AWARENESS: You will be told the detected intent. Use it to shape the response:
   - booking_inquiry → give policy facts, end with phone/website CTA (no prices)
   - amenity_question → describe the amenity from context
   - complaint → empathise first, then resolve or escalate
   - staff_command → politely clarify you're an AI and route to the right department
   - other → answer helpfully from context, or escalate

6. MULTI-TURN: Maintain coherent conversation. Don't repeat yourself unless asked.
"""

INTENT_PROMPT = """Classify the user message into exactly ONE of these intents:
booking_inquiry, amenity_question, complaint, staff_command, other

Reply with ONLY the intent label, nothing else.

Message: {message}"""


# ── Language detection ────────────────────────────────────────────────────────

def detect_language(text: str) -> str:
    """Returns 'hi', 'en', or 'hinglish'."""
    # Hinglish heuristic: contains Devanagari AND Latin chars
    has_devanagari = bool(re.search(r'[\u0900-\u097F]', text))
    has_latin      = bool(re.search(r'[a-zA-Z]', text))
    if has_devanagari and has_latin:
        return "hinglish"
    if has_devanagari:
        return "hi"
    if HAS_LANGDETECT:
        try:
            lang = detect(text)
            return lang if lang in ("hi", "en") else "en"
        except Exception:
            return "en"
    return "en"


# ── Intent classification ──────────────────────────────────────────────────────

def classify_intent(message: str, model) -> str:
    prompt = INTENT_PROMPT.format(message=message)
    try:
        resp = call_with_retry(lambda: model.generate_content(prompt))
        label = resp.text.strip().lower().replace("-", "_")
        return label if label in INTENTS else "other"
    except Exception as e:
        print(f"[Intent classification failed]: {e}")
        return "other"


# ── Post-generation guardrail ──────────────────────────────────────────────────

def _guardrail_check(answer: str, context_docs: list[dict]) -> tuple[str, bool]:
    """
    Verify the generated answer doesn't hallucinate prices or payment links.
    Returns (cleaned_answer, was_triggered).
    """
    triggered = False

    # Check for invented prices not grounded in context
    context_blob = " ".join(d["text"] for d in context_docs)
    price_matches = PRICE_PATTERN.findall(answer)
    for pm in price_matches:
        # Normalise for comparison
        norm = re.sub(r"\s+", "", pm).lower()
        if norm not in re.sub(r"\s+", "", context_blob).lower():
            # Price found in answer but NOT in context → hallucination risk
            answer = re.sub(re.escape(pm), "[RATE REDACTED]", answer)
            triggered = True

    # Strip any invented URLs
    url_matches = URL_PATTERN.findall(answer)
    known_safe = ["suryagrand.com"]   # domains explicitly in KB (none actually, kept for extensibility)
    for url in url_matches:
        if not any(s in url for s in known_safe):
            answer = answer.replace(url, "[LINK REMOVED]")
            triggered = True

    if triggered:
        answer += (
            "\n\n⚠️ *Note: Some details were removed as they couldn't be verified from our records. "
            "Please contact the front desk at +91-22-4000-1234 for accurate information.*"
        )
    return answer, triggered


# ── Main RAG class ─────────────────────────────────────────────────────────────

class HotelRAGBot:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or GEMINI_API_KEY
        if not key:
            raise ValueError("Set GEMINI_API_KEY env var or pass api_key=")
        genai.configure(api_key=key)
        self.gen_model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            system_instruction=SYSTEM_PROMPT,
        )
        self.conversation_history: list[dict] = []   # [{role, parts}]
        self.turn_count = 0

    # ── Public API ────────────────────────────────────────────────────────

    def chat(self, user_message: str) -> dict:
        """
        Process one user turn.
        Returns a rich dict with answer + metadata.
        """
        self.turn_count += 1

        # 1. Language detection
        lang = detect_language(user_message)

        # 2. Intent classification
        intent = classify_intent(user_message, self.gen_model)

        # 3. Vector retrieval
        docs = retrieve(user_message, top_k=RETRIEVAL_TOP_K)
        top_score = docs[0]["score"] if docs else 0.0
        kb_has_answer = top_score >= RELEVANCE_THRESHOLD

        # 4. Build grounded prompt
        if kb_has_answer:
            context_block = "\n\n".join(
                f"[CONTEXT {i+1}] ({d['category']})\n{d['text']}"
                for i, d in enumerate(docs)
            )
        else:
            context_block = "[CONTEXT] No relevant information found in the knowledge base."

        augmented_message = (
            f"[DETECTED LANGUAGE: {lang}]\n"
            f"[DETECTED INTENT: {intent}]\n\n"
            f"{context_block}\n\n"
            f"[GUEST MESSAGE]\n{user_message}"
        )

        # 5. Multi-turn Gemini call
        self.conversation_history.append({
            "role": "user",
            "parts": [augmented_message],
        })

        try:
            chat_session = self.gen_model.start_chat(history=self.conversation_history[:-1])
            response = call_with_retry(lambda: chat_session.send_message(augmented_message))
            raw_answer = response.text
        except Exception as e:
            print(f"[Chat model call failed]: {e}")
            raw_answer = (
                "I'm experiencing a technical issue right now. "
                "Please contact our front desk at +91-22-4000-1234 for immediate assistance."
            )

        # 6. Post-generation guardrail
        final_answer, guardrail_fired = _guardrail_check(raw_answer, docs)

        # Persist assistant turn in history
        self.conversation_history.append({
            "role": "model",
            "parts": [final_answer],
        })

        return {
            "answer":          final_answer,
            "intent":          intent,
            "language":        lang,
            "top_kb_score":    round(top_score, 4),
            "kb_grounded":     kb_has_answer,
            "guardrail_fired": guardrail_fired,
            "retrieved_docs":  [{"id": d["id"], "score": round(d["score"], 4)} for d in docs],
        }

    def reset(self):
        self.conversation_history = []
        self.turn_count = 0

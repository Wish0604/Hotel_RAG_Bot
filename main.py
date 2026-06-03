"""
main.py — Run the Hotel RAG bot.

Usage:
  # Interactive chat
  python main.py chat

  # Run evaluation suite
  python main.py eval

  # Build / rebuild FAISS index only
  python main.py build-index
"""

import sys
import os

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


def cmd_build_index():
    from vector_store import build_index
    build_index(force=True)


def cmd_chat():
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        print("ERROR: Set GEMINI_API_KEY environment variable.")
        sys.exit(1)

    from rag_engine import HotelRAGBot
    bot = HotelRAGBot(api_key=key)

    print("\n🏨  Welcome to Hotel Surya Grand — AI Concierge")
    print("   Type 'quit' to exit | 'reset' to start a new conversation\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Thank you for staying with us! Goodbye. 🙏")
            break
        if user_input.lower() == "reset":
            bot.reset()
            print("[Conversation reset]\n")
            continue

        result = bot.chat(user_input)
        print(f"\nSurya: {result['answer']}")
        print(
            f"       [intent={result['intent']} | lang={result['language']} "
            f"| grounded={result['kb_grounded']} | score={result['top_kb_score']}]\n"
        )


def cmd_eval():
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        print("ERROR: Set GEMINI_API_KEY environment variable.")
        sys.exit(1)
    from eval_suite import run_eval
    run_eval(api_key=key)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "chat"

    if cmd == "build-index":
        cmd_build_index()
    elif cmd == "eval":
        cmd_eval()
    elif cmd == "chat":
        cmd_chat()
    else:
        print(f"Unknown command: {cmd}. Use: chat | eval | build-index")
        sys.exit(1)

"""
System Design Tutor - Interactive Interface
Query the fine-tuned model for system design guidance using LoRA-enhanced LLM
"""

import requests
import json
from typing import Optional, List, Dict
from pathlib import Path
from datetime import datetime


class SystemDesignTutor:
    def __init__(self, ollama_url: str = "http://localhost:11434",
                 model_name: str = "system-design-tutor",
                 fallback_model: str = "mistral"):
        """
        Initialize System Design Tutor
        
        Args:
            ollama_url: URL of Ollama instance
            model_name: Name of fine-tuned model
            fallback_model: Fallback model if fine-tuned model not available
        """
        self.ollama_url = ollama_url
        self.model_name = model_name
        self.fallback_model = fallback_model
        self.chat_history: List[Dict] = []
        self.session_file = Path("output") / f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def check_model_available(self, model_name: str) -> bool:
        """Check if model is available in Ollama"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            models = [m["name"] for m in response.json().get("models", [])]
            return any(model_name in m for m in models)
        except Exception as e:
            print(f"✗ Error checking models: {e}")
            return False

    def get_active_model(self) -> str:
        """Get the model to use, falling back if necessary"""
        if self.check_model_available(self.model_name):
            print(f"✓ Using fine-tuned model: {self.model_name}")
            return self.model_name
        elif self.check_model_available(self.fallback_model):
            print(f"⚠ Fine-tuned model not available, using: {self.fallback_model}")
            return self.fallback_model
        else:
            print(f"✗ Neither {self.model_name} nor {self.fallback_model} available")
            return None

    def query(self, question: str, system_prompt: Optional[str] = None,
             temperature: float = 0.7, max_tokens: int = 500) -> Optional[str]:
        """
        Query the tutor with a system design question
        
        Args:
            question: User's question
            system_prompt: Custom system prompt
            temperature: Model temperature (0-1)
            max_tokens: Maximum response length
        
        Returns:
            Model response or None if error
        """
        model = self.get_active_model()
        if not model:
            return None

        if system_prompt is None:
            system_prompt = """You are an expert System Design Tutor. Your role is to:
1. Explain system design concepts clearly and concisely
2. Provide real-world examples and case studies
3. Discuss trade-offs between different approaches
4. Recommend best practices and patterns
5. Identify common pitfalls and how to avoid them
6. Reference the knowledge from the provided blogs when relevant

Focus on practical, actionable advice that helps users understand and design scalable systems."""

        try:
            # Prepare the message
            full_prompt = f"{system_prompt}\n\nQuestion: {question}"
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": temperature,
                    "num_ctx": 4096,
                },
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                print(f"✗ Error: {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            print("✗ Request timeout - model is taking too long")
            return None
        except Exception as e:
            print(f"✗ Error querying model: {e}")
            return None

    def chat(self, user_message: str) -> Optional[str]:
        """
        Chat interface with conversation history
        
        Args:
            user_message: User's message
        
        Returns:
            Tutor's response
        """
        # Add user message to history
        self.chat_history.append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat()
        })

        # Build context from history
        context = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in self.chat_history[-5:]  # Last 5 messages for context
        ])

        response = self.query(context)

        if response:
            self.chat_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat()
            })
            return response
        else:
            return None

    def save_session(self):
        """Save chat session to file"""
        self.session_file.parent.mkdir(exist_ok=True)
        with open(self.session_file, 'w') as f:
            json.dump(self.chat_history, f, indent=2)
        print(f"✓ Session saved to: {self.session_file}")

    def load_session(self, session_file: str):
        """Load previous chat session"""
        session_path = Path(session_file)
        if session_path.exists():
            with open(session_path, 'r') as f:
                self.chat_history = json.load(f)
            print(f"✓ Loaded session from: {session_file}")
            return True
        else:
            print(f"✗ Session file not found: {session_file}")
            return False

    def interactive_session(self):
        """Run interactive tutor session"""
        print("\n" + "="*70)
        print("🎓 System Design Tutor - Interactive Session")
        print("="*70)
        print("Type your questions about system design.")
        print("Commands: 'save' to save session, 'quit' to exit\n")

        # Check if model is available
        model = self.get_active_model()
        if not model:
            print("✗ Please ensure Ollama is running and a model is available:")
            print("  ollama serve")
            print("  ollama pull mistral")
            return

        while True:
            try:
                user_input = input("\n🤔 You: ").strip()

                if not user_input:
                    continue

                if user_input.lower() == "quit":
                    print("\n👋 Saving session and exiting...")
                    self.save_session()
                    break

                if user_input.lower() == "save":
                    self.save_session()
                    continue

                if user_input.lower() == "clear":
                    self.chat_history = []
                    print("✓ Chat history cleared")
                    continue

                print("\n💭 Tutor is thinking...")
                response = self.chat(user_input)

                if response:
                    print(f"\n🧑‍🏫 Tutor:\n{response}")
                else:
                    print("\n✗ Failed to get response. Check if Ollama is running.")

            except KeyboardInterrupt:
                print("\n\n👋 Session interrupted. Saving...")
                self.save_session()
                break

    def bulk_query(self, questions_file: str) -> Dict[str, str]:
        """
        Query multiple questions from a file
        
        Args:
            questions_file: Path to file with questions (one per line)
        
        Returns:
            Dictionary of questions and responses
        """
        questions_path = Path(questions_file)
        if not questions_path.exists():
            print(f"✗ File not found: {questions_file}")
            return {}

        results = {}
        with open(questions_path, 'r') as f:
            questions = [line.strip() for line in f if line.strip()]

        print(f"Processing {len(questions)} questions...")
        for i, question in enumerate(questions, 1):
            print(f"[{i}/{len(questions)}] {question[:50]}...")
            response = self.query(question)
            results[question] = response or "Error: No response"

        return results

    def save_bulk_results(self, results: Dict[str, str], output_file: str = None):
        """Save bulk query results"""
        if output_file is None:
            output_file = Path("output") / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        Path(output_file).parent.mkdir(exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"✓ Results saved to: {output_file}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="System Design Tutor")
    parser.add_argument("--model", default="system-design-tutor", help="Model name to use")
    parser.add_argument("--fallback", default="mistral", help="Fallback model")
    parser.add_argument("--interactive", action="store_true", help="Run interactive session")
    parser.add_argument("--query", type=str, help="Query a single question")
    parser.add_argument("--bulk", type=str, help="Process questions from file")
    parser.add_argument("--load-session", type=str, help="Load previous session")
    
    args = parser.parse_args()
    
    tutor = SystemDesignTutor(model_name=args.model, fallback_model=args.fallback)
    
    if args.load_session:
        if tutor.load_session(args.load_session):
            print("\n📋 Previous messages:")
            for msg in tutor.chat_history[-3:]:
                print(f"{msg['role'].upper()}: {msg['content'][:100]}...")
        args.interactive = True
    
    if args.query:
        response = tutor.query(args.query)
        if response:
            print(f"\n🧑‍🏫 Response:\n{response}")
    elif args.bulk:
        results = tutor.bulk_query(args.bulk)
        tutor.save_bulk_results(results)
    else:
        args.interactive = True
    
    if args.interactive:
        tutor.interactive_session()


if __name__ == "__main__":
    main()

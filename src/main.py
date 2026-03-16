#!/usr/bin/env python3
"""
MiniAgent CLI - Command line interface for MiniAgent

Usage:
    python -m src.main                 # Start interactive mode (creates default session)
    python -m src.main --new           # Create new session and start
    python -m src.main --list          # List all sessions
    python -m src.main --session SID   # Switch to existing session
    python -m src.main --delete SID    # Delete a session
    python -m src.main --clear         # Clear current session conversation
"""

import argparse
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.sessionManager import SessionManager
from core.loop import AgentLoop
from client.client import OllamaClient, OpenAiClient
from tools import ToolRegistry
from dotenv import load_dotenv


def create_client(tools: ToolRegistry, memory: list = None):
    """Create an LLM client based on available configuration."""
    if memory is None:
        memory = []

    # Try to load from ~/.miniagent/.env first
    miniagent_env = Path.home() / ".miniagent" / ".env"
    if miniagent_env.exists():
        load_dotenv(dotenv_path=miniagent_env)
    else:
        load_dotenv()

    # Try OpenAI first (if API key available)
    api_key = os.getenv("API_KEY")
    if api_key:
        base_url = os.getenv("API_URL", "https://api.openai.com/v1")
        model = os.getenv("MODEL", "gpt-4")
        return OpenAiClient(
            memory=memory,
            tools=tools,
            model=model,
            base_url=base_url,
            api_key=api_key
        )

    # Fallback to Ollama
    try:
        from ollama import Client
        model = os.getenv("OLLAMA_MODEL", "qwen3:8b")
        return OllamaClient(memory=memory, tools=tools, model=model)
    except Exception as e:
        print(f"Ollama client not available: {e}")

    raise RuntimeError("No LLM client available. Configure Ollama or OpenAI.")


def interactive_mode(session_manager: SessionManager, session_id: str = None):
    """Run interactive mode with a session."""
    # Get or create session
    if session_id:
        session_manager.switch_session(session_id)
    else:
        # Try to use most recent session or create new one
        sessions = session_manager.list_all_sessions()
        if sessions:
            session_id = sessions[0]["session_id"]
            session_manager.switch_session(session_id)
            print(f"Resuming session: {session_id}")
        else:
            session_id = session_manager.create_session(description="Interactive session")
            print(f"Created new session: {session_id}")

    session = session_manager.get_session()
    working_dir = session.get("working_dir", os.getcwd())

    # Load conversation history
    conversation_history = session.get("conversation_history", [])

    # Create client with session history
    tools = ToolRegistry()
    memory = []

    # Add system prompt
    from prompts.systemPrompt import SYSTEM_PROMPT_TEMPLATE
    from string import Template
    tools_desc = tools.get_definitions()
    system_prompt = Template(SYSTEM_PROMPT_TEMPLATE).substitute(
        tools=tools_desc,
        user_platform=platform.system(),
        working_dir=working_dir
    )
    memory.append({"role": "system", "content": system_prompt})

    # Load conversation history
    for msg in conversation_history:
        memory.append({"role": msg["role"], "content": msg["content"]})

    # Create client
    client = create_client(tools, memory)
    client.set_working_dir(working_dir)

    # Create agent loop
    agent = AgentLoop(client, tools)

    print(f"\n--- MiniAgent (session: {session_id}) ---")
    print(f"Working directory: {working_dir}")
    print("Type 'exit' or 'quit' to end session, 'clear' to clear conversation\n")

    while True:
        try:
            user_input = input("\n> ")
            if user_input.lower() in ["exit", "quit"]:
                break
            if user_input.lower() == "clear":
                client._clear_session_memory()
                session_manager.clear_conversation()
                print("Conversation cleared.")
                continue
            if user_input.lower() == "pwd":
                print(f"Working dir: {working_dir}")
                continue
            if user_input.lower() == "tools":
                print("Available tools:")
                for t in tools.get_definitions():
                    print("  {}{}{}: {}{}{}".format(
                    '\033[96m', t['function']['name'], '\033[0m',
                    '\033[93m', t['function']['description'], '\033[0m'))              
                continue
            if user_input.lower() == "sessions":
                list_sessions(session_manager)
                continue
            # Process through agent loop
            print("\n--- Agent response ---")
            agent.process(user_input)

            # Save conversation to session
            # Get the messages added after system prompt
            for msg in memory[1:]:  # Skip system prompt
                session_manager.add_message(msg["role"], msg["content"])

            # Auto-update session description with last user message
            for msg in reversed(memory):
                if msg.get("role") == "user":
                    desc = msg.get("content", "")[:100]  # Limit to 100 chars
                    if desc:
                        session_manager.update_session(description=desc)
                    break

            # Update working directory if changed
            if client.working_dir != working_dir:
                session_manager.update_session(working_dir=client.working_dir)
                working_dir = client.working_dir

        except KeyboardInterrupt:
            print("\nInterrupted. Use 'exit' to quit properly.")
            break
        except Exception as e:
            print(f"Error: {e}")

    print(f"\nSession saved: {session_id}")


def list_sessions(session_manager: SessionManager):
    """List all sessions."""
    sessions = session_manager.list_all_sessions()
    if not sessions:
        print("No sessions found.")
        return

    print("\nSessions:")
    print("-" * 60)
    for s in sessions:
        print(f"  {s['session_id']}")
        print(f"    Description: {s['description'] or '(none)'}")
        print(f"    Messages: {s['message_count']}")
        print(f"    Created: {s['created_at']}")
        print(f"    Updated: {s['updated_at']}")
        print()


def delete_session(session_manager: SessionManager, session_id: str):
    """Delete a session."""
    try:
        session_manager.delete_session(session_id)
        print(f"Deleted session: {session_id}")
    except ValueError as e:
        print(f"Error: {e}")


def create_new_session(session_manager: SessionManager, description: str = ""):
    """Create a new session and return its ID."""
    session_id = session_manager.create_session(description=description)
    print(f"Created session: {session_id}")
    return session_id


def clear_session(session_manager: SessionManager):
    """Clear current session conversation."""
    session_manager.clear_conversation()
    print("Conversation cleared.")


import platform


def main():
    parser = argparse.ArgumentParser(description="MiniAgent CLI")
    parser.add_argument("--new", "-n", action="store_true",
                        help="Create new session and start")
    parser.add_argument("--list", "-l", action="store_true",
                        help="List all sessions")
    parser.add_argument("--session", "-s", type=str,
                        help="Use specified session")
    parser.add_argument("--delete", "-d", type=str,
                        help="Delete specified session")
    parser.add_argument("--clear", "-c", action="store_true",
                        help="Clear current session conversation")
    parser.add_argument("--desc", type=str, default="",
                        help="Session description (with --new)")

    args = parser.parse_args()

    session_manager = SessionManager()

    # Handle commands that don't need interactive mode
    if args.list:
        list_sessions(session_manager)
        return

    if args.delete:
        delete_session(session_manager, args.delete)
        return

    if args.clear:
        # Need a session to clear
        sessions = session_manager.list_all_sessions()
        if sessions:
            session_manager.switch_session(sessions[0]["session_id"])
            clear_session(session_manager)
        else:
            print("No session to clear.")
        return

    # Interactive mode
    session_id = None

    if args.session:
        # Switch to specified session
        try:
            session_manager.switch_session(args.session)
            session_id = args.session
        except ValueError as e:
            print(f"Error: {e}")
            return
    elif args.new:
        # Create new session
        session_id = create_new_session(session_manager, args.desc)

    interactive_mode(session_manager, session_id)


if __name__ == "__main__":
    main()

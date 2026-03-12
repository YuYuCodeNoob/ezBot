"""
Session Management with Persistence

Session storage structure (~/.miniagent/sessions/):
    sessions/
        session_id.json    # Each session is a JSON file
"""

import os
import json
from pathlib import Path
from datetime import datetime


class SessionManager:
    def __init__(self, base_dir: str = None):
        """
        Initialize SessionManager with persistent storage.

        Args:
            base_dir: Base directory for session storage. Defaults to ~/.miniagent/sessions/
        """
        if base_dir is None:
            self.base_dir = Path.home() / ".miniagent" / "sessions"
        else:
            self.base_dir = Path(base_dir)

        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.current_session_id = None
        self._sessions_cache = {}  # In-memory cache for quick access

    def _get_session_path(self, session_id: str) -> Path:
        """Get the file path for a session."""
        return self.base_dir / f"{session_id}.json"

    def _load_session(self, session_id: str) -> dict:
        """Load session from disk."""
        session_path = self._get_session_path(session_id)
        if session_path.exists():
            with open(session_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def _save_session(self, session_id: str, session_data: dict):
        """Save session to disk."""
        session_path = self._get_session_path(session_id)
        with open(session_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)
        self._sessions_cache[session_id] = session_data

    def create_session(self, session_id: str = None, description: str = "", working_dir: str = None):
        """
        Create a new session.

        Args:
            session_id: Optional session ID. If None, generates a timestamp-based ID.
            description: Optional description for the session.
            working_dir: Working directory. Defaults to current working directory.

        Returns:
            The session_id of the created session.
        """
        if session_id is None:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        session_path = self._get_session_path(session_id)
        if session_path.exists():
            raise ValueError(f"Session '{session_id}' already exists.")

        if working_dir is None:
            working_dir = os.getcwd()

        session_data = {
            "session_id": session_id,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "conversation_history": [],
            "tool_usage": [],
            "working_dir": working_dir
        }

        self._save_session(session_id, session_data)
        self.current_session_id = session_id
        return session_id

    def get_session(self, session_id: str = None) -> dict:
        """
        Get session data.

        Args:
            session_id: Session ID. If None, returns current session.

        Returns:
            Session data dict or None if not found.
        """
        target_id = session_id or self.current_session_id
        if target_id is None:
            return None

        # Try cache first
        if target_id in self._sessions_cache:
            return self._sessions_cache[target_id]

        # Load from disk
        session_data = self._load_session(target_id)
        if session_data:
            self._sessions_cache[target_id] = session_data
        return session_data

    def switch_session(self, session_id: str):
        """
        Switch to an existing session.

        Args:
            session_id: The session to switch to.

        Returns:
            The session data.
        """
        session_data = self.get_session(session_id)
        if session_data is None:
            raise ValueError(f"Session '{session_id}' does not exist.")
        self.current_session_id = session_id
        return session_data

    def list_all_sessions(self) -> list:
        """
        List all existing sessions.

        Returns:
            List of session info dicts.
        """
        sessions = []
        for session_file in self.base_dir.glob("*.json"):
            session_id = session_file.stem
            session_data = self.get_session(session_id)
            if session_data:
                sessions.append({
                    "session_id": session_id,
                    "description": session_data.get("description", ""),
                    "created_at": session_data.get("created_at", ""),
                    "updated_at": session_data.get("updated_at", ""),
                    "message_count": len(session_data.get("conversation_history", []))
                })
        # Sort by updated_at descending
        sessions.sort(key=lambda x: x["updated_at"], reverse=True)
        return sessions

    def delete_session(self, session_id: str):
        """
        Delete a session.

        Args:
            session_id: The session to delete.
        """
        session_path = self._get_session_path(session_id)
        if not session_path.exists():
            raise ValueError(f"Session '{session_id}' does not exist.")

        session_path.unlink()
        if session_id in self._sessions_cache:
            del self._sessions_cache[session_id]

        if self.current_session_id == session_id:
            self.current_session_id = None

    def update_session(self, session_id: str = None, **kwargs):
        """
        Update session data.

        Args:
            session_id: Session ID. If None, updates current session.
            **kwargs: Fields to update.
        """
        target_id = session_id or self.current_session_id
        if target_id is None:
            raise ValueError("No session specified.")

        session_data = self.get_session(target_id)
        if session_data is None:
            raise ValueError(f"Session '{target_id}' does not exist.")

        # Update fields
        for key, value in kwargs.items():
            if key in session_data:
                session_data[key] = value

        session_data["updated_at"] = datetime.now().isoformat()
        self._save_session(target_id, session_data)

    def add_message(self, role: str, content: str, session_id: str = None):
        """
        Add a message to conversation history.

        Args:
            role: 'user' or 'assistant'
            content: Message content
            session_id: Session ID. If None, uses current session.
        """
        target_id = session_id or self.current_session_id
        if target_id is None:
            raise ValueError("No active session.")

        session_data = self.get_session(target_id)
        if session_data is None:
            raise ValueError(f"Session '{target_id}' does not exist.")

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        session_data["conversation_history"].append(message)
        session_data["updated_at"] = datetime.now().isoformat()
        self._save_session(target_id, session_data)

    def get_conversation_history(self, session_id: str = None) -> list:
        """Get conversation history for a session."""
        session_data = self.get_session(session_id)
        if session_data is None:
            return []
        return session_data.get("conversation_history", [])

    def clear_conversation(self, session_id: str = None):
        """Clear conversation history for a session."""
        self.update_session(session_id, conversation_history=[])

from typing import Optional, Dict, Any

class SessionManager:
    def __init__(self):
        self.sessions: Dict[int, Dict[str, Any]] = {}
    
    def get_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        return self.sessions.get(user_id)
    
    def create_session(self, user_id: int, mode: str, step: int = 0, data: dict = None) -> Dict[str, Any]:
        session = {
            "mode": mode,
            "step": step,
            "data": data or {}
        }
        self.sessions[user_id] = session
        return session
    
    def update_session(self, user_id: int, step: int = None, data: dict = None):
        if user_id not in self.sessions:
            return None
        
        if step is not None:
            self.sessions[user_id]["step"] = step
        
        if data is not None:
            self.sessions[user_id]["data"].update(data)
        
        return self.sessions[user_id]
    
    def clear_session(self, user_id: int):
        if user_id in self.sessions:
            del self.sessions[user_id]
    
    def get_mode(self, user_id: int) -> Optional[str]:
        session = self.get_session(user_id)
        return session.get("mode") if session else None
    
    def get_step(self, user_id: int) -> int:
        session = self.get_session(user_id)
        return session.get("step", 0) if session else 0
    
    def get_data(self, user_id: int, key: str = None):
        session = self.get_session(user_id)
        if not session:
            return None
        
        data = session.get("data", {})
        if key:
            return data.get(key)
        return data
    
    def set_data(self, user_id: int, key: str, value: Any):
        if user_id not in self.sessions:
            return
        
        if "data" not in self.sessions[user_id]:
            self.sessions[user_id]["data"] = {}
        
        self.sessions[user_id]["data"][key] = value

sessions = SessionManager()

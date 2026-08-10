import os
import re
from typing import Dict, Any, List, Optional
from core.agent_bus import AgentBus
from memory.sqlite_db import SQLiteMemoryDB

class AgentRuntime:
    """
    Core Runtime Engine for Commodore 64 Hermes Agents.
    Responsible for:
    - Loading agent configurations and system prompts.
    - Handling contextual prompts.
    - Storing/retrieving multi-turn conversational state in SQLite.
    - Routing messages via AgentBus.
    """
    def __init__(self, db_path: str = "memory/session_memory.db"):
        self.db_path = db_path
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.bus = AgentBus(db_path)
        self.db = SQLiteMemoryDB(db_path)
        self.load_agents()

    def parse_yaml_manually(self, file_content: str) -> Dict[str, Any]:
        """A robust, standard regex-based YAML parser to avoid PyYAML dependency."""
        data = {"capabilities": []}
        in_capabilities = False
        for line in file_content.splitlines():
            line_str = line.strip()
            if not line_str or line_str.startswith("#"):
                continue

            # Parse capabilities list
            if line_str.startswith("capabilities:"):
                in_capabilities = True
                continue

            if in_capabilities:
                if ":" in line_str and not line_str.startswith("-"):
                    in_capabilities = False
                elif line_str.startswith("-"):
                    capability = line_str.replace("-", "").strip().strip('"').strip("'")
                    data["capabilities"].append(capability)
                    continue

            if ":" in line_str:
                parts = line_str.split(":", 1)
                key = parts[0].strip().strip('"').strip("'")
                val = parts[1].strip().strip('"').strip("'")
                data[key] = val
        return data

    def load_agents(self):
        """Loads all agents dynamically from agents/ subdirectories."""
        agents_dir = "agents"
        if not os.path.exists(agents_dir):
            return

        for item in os.listdir(agents_dir):
            agent_path = os.path.join(agents_dir, item)
            if not os.path.isdir(agent_path):
                continue

            yaml_path = os.path.join(agent_path, "agent.yaml")
            prompt_path = os.path.join(agent_path, "system_prompt.md")

            if os.path.exists(yaml_path) and os.path.exists(prompt_path):
                try:
                    with open(yaml_path, "r", encoding="utf-8") as f:
                        meta = self.parse_yaml_manually(f.read())
                    with open(prompt_path, "r", encoding="utf-8") as f:
                        prompt = f.read()

                    self.agents[item] = {
                        "meta": meta,
                        "system_prompt": prompt,
                    }
                    # Register default message handler on bus for this agent
                    self.bus.register_agent(item, self.make_handler(item))
                except Exception as e:
                    print(f"Error loading agent {item}: {e}")

    def make_handler(self, agent_name: str):
        """Creates a message handler callback for the bus."""
        def handler(msg: Dict[str, Any]):
            # Dynamic routing/processing of message
            pass
        return handler

    def execute_prompt(self, agent_name: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Renders system prompt with context variables replaced dynamically."""
        if agent_name not in self.agents:
            raise ValueError(f"Agent {agent_name} not found.")

        prompt = self.agents[agent_name]["system_prompt"]
        if context:
            for k, v in context.items():
                prompt = prompt.replace(f"{{{k}}}", str(v))
        return prompt

    def get_conversation_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Retrieves structured multi-turn conversation from short-term memory."""
        raw_msgs = self.db.get_messages(session_id)
        return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in raw_msgs]

    def add_message(self, session_id: str, sender: str, message: str):
        """Saves a message to short-term session memory."""
        self.db.add_message(session_id, sender, message)

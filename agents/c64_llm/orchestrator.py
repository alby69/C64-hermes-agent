import os
from typing import Dict, Any, List
from memory.sqlite_db import SQLiteMemoryDB
from workflows.closed_loop import ClosedLoopWorkflow
from mcp.kb_server import C64KBServer

class C64Orchestrator:
    """
    Project Orchestrator & Cognitive Brain (C64-LLM)
    Responsible for receiving high-level user tasks, detecting intent,
    managing conversation state using SQLite memory, delegating to specialized
    agents/workflows, and guiding the closed-loop compile-test-debug loop.
    """
    def __init__(self, db_path: str = "memory/session_memory.db"):
        self.db = SQLiteMemoryDB(db_path)
        self.kb_server = C64KBServer()
        self.closed_loop = ClosedLoopWorkflow()

    def detect_intent(self, prompt: str) -> str:
        """Parses user intent from prompt keywords."""
        prompt_lower = prompt.lower()
        if any(kw in prompt_lower for kw in ["tutorial", "chapter", "capitolo", "lesson", "esercizio"]):
            return "tutorial"
        elif any(kw in prompt_lower for kw in ["debug", "error", "infinite loop", "crash", "fix", "corrige"]):
            return "debug"
        elif any(kw in prompt_lower for kw in ["compile", "assemble", "build", "asm", "acme", "kickass"]):
            return "assembly"
        elif any(kw in prompt_lower for kw in ["basic", "c64py", "transpile"]):
            return "basic"
        else:
            return "general"

    def route_and_execute(self, user_prompt: str, session_id: str = "default_session") -> dict:
        """
        Routes the user's prompt based on detected intent, executes necessary operations,
        tracks conversational multi-turn context, and records history in SQLite database.
        """
        # Save user message to short-term memory
        self.db.add_message(session_id, "user", user_prompt)

        intent = self.detect_intent(user_prompt)
        result = {
            "status": "success",
            "intent": intent,
            "response": "",
            "delegation": None
        }

        if intent == "tutorial":
            # Delegate to Tutorial Server / Agent
            result["delegation"] = "tutorial"
            result["response"] = f"Routing request to Tutorial Agent. Context session '{session_id}' updated."
            # Simulating loading tutorial chapter/exercise
            self.db.log_execution(session_id, "delegate_tutorial", "success", "Tutorial agent assigned.")

        elif intent == "debug" or intent == "assembly":
            # Coordinate closed-loop compile-test-debug workflow
            result["delegation"] = "closed_loop"
            self.db.log_execution(session_id, "delegate_closed_loop", "success", "Closed-loop workflow triggered.")

            # Extract basic params for closed loop execution
            lang = "Assembly" if intent == "assembly" else "BASIC"
            loop_res = self.closed_loop.execute_closed_loop(user_prompt, language=lang)

            result["response"] = f"Closed Loop execution completed. Outcome status: {loop_res.get('status')}."
            result["details"] = loop_res

        elif intent == "basic":
            # Delegate to C64PY compiler / basic expert
            result["delegation"] = "basic_expert"
            result["response"] = f"Routing BASIC/C64PY task to Basic Expert Agent."
            self.db.log_execution(session_id, "delegate_basic", "success", "Basic Expert agent assigned.")

        else:
            # Query KB as part of generic assistance
            result["delegation"] = "kb"
            search_res = self.kb_server.call_tool("search", {"query": user_prompt})
            results_found = search_res.get("results", [])

            if results_found:
                snippet = results_found[0].get("payload", {}).get("content", "")
                result["response"] = f"Here is what I found in the knowledge base:\n{snippet}"
            else:
                result["response"] = "I parsed your request, but found no direct references. Let me know if you want to compile BASIC or Assembly code!"

            self.db.log_execution(session_id, "delegate_kb", "success", "General query executed via RAG.")

        # Save assistant message to short-term memory
        self.db.add_message(session_id, "assistant", result["response"])

        return result

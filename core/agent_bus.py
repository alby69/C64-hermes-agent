import asyncio
import logging
from typing import Dict, Any, Callable, List
from memory.sqlite_db import SQLiteMemoryDB

class AgentBus:
    """
    Message bus to route asynchronous messages between agents.
    Format standard: {from, to, action, payload, context}
    """
    def __init__(self, db_path: str = "memory/session_memory.db"):
        self.queue = asyncio.Queue()
        self.handlers: Dict[str, Callable] = {}
        self.db = SQLiteMemoryDB(db_path)
        self.history: List[Dict[str, Any]] = []

    def register_agent(self, agent_name: str, handler: Callable):
        """Registers a message handler for a specific agent."""
        self.handlers[agent_name] = handler

    async def publish(self, sender: str, receiver: str, action: str, payload: Dict[str, Any], context: Dict[str, Any] = None):
        """Publishes a message to the bus queue."""
        msg = {
            "from": sender,
            "to": receiver,
            "action": action,
            "payload": payload,
            "context": context or {}
        }
        await self.queue.put(msg)
        self.history.append(msg)

        # Log decision/message transition in SQLite database
        log_detail = f"Action: {action}, Payload: {payload}, Context: {context}"
        self.db.log_execution(
            task_id=context.get("session_id", "global_session") if context else "global_session",
            step_name=f"bus_{sender}_to_{receiver}",
            status="success",
            details=log_detail
        )

    async def run(self):
        """Continually processes messages in the queue and routes them."""
        while True:
            try:
                msg = await self.queue.get()
                receiver = msg["to"]
                if receiver in self.handlers:
                    handler = self.handlers[receiver]
                    if asyncio.iscoroutinefunction(handler):
                        await handler(msg)
                    else:
                        handler(msg)
                self.queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Error processing message in AgentBus: {e}")

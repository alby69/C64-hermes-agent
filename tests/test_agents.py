import unittest
import os
import asyncio
from core.agent_bus import AgentBus
from core.agent_runtime import AgentRuntime
from mcp.mcp_server import MCPServerRouter
from agents.c64_llm.orchestrator import C64Orchestrator
from rag.qdrant_client import QdrantClient

class TestC64HermesCoreAndAgents(unittest.TestCase):

    def setUp(self):
        self.db_path = "memory/test_agents_session.db"
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except Exception:
                pass

    def tearDown(self):
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except Exception:
                pass

    def test_agent_runtime_loading_and_prompts(self):
        runtime = AgentRuntime(db_path=self.db_path)
        # Verify default agents got loaded dynamically
        self.assertTrue(len(runtime.agents) > 0)
        self.assertIn("c64_llm", runtime.agents)
        self.assertIn("compiler", runtime.agents)

        # Test context variable replacement
        prompt = runtime.execute_prompt("c64_llm", {"session_id": "test-session-123"})
        self.assertIn("Project Orchestrator", prompt)

        # Test conversation message management
        runtime.add_message("test_session_id", "user", "Create a sprite")
        history = runtime.get_conversation_history("test_session_id")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[0]["content"], "Create a sprite")

    def test_agent_bus_async_messaging(self):
        bus = AgentBus(db_path=self.db_path)
        messages_received = []

        async def mock_handler(msg):
            messages_received.append(msg)

        bus.register_agent("mock_agent", mock_handler)

        async def run_test():
            await bus.publish(
                sender="sender_agent",
                receiver="mock_agent",
                action="compile",
                payload={"code": "lda #$01"},
                context={"session_id": "session_abc"}
            )
            # Run one processing turn of the queue
            msg = await bus.queue.get()
            receiver = msg["to"]
            handler = bus.handlers[receiver]
            await handler(msg)
            bus.queue.task_done()

        asyncio.run(run_test())

        self.assertEqual(len(messages_received), 1)
        self.assertEqual(messages_received[0]["from"], "sender_agent")
        self.assertEqual(messages_received[0]["action"], "compile")
        self.assertEqual(messages_received[0]["payload"]["code"], "lda #$01")

        # Confirm message transaction was logged in SQLite execution logs
        logs = bus.db.get_messages("session_abc")
        # Since log_execution inserts into execution_logs, let's verify via DB connection
        cursor = bus.db.conn.cursor()
        cursor.execute("SELECT step_name, status, details FROM execution_logs WHERE task_id = 'session_abc'")
        logs = cursor.fetchall()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0][0], "bus_sender_agent_to_mock_agent")
        self.assertEqual(logs[0][1], "success")

    def test_mcp_gateway_auto_discovery_and_health(self):
        router = MCPServerRouter()
        # Ensure static servers and dynamic discovery mapped baseline tools
        tools = router.get_mcp_tools_list()
        self.assertTrue(len(tools) > 0)

        # Test programmatic custom server registration
        class DummyServer:
            def get_tools(self):
                return [{"name": "dummy_tool", "description": "A dummy tool", "parameters": {"type": "object"}}]
            def call_tool(self, name, params):
                return {"status": "dummy_success"}
            def health_check(self):
                return {"status": "healthy", "details": "Dummy is functional"}

        router.register_server("dummy_key", DummyServer())
        updated_tools = router.get_mcp_tools_list()
        tool_names = [t["name"] for t in updated_tools]
        self.assertIn("dummy_tool", tool_names)

        # Test execution of custom registered tool
        res = router.execute_tool("dummy_tool", {})
        self.assertEqual(res["status"], "dummy_success")

        # Test Gateway Health Check across all sub-servers
        health_report = router.run_health_checks()
        self.assertIn("dummy_key", health_report)
        self.assertEqual(health_report["dummy_key"]["status"], "healthy")
        self.assertEqual(health_report["dummy_key"]["details"], "Dummy is functional")

    def test_c64_orchestrator_intent_routing(self):
        orchestrator = C64Orchestrator(db_path=self.db_path)

        # Test intent detection logic
        self.assertEqual(orchestrator.detect_intent("How do I do chapter 2 of the tutorial?"), "tutorial")
        self.assertEqual(orchestrator.detect_intent("Fix this infinite loop error in assembly"), "debug")
        self.assertEqual(orchestrator.detect_intent("Compile this assembly routine: lda #$01"), "assembly")
        self.assertEqual(orchestrator.detect_intent("Transpile this python print statement"), "basic")
        self.assertEqual(orchestrator.detect_intent("Tell me about C64 registers"), "general")

        # Test multi-turn routing and execution
        res_tutorial = orchestrator.route_and_execute("Give me capitolo 14", session_id="session_1")
        self.assertEqual(res_tutorial["status"], "success")
        self.assertEqual(res_tutorial["intent"], "tutorial")
        self.assertEqual(res_tutorial["delegation"], "tutorial")

        # Test basic intent delegation
        res_basic = orchestrator.route_and_execute("transpile print('hello')", session_id="session_1")
        self.assertEqual(res_basic["status"], "success")
        self.assertEqual(res_basic["intent"], "basic")
        self.assertEqual(res_basic["delegation"], "basic_expert")

        # Verify messages are tracked in conversation history
        history = orchestrator.db.get_messages("session_1")
        self.assertTrue(len(history) >= 4)  # 2 user turns + 2 assistant turns

    def test_qdrant_client_sentence_transformers(self):
        store_path = "memory/test_qdrant_embeddings_store.json"
        if os.path.exists(store_path):
            os.remove(store_path)

        client = QdrantClient(store_path=store_path)
        client.create_collection("test_embeds")

        # Ingest points with content payload. Since content is present, vectors should be generated.
        points = [
            {"id": 101, "payload": {"content": "VIC-II register $D020 controls border color.", "topic": "VIC-II"}},
            {"id": 102, "payload": {"content": "SID register $D400 controls sound frequency.", "topic": "SID"}}
        ]
        client.upsert_points("test_embeds", points)

        # Verify vectors were automatically generated and stored
        collection = client.collections["test_embeds"]
        self.assertEqual(len(collection), 2)
        self.assertTrue("vector" in collection[0])
        self.assertEqual(len(collection[0]["vector"]), 384) # size of all-MiniLM-L6-v2 embeddings

        # Search using query text. This should generate query embedding and compute cosine similarities
        results = client.search(
            collection_name="test_embeds",
            query_vector=None,
            query_text="sound and SID filters",
            limit=1
        )
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], 102) # SID topic is closer to the query text

        # Search with a threshold that matches nothing
        results_threshold = client.search(
            collection_name="test_embeds",
            query_vector=None,
            query_text="sound and SID filters",
            limit=5,
            score_threshold=0.99
        )
        self.assertEqual(len(results_threshold), 0)

        # Cleanup
        if os.path.exists(store_path):
            os.remove(store_path)

if __name__ == '__main__':
    unittest.main()

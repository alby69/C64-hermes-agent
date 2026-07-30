import unittest
import os
import re
from mcp.c64_llm_server import C64LLMServer
from mcp.pyc64_compiler_server import PYC64CompilerServer
from mcp.vice_emulator_server import VICEEmulatorServer
from mcp.debugger_server import C64DebuggerServer
from mcp.visual_debugger_server import VisualDebuggerServer
from mcp.kb_server import C64KBServer
from mcp.scrapy_server import C64ScrapyServer
from mcp.disk_code_server import DiskCodeServer
from mcp.tutorial_server import C64TutorialServer
from mcp.geckos_server import GeckosServer

from skills.generate_basic import skill as generate_basic_skill
from skills.explain_opcode import skill as explain_opcode_skill
from skills.optimize_6502 import skill as optimize_6502_skill
from skills.create_sprite import skill as create_sprite_skill
from skills.build_irq import skill as build_irq_skill

from rag.qdrant_client import QdrantClient
from memory.sqlite_db import SQLiteMemoryDB
from workflows.closed_loop import ClosedLoopWorkflow

class TestC64HermesPlatform(unittest.TestCase):

    def parse_yaml_manually(self, file_content):
        """
        A simple regex-based YAML parser for key-value and capabilities arrays
        to avoid external dependencies like PyYAML.
        """
        data = {"capabilities": []}
        in_capabilities = False
        for line in file_content.splitlines():
            line_str = line.strip()
            if not line_str or line_str.startswith("#"):
                continue

            # Check capabilities list
            if line_str.startswith("capabilities:"):
                in_capabilities = True
                continue

            if in_capabilities:
                # If we hit another root level key-value, stop capabilities parsing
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

    def test_agent_configurations_exist(self):
        agents_dir = "agents"
        expected_agents = [
            "c64_llm", "compiler", "debugger", "kb", "scraper",
            "disk_code", "emulator", "visual_debugger", "tutorial", "geckos"
        ]
        for agent in expected_agents:
            yaml_path = os.path.join(agents_dir, agent, "agent.yaml")
            prompt_path = os.path.join(agents_dir, agent, "system_prompt.md")
            self.assertTrue(os.path.exists(yaml_path), f"Missing {yaml_path}")
            self.assertTrue(os.path.exists(prompt_path), f"Missing {prompt_path}")

            with open(yaml_path, 'r', encoding='utf-8') as f:
                content = f.read()
                data = self.parse_yaml_manually(content)
                self.assertEqual(data["name"], agent)
                self.assertTrue(len(data["capabilities"]) > 0, f"No capabilities parsed for {agent}")

    def test_mcp_servers_registration_and_tools(self):
        servers = [
            C64LLMServer(),
            PYC64CompilerServer(),
            VICEEmulatorServer(),
            C64DebuggerServer(),
            VisualDebuggerServer(),
            C64KBServer(),
            C64ScrapyServer(),
            DiskCodeServer(),
            C64TutorialServer(),
            GeckosServer()
        ]
        for server in servers:
            tools = server.get_tools()
            self.assertTrue(len(tools) > 0)
            for tool in tools:
                self.assertIn("name", tool)
                self.assertIn("description", tool)
                self.assertIn("parameters", tool)

    def test_skills_functionality(self):
        # Generate basic
        res_basic = generate_basic_skill.run("PRINT \"TEST\"")
        self.assertEqual(res_basic["status"], "success")
        self.assertIn("10 PRINT \"TEST\"", res_basic["code"])

        # Explain Opcode
        res_opcode = explain_opcode_skill.run("LDA")
        self.assertEqual(res_opcode["status"], "success")
        self.assertEqual(res_opcode["opcode"], "LDA")

        # Optimize 6502
        res_opt = optimize_6502_skill.run("LDA #$10\nLDA #$20")
        self.assertEqual(res_opt["status"], "success")
        self.assertIn("LDA #$20", res_opt["optimized_code"])

        # Create Sprite
        res_sprite = create_sprite_skill.run(pattern_type="box")
        self.assertEqual(res_sprite["status"], "success")
        self.assertEqual(len(res_sprite["sprite_bytes"]), 64)

        # Build IRQ
        res_irq = build_irq_skill.run(raster_line=120)
        self.assertEqual(res_irq["status"], "success")
        self.assertIn("irq_handler", res_irq["assembly_code"])

    def test_rag_and_memory_stubs(self):
        # Qdrant Client
        q_client = QdrantClient()
        q_client.create_collection("reference_docs")
        q_client.upsert_points("reference_docs", [
            {"id": 1, "payload": {"topic": "VIC-II", "address": "$D020"}}
        ])
        results = q_client.search("reference_docs", [], limit=1, query_filter={"topic": "VIC-II"})
        self.assertEqual(len(results), 1)

        # SQLite Memory DB
        db_path = "memory/test_session.db"
        if os.path.exists(db_path):
            os.remove(db_path)

        db = SQLiteMemoryDB(db_path)
        db.add_message("session_1", "user", "Crea uno sprite")
        messages = db.get_messages("session_1")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0][0], "user")

        db.log_execution("task_1", "generation", "success", "Code compiled")
        db.close()

        if os.path.exists(db_path):
            os.remove(db_path)

    def test_closed_loop_workflow(self):
        workflow = ClosedLoopWorkflow()
        result = workflow.execute_closed_loop("draw rectangle", "Assembly")
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["execution_verified"])

if __name__ == '__main__':
    unittest.main()

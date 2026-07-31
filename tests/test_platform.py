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

    def test_c64_kb_rag_and_search(self):
        kb = C64KBServer()

        # Test Sync tool (scans, parses and indexes all reference manuals)
        sync_res = kb.call_tool("sync", {})
        self.assertEqual(sync_res["status"], "success")
        self.assertTrue(sync_res["synced"])
        self.assertGreater(sync_res["indexed_files_count"], 0)

        # Test Search tool for Border Color ($D020)
        search_res = kb.call_tool("search", {"query": "$D020"})
        self.assertEqual(search_res["status"], "success")
        self.assertGreater(len(search_res["results"]), 0)

        # Verify that we match the VIC-II registers or Border Color topic
        found_match = False
        for r in search_res["results"]:
            payload = r.get("payload", {})
            if "$D020" in payload.get("registers", []) or "d020" in payload.get("content", "").lower():
                found_match = True
                break
        self.assertTrue(found_match, "RAG search failed to match Border Color register info")

        # Test Graph relationships
        graph_res = kb.call_tool("get_graph", {"topic": "vicii"})
        self.assertEqual(graph_res["status"], "success")
        self.assertGreater(len(graph_res["nodes"]), 0)

    def test_closed_loop_workflow(self):
        workflow = ClosedLoopWorkflow()
        result = workflow.execute_closed_loop("draw rectangle", "Assembly")
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["execution_verified"])

    def test_mcp_compiler_error_parsing(self):
        compiler = PYC64CompilerServer()
        # Invalid assembly to trigger ACME parse errors
        err_code = "* = $c000\nINVALID_OPCODE #$01"
        res = compiler.call_tool("assemble_6502", {"assembly_code": err_code, "output_path": "temp_err.prg"})
        self.assertEqual(res["status"], "error")
        self.assertTrue(len(res["errors"]) > 0 or "Compilation failed." in res["message"])

    def test_kickassembler_compilation(self):
        compiler = PYC64CompilerServer()
        code = "* = $c000\nlda #$02\nrts"
        res = compiler.call_tool("assemble_6502", {
            "assembly_code": code,
            "assembler": "kickass",
            "output_path": "temp_kick_test.prg"
        })
        self.assertEqual(res["status"], "success")
        self.assertTrue(res["size"] > 0)
        if os.path.exists("temp_kick_test.prg"):
            os.remove("temp_kick_test.prg")

    def test_kickassembler_error_parsing(self):
        compiler = PYC64CompilerServer()
        err_code = "* = $c000\nINVALID_OPCODE #$01"
        res = compiler.call_tool("assemble_6502", {
            "assembly_code": err_code,
            "assembler": "kickass",
            "output_path": "temp_kick_err.prg"
        })
        self.assertEqual(res["status"], "error")
        self.assertTrue(len(res["errors"]) > 0)
        self.assertEqual(res["errors"][0]["severity"], "Error")

    def test_emulator_and_debugger_memory_apis(self):
        emulator = VICEEmulatorServer()
        debugger = C64DebuggerServer()

        # Launch headless VICE
        launch_res = emulator.call_tool("launch", {"headless": True})
        self.assertEqual(launch_res["status"], "success")

        try:
            # Test Poke and Peek
            poke_res = emulator.call_tool("poke", {"address": 0xc000, "value": 0xa9})
            self.assertEqual(poke_res["status"], "success")
            self.assertEqual(poke_res["value"], 0xa9)

            peek_res = emulator.call_tool("peek", {"address": 0xc000})
            self.assertEqual(peek_res["status"], "success")
            self.assertEqual(peek_res["value"], 0xa9)

            # Test Screen Memory Dump
            screen_res = emulator.call_tool("dump_screen_memory", {})
            self.assertEqual(screen_res["status"], "success")
            self.assertEqual(len(screen_res["bytes"]), 1000)

            # Test VIC registers dump
            vic_res = emulator.call_tool("inspect_vic_registers", {})
            self.assertEqual(vic_res["status"], "success")
            self.assertEqual(len(vic_res["registers"]), 47)

            # Test Sprite Inspection
            sprite_res = emulator.call_tool("inspect_sprite", {"sprite_index": 0})
            self.assertEqual(sprite_res["status"], "success")
            self.assertEqual(sprite_res["sprite_index"], 0)
            self.assertEqual(len(sprite_res["sprite_bytes"]), 64)

            # Test Debugger attach, step and registers read
            attach_res = debugger.call_tool("attach", {})
            self.assertEqual(attach_res["status"], "success")

            step_res = debugger.call_tool("step", {})
            self.assertEqual(step_res["status"], "success")

            reg_res = debugger.call_tool("read_registers", {})
            self.assertEqual(reg_res["status"], "success")
            self.assertIn("PC", reg_res["registers"])

            # Test Trace execution
            trace_res = debugger.call_tool("trace_execution", {"steps": 3})
            self.assertEqual(trace_res["status"], "success")
            self.assertEqual(len(trace_res["trace"]), 3)

            # Test Infinite Loop Detection
            loop_trace = ["c000", "c001", "c000", "c001", "c000", "c001"]
            loop_res = debugger.call_tool("detect_infinite_loop", {"trace": loop_trace})
            self.assertEqual(loop_res["status"], "success")
            self.assertTrue(loop_res["infinite_loop_detected"])
            self.assertEqual(loop_res["pattern"], ["c000", "c001"])

            # Test Registers semantic explanation
            exp_res = debugger.call_tool("explain_registers", {"registers": {"PC": "c000", "A": "a9", "X": "00", "Y": "00", "SP": "f3"}})
            self.assertEqual(exp_res["status"], "success")
            self.assertIn("Program Counter", exp_res["explanation"])

            # Test Crash analyzer
            crash_res = debugger.call_tool("crash_analyze", {})
            self.assertEqual(crash_res["status"], "success")
            self.assertIn("crash_detected", crash_res)

            # Test Auto-fix
            fix_res = debugger.call_tool("auto_fix", {
                "crash_report": "CPU JAM (crash) detected.",
                "source_code": "LDA #$01"
            })
            self.assertEqual(fix_res["status"], "success")
            self.assertIn("rts", fix_res["patched_code"].lower())

        finally:
            # Terminate emulator properly by quitting/getting screenshot
            emulator.call_tool("screenshot", {"output_path": "/tmp/test_clean.png"})

    def test_mcp_stdio_server_handshake(self):
        import io
        import sys
        import json
        from mcp.mcp_server import run_stdio_server

        # Craft mock requests
        init_req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "clientInfo": {"name": "test-client", "version": "1.0"}
            }
        }
        list_req = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        call_req = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "generate_code",
                "arguments": {
                    "language": "BASIC",
                    "task": "print hello"
                }
            }
        }

        # Combine as lines
        mock_input = f"{json.dumps(init_req)}\n{json.dumps(list_req)}\n{json.dumps(call_req)}\n"

        # Mock stdin and stdout
        orig_stdin = sys.stdin
        orig_stdout = sys.stdout
        try:
            sys.stdin = io.StringIO(mock_input)
            sys.stdout = io.StringIO()

            run_stdio_server()

            output = sys.stdout.getvalue()
        finally:
            sys.stdin = orig_stdin
            sys.stdout = orig_stdout

        # Parse output lines
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)

        # 1. Parse initialize response
        res_init = json.loads(lines[0])
        self.assertEqual(res_init["id"], 1)
        self.assertEqual(res_init["result"]["protocolVersion"], "2024-11-05")

        # 2. Parse tools/list response
        res_list = json.loads(lines[1])
        self.assertEqual(res_list["id"], 2)
        tools = res_list["result"]["tools"]
        self.assertTrue(len(tools) > 0)
        # Check that we have prefixed tools as well
        tool_names = [t["name"] for t in tools]
        self.assertIn("geckos_build", tool_names)
        self.assertIn("debugger_step", tool_names)
        self.assertIn("generate_code", tool_names)

        # 3. Parse tools/call response
        res_call = json.loads(lines[2])
        self.assertEqual(res_call["id"], 3)
        content_text = res_call["result"]["content"][0]["text"]
        content_data = json.loads(content_text)
        self.assertEqual(content_data["status"], "success")
        self.assertIn("HELLO C64", content_data["code"])

if __name__ == '__main__':
    unittest.main()

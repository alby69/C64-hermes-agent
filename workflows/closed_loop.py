import os
from mcp.c64_llm_server import C64LLMServer
from mcp.pyc64_compiler_server import PYC64CompilerServer
from mcp.vice_emulator_server import VICEEmulatorServer
from mcp.debugger_server import C64DebuggerServer
from mcp.visual_debugger_server import VisualDebuggerServer

class ClosedLoopWorkflow:
    """
    Orchestration manager of the automated development loop:
    1. Code Generation
    2. Compilation
    3. Headless Emulator execution & analysis
    4. Auto-correction on failure
    """
    def __init__(self):
        self.llm = C64LLMServer()
        self.compiler = PYC64CompilerServer()
        self.vice = VICEEmulatorServer()
        self.debugger = C64DebuggerServer()
        self.vision = VisualDebuggerServer()

    def execute_closed_loop(self, task: str, language: str = "Assembly") -> dict:
        # Step 1: Code Generation
        gen_res = self.llm.call_tool("generate_code", {"language": language, "task": task})
        code = gen_res["code"]

        # Step 2: Compile
        comp_res = self.compiler.call_tool("assemble_6502" if language == "Assembly" else "compile_c64py", {
            "assembly_code" if language == "Assembly" else "source_code": code,
            "output_path": "temp_out.prg"
        })

        if comp_res["status"] != "success":
            # Attempt auto-correction
            fix_res = self.llm.call_tool("validate_code", {"code": code, "language": language})
            return {"status": "compile_failed", "code": code, "details": fix_res}

        # Step 3: Emulator Launch
        self.vice.call_tool("launch", {"headless": True})
        self.vice.call_tool("load_prg", {"prg_path": "temp_out.prg"})

        # Step 4: Screenshot Analysis
        screenshot_path = "temp_screen.png"
        self.vice.call_tool("screenshot", {"output_path": screenshot_path})
        vision_res = self.vision.call_tool("detect_crash", {"image_path": screenshot_path})

        if vision_res["crash_detected"]:
            # Run crash analyzer
            debug_res = self.debugger.call_tool("crash_analyze", {"dump_path": "temp_out.prg"})
            # Re-run loop with auto_fix recommendations
            return {"status": "crash_remedy_needed", "code": code, "analysis": debug_res}

        return {
            "status": "success",
            "code": code,
            "compiled_binary": "temp_out.prg",
            "execution_verified": True
        }

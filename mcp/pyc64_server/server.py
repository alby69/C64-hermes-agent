from tools.pyc64.core.compiler import C64PYCompiler

class PYC64Server:
    """
    MCP Server for PYC64 Python-to-6502 toolchain compiler.
    Exposes high-level compilation tool wrappers to Hermes Agent.
    """
    def __init__(self):
        self.name = "pyc64_server"
        self.compiler = C64PYCompiler()

    def get_tools(self):
        return [
            {
                "name": "compile_python",
                "description": "Compiles Python-like C64PY source string to Commodore 64 .prg binary.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source_code": {"type": "string"},
                        "output_path": {"type": "string"}
                    },
                    "required": ["source_code"]
                }
            },
            {
                "name": "transpile_python",
                "description": "Transpiles Python-like C64PY source code to raw MOS 6502 Assembly.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source_code": {"type": "string"}
                    },
                    "required": ["source_code"]
                }
            }
        ]

    def call_tool(self, name: str, params: dict) -> dict:
        source_code = params.get("source_code", "")
        if name == "compile_python":
            output_path = params.get("output_path", "out_py.prg")
            return self.compiler.compile(source_code, output_path)
        elif name == "transpile_python":
            asm = self.compiler.transpile(source_code)
            return {"status": "success", "assembly_code": asm}
        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

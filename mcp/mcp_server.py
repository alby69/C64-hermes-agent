import sys
import json
import traceback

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
from mcp.pyc64_server.server import PYC64Server

def log_error(msg):
    sys.stderr.write(f"[MCP ERROR] {msg}\n")
    sys.stderr.flush()

def log_info(msg):
    sys.stderr.write(f"[MCP INFO] {msg}\n")
    sys.stderr.flush()

class MCPServerRouter:
    def __init__(self):
        # Instantiate all 10 specialized C64 sub-servers
        self.servers = {
            "c64_llm": C64LLMServer(),
            "pyc64_compiler": PYC64CompilerServer(),
            "vice_emulator": VICEEmulatorServer(),
            "c64_debugger": C64DebuggerServer(),
            "visual_debugger": VisualDebuggerServer(),
            "c64_kb": C64KBServer(),
            "c64_scrapy": C64ScrapyServer(),
            "disk_code": DiskCodeServer(),
            "c64_tutorial": C64TutorialServer(),
            "geckos": GeckosServer(),
            "pyc64_server": PYC64Server()
        }
        self.tools_registry = {}
        self._register_all_tools()

    def _register_all_tools(self):
        for server_key, server in self.servers.items():
            for tool in server.get_tools():
                orig_name = tool["name"]
                mapped_name = orig_name

                # Conflict resolution and prefix routing logic
                if server_key == "geckos":
                    # Prefix geckos tools
                    mapped_name = f"geckos_{orig_name}"
                elif server_key == "c64_debugger":
                    # Rename overlapping tools in debugger
                    if orig_name in ["set_breakpoint", "step", "run", "continue"]:
                        mapped_name = f"debugger_{orig_name}"

                # Register the mapping
                self.tools_registry[mapped_name] = {
                    "server_key": server_key,
                    "original_name": orig_name,
                    "description": tool.get("description", ""),
                    "parameters": tool.get("parameters", {"type": "object", "properties": {}})
                }

    def get_mcp_tools_list(self):
        mcp_tools = []
        for mapped_name, info in self.tools_registry.items():
            # Convert "parameters" to "inputSchema" to be strictly compliant with the MCP spec
            mcp_tools.append({
                "name": mapped_name,
                "description": info["description"],
                "inputSchema": info["parameters"]
            })
        return mcp_tools

    def execute_tool(self, name, arguments):
        if name not in self.tools_registry:
            raise ValueError(f"Tool '{name}' not found in registry.")

        info = self.tools_registry[name]
        server = self.servers[info["server_key"]]
        orig_name = info["original_name"]

        log_info(f"Routing tool call: {name} -> {info['server_key']}.{orig_name}")
        result = server.call_tool(orig_name, arguments or {})
        return result

def run_stdio_server():
    log_info("Starting C64 Hermes Standard Stdio MCP Server...")
    router = MCPServerRouter()

    # Enable line-buffered reading from stdin
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            line_str = line.strip()
            if not line_str:
                continue

            request = json.loads(line_str)
            if not isinstance(request, dict):
                continue

            # Standard JSON-RPC fields
            req_id = request.get("id")
            method = request.get("method")
            params = request.get("params", {})

            # Handle notifications (which have no ID)
            is_notification = "id" not in request

            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "c64-hermes-platform",
                            "version": "1.0.0"
                        }
                    }
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            elif method == "notifications/initialized":
                # Notification doesn't expect a response
                log_info("Client completed initialization handshake.")
                continue

            elif method == "tools/list":
                tools_list = router.get_mcp_tools_list()
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": tools_list
                    }
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})

                try:
                    tool_result = router.execute_tool(tool_name, arguments)
                    # Standard MCP format requires returning content as a list of text/image resources
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(tool_result)
                                }
                            ]
                        }
                    }
                except Exception as ex:
                    log_error(f"Error executing tool {tool_name}: {traceback.format_exc()}")
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps({"status": "error", "message": str(ex)})
                                }
                            ],
                            "isError": True
                        }
                    }

                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            elif method == "ping":
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {}
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            else:
                if not is_notification:
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}"
                        }
                    }
                    sys.stdout.write(json.dumps(response) + "\n")
                    sys.stdout.flush()

        except Exception as e:
            log_error(f"Unhandled loop exception: {traceback.format_exc()}")

if __name__ == "__main__":
    run_stdio_server()

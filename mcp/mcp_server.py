import sys
import json
import traceback
import os
import importlib
import time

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
    """
    Unified dynamic MCP Gateway/Router.
    Responsible for:
    - Dynamic registry & auto-discovery of specialized C64 sub-servers.
    - Health checking registered servers.
    - Routing tool calls with error handling & robust retry mechanisms.
    """
    def __init__(self):
        self.servers = {}
        self.tools_registry = {}
        self.load_static_servers()
        self.discover_dynamic_servers()
        self._register_all_tools()

    def load_static_servers(self):
        """Pre-loads known base servers statically to guarantee baseline functionality."""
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

    def discover_dynamic_servers(self):
        """Automatically discovers any additional specialized servers in the mcp/ folder."""
        mcp_dir = os.path.dirname(os.path.abspath(__file__))
        if not os.path.exists(mcp_dir):
            return

        for filename in os.listdir(mcp_dir):
            if filename.endswith("_server.py") and filename != "mcp_server.py":
                module_name = filename[:-3]
                server_key = module_name.replace("_server", "")
                if server_key not in self.servers:
                    try:
                        # Dynamically import and find the class
                        module = importlib.import_module(f"mcp.{module_name}")
                        for attr_name in dir(module):
                            if attr_name.lower() == server_key.replace("_", "") + "server" or attr_name.lower().endswith("server"):
                                cls = getattr(module, attr_name)
                                if isinstance(cls, type):
                                    # Instantiate and register
                                    instance = cls()
                                    self.servers[server_key] = instance
                                    log_info(f"Dynamically discovered and registered server: {server_key} ({attr_name})")
                                    break
                    except Exception as e:
                        log_error(f"Failed to dynamically load sub-server from {filename}: {e}")

    def register_server(self, server_key: str, server_instance):
        """Allows programmatically registering external custom servers."""
        self.servers[server_key] = server_instance
        self._register_all_tools()

    def _register_all_tools(self):
        self.tools_registry.clear()
        for server_key, server in self.servers.items():
            if not hasattr(server, "get_tools"):
                continue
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

                # Register/overwrite mapping
                self.tools_registry[mapped_name] = {
                    "server_key": server_key,
                    "original_name": orig_name,
                    "description": tool.get("description", ""),
                    "parameters": tool.get("parameters", {"type": "object", "properties": {}})
                }

    def get_mcp_tools_list(self):
        mcp_tools = []
        for mapped_name, info in self.tools_registry.items():
            mcp_tools.append({
                "name": mapped_name,
                "description": info["description"],
                "inputSchema": info["parameters"]
            })
        return mcp_tools

    def run_health_checks(self) -> dict:
        """Runs health checks across all registered sub-servers."""
        report = {}
        for server_key, server in self.servers.items():
            status = "healthy"
            details = "Server active"

            # Custom health check method if implemented
            if hasattr(server, "health_check"):
                try:
                    res = server.health_check()
                    if isinstance(res, dict):
                        status = res.get("status", "healthy")
                        details = res.get("details", details)
                except Exception as e:
                    status = "unhealthy"
                    details = str(e)

            report[server_key] = {
                "status": status,
                "details": details,
                "tools_count": len([t for t in self.tools_registry.values() if t["server_key"] == server_key])
            }
        return report

    def execute_tool(self, name, arguments, retries: int = 3, delay: float = 0.5):
        if name not in self.tools_registry:
            raise ValueError(f"Tool '{name}' not found in registry.")

        info = self.tools_registry[name]
        server = self.servers[info["server_key"]]
        orig_name = info["original_name"]

        log_info(f"Routing tool call: {name} -> {info['server_key']}.{orig_name}")

        last_exception = None
        for attempt in range(retries):
            try:
                result = server.call_tool(orig_name, arguments or {})
                return result
            except Exception as e:
                last_exception = e
                log_error(f"Attempt {attempt+1}/{retries} failed for tool {name}: {e}")
                if attempt < retries - 1:
                    time.sleep(delay)

        # If we reach here, all retries failed
        raise last_exception or RuntimeError(f"Tool {name} failed execution after {retries} retries.")

def run_stdio_server():
    log_info("Starting C64 Hermes Standard Stdio MCP Server (Gateway Edition)...")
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

            req_id = request.get("id")
            method = request.get("method")
            params = request.get("params", {})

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
                            "name": "c64-hermes-platform-gateway",
                            "version": "1.1.0"
                        }
                    }
                }
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            elif method == "notifications/initialized":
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

                # Check for meta gateway-level actions (e.g., gateway_health)
                if tool_name == "gateway_health":
                    health_report = router.run_health_checks()
                    response = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps({"status": "success", "health_report": health_report})
                                }
                            ]
                        }
                    }
                else:
                    try:
                        tool_result = router.execute_tool(tool_name, arguments)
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

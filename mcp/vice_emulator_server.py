import json
import subprocess
import os
import socket
import time

class VICEEmulatorServer:
    def __init__(self):
        self.name = "vice_emulator"
        self.process = None
        self.monitor_port = 6510
        self.screenshot_path = "/tmp/c64_screenshot.png"

    def get_tools(self):
        return [
            {
                "name": "launch",
                "description": "Launches the VICE emulator instance.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "headless": {"type": "boolean"},
                        "prg_path": {"type": "string"},
                        "options": {"type": "array", "items": {"type": "string"}},
                        "screenshot_path": {"type": "string"}
                    }
                }
            },
            {
                "name": "load_prg",
                "description": "Loads and runs a PRG binary in the emulator.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "prg_path": {"type": "string"},
                        "screenshot_path": {"type": "string"}
                    },
                    "required": ["prg_path"]
                }
            },
            {
                "name": "load_d64",
                "description": "Loads a virtual D64 disk image.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "d64_path": {"type": "string"}
                    },
                    "required": ["d64_path"]
                }
            },
            {
                "name": "reset",
                "description": "Triggers emulator soft or hard reset.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "send_keys",
                "description": "Injects character/key strokes into the Commodore.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keys": {"type": "string"}
                    },
                    "required": ["keys"]
                }
            },
            {
                "name": "screenshot",
                "description": "Grabs current video layout and dumps screenshot file (terminates emulator to trigger save).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "output_path": {"type": "string"}
                    },
                    "required": ["output_path"]
                }
            },
            {
                "name": "get_state",
                "description": "Extracts registers and execution statistics from emulator.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "get_memory",
                "description": "Inspects raw C64 RAM range.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "start": {"type": "integer"},
                        "end": {"type": "integer"}
                    },
                    "required": ["start", "end"]
                }
            },
            {
                "name": "get_registers",
                "description": "Inspects CPU registry flags.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]

    def _send_monitor_command(self, command, wait_time=0.5, read_response=True):
        """Sends a text command to the VICE remote monitor port over TCP."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2.0)
            s.connect(("127.0.0.1", self.monitor_port))
            time.sleep(0.1)

            # Flush initial buffer if any
            if read_response:
                try:
                    s.recv(1024)
                except socket.timeout:
                    pass

            s.sendall(command.encode("utf-8") + b"\n")
            time.sleep(wait_time)

            response = ""
            if read_response:
                try:
                    response = s.recv(4096).decode("utf-8", errors="ignore")
                except socket.timeout:
                    pass
            s.close()
            return response
        except Exception as e:
            return f"Error connecting to monitor: {str(e)}"

    def _kill_all_vice(self):
        try:
            # Try killing processes owned by the current user first
            subprocess.run(["killall", "-9", "x64sc", "Xvfb"], capture_output=True)
            time.sleep(0.2)
        except Exception:
            pass
        try:
            # Fallback to sudo if needed
            subprocess.run(["sudo", "killall", "-9", "x64sc", "Xvfb"], capture_output=True)
            time.sleep(0.3)
        except Exception:
            pass

    def call_tool(self, name, params):
        if name == "launch":
            headless = params.get("headless", True)
            prg_path = params.get("prg_path")
            screenshot_path = params.get("screenshot_path") or self.screenshot_path
            options = params.get("options", [])

            self._kill_all_vice()

            # Base cmd
            cmd = []
            if headless:
                cmd += ["xvfb-run", "-a"]

            cmd += ["x64sc"]
            cmd += ["-remotemonitor", "-remotemonitoraddress", "127.0.0.1:6510", "+binarymonitor"]

            # Exitscreenshot configuration
            cmd += ["-exitscreenshot", screenshot_path]
            self.screenshot_path = screenshot_path

            # Autostart configuration
            if prg_path:
                if not os.path.exists(prg_path):
                    return {"status": "error", "message": f"PRG path does not exist: {prg_path}"}
                cmd += ["-autostart", prg_path]

            # Append other custom options
            if options:
                cmd += options

            try:
                # Start background process
                self.process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                # Wait for the server to start and bind
                time.sleep(3.5 if prg_path else 1.5)
                return {"status": "success", "message": "VICE launched successfully.", "pid": self.process.pid}
            except Exception as e:
                return {"status": "error", "message": f"Failed to launch VICE: {str(e)}"}

        elif name == "load_prg":
            prg_path = params.get("prg_path")
            screenshot_path = params.get("screenshot_path") or self.screenshot_path
            return self.call_tool("launch", {"headless": True, "prg_path": prg_path, "screenshot_path": screenshot_path})

        elif name == "load_d64":
            d64_path = params.get("d64_path")
            if not os.path.exists(d64_path):
                return {"status": "error", "message": f"D64 path does not exist: {d64_path}"}
            # Autostart the disk image
            return self.call_tool("launch", {"headless": True, "prg_path": d64_path})

        elif name == "reset":
            resp = self._send_monitor_command("reset")
            return {"status": "success", "response": resp}

        elif name == "send_keys":
            keys = params.get("keys", "")
            # Inject key strokes into keyboard buffer
            resp = self._send_monitor_command(f'keybuf "{keys}"')
            return {"status": "success", "response": resp}

        elif name == "screenshot":
            output_path = params.get("output_path") or self.screenshot_path
            # To ensure screenshot is saved, we quit the emulator which triggers the -exitscreenshot saving
            # Copy file to output_path if it differs after quit
            self._send_monitor_command("quit", wait_time=0.5, read_response=False)
            time.sleep(1.0)

            if os.path.exists(self.screenshot_path):
                if self.screenshot_path != output_path:
                    try:
                        import shutil
                        shutil.copy(self.screenshot_path, output_path)
                    except Exception as e:
                        return {"status": "error", "message": f"Failed to copy screenshot: {e}"}
                return {"status": "success", "output_path": output_path, "size": os.path.getsize(output_path)}
            else:
                return {"status": "error", "message": "Screenshot file was not generated on emulator exit."}

        elif name == "get_state":
            resp = self._send_monitor_command("r")
            return {"status": "success", "state": "running" if "ADDR" in resp else "unknown", "raw_response": resp}

        elif name == "get_memory":
            start = params.get("start", 0)
            end = params.get("end", 255)
            # Monitor command: m <start> <end>
            resp = self._send_monitor_command(f"m {start:04x} {end:04x}")
            return {"status": "success", "raw_response": resp}

        elif name == "get_registers":
            resp = self._send_monitor_command("r")
            registers = {}
            if "ADDR" in resp:
                # Parse registers from line
                lines = resp.splitlines()
                for line in lines:
                    if line.startswith(".;") or line.startswith(">"):
                        parts = line.strip().split()
                        if len(parts) >= 5:
                            # Format: .;e5cf 00 00 0a f3
                            registers["PC"] = parts[0][2:]
                            registers["A"] = parts[1]
                            registers["X"] = parts[2]
                            registers["Y"] = parts[3]
                            registers["SP"] = parts[4]
            return {"status": "success", "registers": registers, "raw_response": resp}

        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

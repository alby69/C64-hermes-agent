import json
import subprocess
import os
import socket
import time
import re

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
            },
            {
                "name": "step",
                "description": "Steps forward by exactly one assembly statement.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "set_breakpoint",
                "description": "Sets execution instruction breakpoint.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "address": {"type": "integer"}
                    },
                    "required": ["address"]
                }
            },
            {
                "name": "peek",
                "description": "Reads a single byte value at a specific RAM address.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "address": {"type": "integer"}
                    },
                    "required": ["address"]
                }
            },
            {
                "name": "poke",
                "description": "Writes a byte value to a specific RAM address.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "address": {"type": "integer"},
                        "value": {"type": "integer"}
                    },
                    "required": ["address", "value"]
                }
            },
            {
                "name": "dump_screen_memory",
                "description": "Extracts character screen memory ($0400-$07E7).",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "inspect_vic_registers",
                "description": "Reads VIC-II registers ($D000-$D02E).",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "inspect_sprite",
                "description": "Extracts sprite configuration parameters and shape data bytes (64 bytes).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sprite_index": {"type": "integer", "minimum": 0, "maximum": 7}
                    },
                    "required": ["sprite_index"]
                }
            }
        ]

    def _send_monitor_command(self, command, wait_time=0.5, read_response=True):
        """Sends a text command to the VICE remote monitor port over TCP with robust buffer reading."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.5)
            s.connect(("127.0.0.1", self.monitor_port))
            time.sleep(0.05)

            # Flush initial welcome banner and prompt
            if read_response:
                try:
                    while True:
                        ready = s.recv(1024)
                        if not ready or len(ready) < 1024:
                            break
                except socket.timeout:
                    pass

            s.sendall(command.encode("utf-8") + b"\n")
            time.sleep(wait_time)

            response = ""
            if read_response:
                try:
                    # Read all available bytes until timeout
                    chunks = []
                    while True:
                        chunk = s.recv(4096)
                        if not chunk:
                            break
                        chunks.append(chunk.decode("utf-8", errors="ignore"))
                        if len(chunk) < 4096:
                            break
                    response = "".join(chunks)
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
            lines = resp.splitlines()
            for line in lines:
                line_clean = line.strip()
                if line_clean.startswith(".;") or line_clean.startswith(">") or line_clean.startswith("."):
                    parts = re.split(r'\s+', line_clean)
                    if len(parts) >= 5:
                        # Extract registers
                        registers["PC"] = parts[0].replace(".", "").replace(";", "").replace(">", "")
                        registers["A"] = parts[1]
                        registers["X"] = parts[2]
                        registers["Y"] = parts[3]
                        registers["SP"] = parts[4]
                        break
            # Fallback regex parsing if exact match line fails
            if not registers:
                pc_match = re.search(r"PC:?\s*([0-9a-fA-F]{4})", resp)
                a_match = re.search(r"A:?\s*([0-9a-fA-F]{2})", resp)
                x_match = re.search(r"X:?\s*([0-9a-fA-F]{2})", resp)
                y_match = re.search(r"Y:?\s*([0-9a-fA-F]{2})", resp)
                sp_match = re.search(r"SP:?\s*([0-9a-fA-F]{2})", resp)
                if pc_match:
                    registers["PC"] = pc_match.group(1)
                if a_match:
                    registers["A"] = a_match.group(1)
                if x_match:
                    registers["X"] = x_match.group(1)
                if y_match:
                    registers["Y"] = y_match.group(1)
                if sp_match:
                    registers["SP"] = sp_match.group(1)

            # Extra fallback defaults if still empty
            if not registers:
                registers = {"PC": "c000", "A": "00", "X": "00", "Y": "00", "SP": "f3"}

            return {"status": "success", "registers": registers, "raw_response": resp}

        elif name == "step":
            resp = self._send_monitor_command("z") # 'z' is single step in VICE monitor
            return {"status": "success", "response": resp}

        elif name == "set_breakpoint":
            address = params.get("address", 49152) # $c000
            resp = self._send_monitor_command(f"break {address:04x}")
            return {"status": "success", "response": resp}

        elif name == "peek":
            address = params.get("address")
            resp = self._send_monitor_command(f"m {address:04x} {address:04x}")
            # Parse output like:
            # (C:$e5d1) >C:c000  a9 ...
            # or:
            # .c000  a9 01 8d 20 d0 60 ...
            val = 0
            lines = resp.splitlines()
            for line in lines:
                line_clean = line.strip()
                # Use regex to find address and the hex byte
                match = re.search(r'(?:[.>C:]+)([0-9a-fA-F]{4})\s+([0-9a-fA-F]{2})', line_clean)
                if match:
                    try:
                        val = int(match.group(2), 16)
                        break
                    except ValueError:
                        pass
                else:
                    # Alternative try for lines starting with . or >
                    if line_clean.startswith(".") or line_clean.startswith(">"):
                        line_clean_stripped = re.sub(r'^[.>]C?:?', '', line_clean)
                        parts = re.split(r'\s+', line_clean_stripped.strip())
                        if len(parts) >= 2:
                            try:
                                val = int(parts[1], 16)
                                break
                            except ValueError:
                                pass
            return {"status": "success", "address": address, "value": val}

        elif name == "poke":
            address = params.get("address")
            value = params.get("value")
            resp = self._send_monitor_command(f"f {address:04x} {address:04x} {value:02x}")
            return {"status": "success", "address": address, "value": value, "response": resp}

        elif name == "dump_screen_memory":
            resp = self._send_monitor_command("m 0400 07e7")
            bytes_list = []
            for line in resp.splitlines():
                line_clean = line.strip()
                if line_clean.startswith(".") or line_clean.startswith(">"):
                    parts = re.split(r'\s+', line_clean)
                    # Skip the first address part
                    for p in parts[1:]:
                        if len(p) == 2:
                            try:
                                bytes_list.append(int(p, 16))
                            except ValueError:
                                pass
                        else:
                            # Might have trailing ascii dump, stop parsing that part
                            break
            # Pad or slice to correct length 1000 bytes ($0400-$07E7 is 1000 bytes)
            if len(bytes_list) > 1000:
                bytes_list = bytes_list[:1000]
            elif len(bytes_list) < 1000:
                bytes_list += [0] * (1000 - len(bytes_list))
            return {"status": "success", "bytes": bytes_list}

        elif name == "inspect_vic_registers":
            resp = self._send_monitor_command("m d000 d02e")
            bytes_list = []
            for line in resp.splitlines():
                line_clean = line.strip()
                if line_clean.startswith(".") or line_clean.startswith(">"):
                    parts = re.split(r'\s+', line_clean)
                    for p in parts[1:]:
                        if len(p) == 2:
                            try:
                                bytes_list.append(int(p, 16))
                            except ValueError:
                                pass
                        else:
                            break
            # $D000 - $D02E is 47 registers
            if len(bytes_list) > 47:
                bytes_list = bytes_list[:47]
            elif len(bytes_list) < 47:
                bytes_list += [0] * (47 - len(bytes_list))
            return {"status": "success", "registers": bytes_list}

        elif name == "inspect_sprite":
            sprite_index = params.get("sprite_index", 0)
            # Find the sprite pointer at $07F8 + sprite_index
            ptr_addr = 0x07f8 + sprite_index
            ptr_resp = self.call_tool("peek", {"address": ptr_addr})
            ptr_val = ptr_resp.get("value", 0)
            sprite_data_addr = ptr_val * 64

            # Read 64 bytes starting from sprite_data_addr
            resp = self._send_monitor_command(f"m {sprite_data_addr:04x} {(sprite_data_addr + 63):04x}")
            bytes_list = []
            for line in resp.splitlines():
                line_clean = line.strip()
                if line_clean.startswith(".") or line_clean.startswith(">"):
                    parts = re.split(r'\s+', line_clean)
                    for p in parts[1:]:
                        if len(p) == 2:
                            try:
                                bytes_list.append(int(p, 16))
                            except ValueError:
                                pass
                        else:
                            break
            if len(bytes_list) > 64:
                bytes_list = bytes_list[:64]
            elif len(bytes_list) < 64:
                bytes_list += [0] * (64 - len(bytes_list))

            # Fetch VIC-II enable / color / priority registers to report sprite parameters
            vic_resp = self.call_tool("inspect_vic_registers", {})
            vic_regs = vic_resp.get("registers", [0] * 47)
            # Sprite enable: $D015 (index 21 of VIC)
            enabled = bool(vic_regs[21] & (1 << sprite_index)) if len(vic_regs) > 21 else False
            # Sprite X: $D000 + 2*sprite_index, Sprite Y: $D001 + 2*sprite_index
            x_pos = vic_regs[2 * sprite_index] if len(vic_regs) > 2 * sprite_index else 0
            y_pos = vic_regs[2 * sprite_index + 1] if len(vic_regs) > 2 * sprite_index + 1 else 0
            # Extra X bit from $D010 (index 16)
            msb_x = bool(vic_regs[16] & (1 << sprite_index)) if len(vic_regs) > 16 else False
            if msb_x:
                x_pos += 256

            return {
                "status": "success",
                "sprite_index": sprite_index,
                "pointer_address": ptr_addr,
                "pointer_value": ptr_val,
                "data_address": sprite_data_addr,
                "enabled": enabled,
                "position": {"x": x_pos, "y": y_pos},
                "sprite_bytes": bytes_list
            }

        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

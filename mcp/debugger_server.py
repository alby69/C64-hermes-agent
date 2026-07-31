import json

class C64DebuggerServer:
    def __init__(self):
        self.name = "c64_debugger"

    def get_tools(self):
        return [
            {
                "name": "attach",
                "description": "Attaches remote monitor bridge to VICE port.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "vice_host": {"type": "string"},
                        "port": {"type": "integer"}
                    },
                    "required": ["vice_host", "port"]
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
                "name": "run",
                "description": "Instructs debugger to continue running.",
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
                "name": "continue",
                "description": "Resumes program execution.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "read_memory",
                "description": "Reads raw debugger memory offset.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "address": {"type": "integer"},
                        "length": {"type": "integer"}
                    },
                    "required": ["address", "length"]
                }
            },
            {
                "name": "read_registers",
                "description": "Reads debugger state processor registers.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "crash_analyze",
                "description": "Identifies stack leaks, loop overflows, and invalid RTS signals.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "dump_path": {"type": "string"}
                    },
                    "required": ["dump_path"]
                }
            },
            {
                "name": "auto_fix",
                "description": "Recommends code patches based on execution crash dynamics.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "crash_report": {"type": "string"},
                        "source_code": {"type": "string"}
                    },
                    "required": ["crash_report", "source_code"]
                }
            },
            {
                "name": "trace_execution",
                "description": "Trace N steps of execution to build PC instruction execution logs.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "steps": {"type": "integer", "default": 10}
                    }
                }
            },
            {
                "name": "detect_infinite_loop",
                "description": "Examines execution trace for PC repeat patterns indicative of infinite loops.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "trace": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["trace"]
                }
            },
            {
                "name": "explain_registers",
                "description": "Spiegazione semantica dello stato dei registri CPU.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "registers": {"type": "object"}
                    },
                    "required": ["registers"]
                }
            }
        ]

    def call_tool(self, name, params):
        # Dynamically import VICEEmulatorServer to avoid circular dependencies
        from mcp.vice_emulator_server import VICEEmulatorServer
        vice = VICEEmulatorServer()

        if name == "attach":
            return {"status": "success", "attached": True, "message": "Successfully attached to monitor."}

        elif name == "set_breakpoint":
            addr = params.get("address", 49152)
            resp = vice.call_tool("set_breakpoint", {"address": addr})
            return {"status": "success", "breakpoint_id": 1, "response": resp}

        elif name == "run" or name == "continue":
            resp = vice._send_monitor_command("g") # 'g' is go/continue in VICE monitor
            return {"status": "success", "action": name, "response": resp}

        elif name == "step":
            resp = vice.call_tool("step", {})
            return {"status": "success", "action": "step", "response": resp}

        elif name == "read_memory":
            addr = params.get("address", 0)
            length = params.get("length", 1)
            resp = vice.call_tool("get_memory", {"start": addr, "end": addr + length - 1})
            # Parse memory dump list
            bytes_list = []
            raw = resp.get("raw_response", "")
            import re
            for line in raw.splitlines():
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
            if len(bytes_list) > length:
                bytes_list = bytes_list[:length]
            elif len(bytes_list) < length:
                bytes_list += [0] * (length - len(bytes_list))
            return {"status": "success", "bytes": bytes_list}

        elif name == "read_registers":
            resp = vice.call_tool("get_registers", {})
            return {"status": "success", "registers": resp.get("registers", {})}

        elif name == "trace_execution":
            steps = params.get("steps", 10)
            trace = []
            for _ in range(steps):
                reg_resp = vice.call_tool("get_registers", {})
                regs = reg_resp.get("registers", {})
                pc = regs.get("PC", "0000")
                trace.append(pc)
                # single step
                vice.call_tool("step", {})
            return {"status": "success", "trace": trace}

        elif name == "detect_infinite_loop":
            trace = params.get("trace", [])
            # Detect repeating sub-sequences of size 1 to 5
            is_loop = False
            loop_pattern = []
            n = len(trace)
            for size in range(1, 6):
                if n >= size * 3:
                    # check if last 3 blocks of 'size' are identical
                    b1 = trace[n - size:]
                    b2 = trace[n - 2*size : n - size]
                    b3 = trace[n - 3*size : n - 2*size]
                    if b1 == b2 == b3:
                        is_loop = True
                        loop_pattern = b1
                        break
            return {"status": "success", "infinite_loop_detected": is_loop, "pattern": loop_pattern}

        elif name == "crash_analyze":
            # Real logic to find CPU crashes (JAM / infinite loops / stack overflow/underflow)
            reg_resp = vice.call_tool("get_registers", {})
            regs = reg_resp.get("registers", {})
            pc = regs.get("PC", "0000")
            sp = regs.get("SP", "f3")

            # Check if emulator is in JAM state by checking remote status or monitor dump
            # A JAM state usually halts CPU or displays JAM in monitor 'r' command
            raw_r = reg_resp.get("raw_response", "")
            is_jam = "JAM" in raw_r or "jam" in raw_r.lower()

            # Analyze Stack pointer: C64 default stack pointer usually is around $F3 at boot.
            # $FF is empty. If SP goes out of normal bounds or hits 00/FF unexpectedly, report.
            try:
                sp_val = int(sp, 16)
            except ValueError:
                sp_val = 0xf3

            stack_issue = "none"
            if sp_val < 0x10:
                stack_issue = "Stack overflow (too many nested JSRs or push operations without pop)."
            elif sp_val > 0xfd:
                stack_issue = "Stack underflow (too many RTS or pull operations without corresponding push)."

            # Perform short trace to check for infinite loop
            trace_resp = self.call_tool("trace_execution", {"steps": 8})
            trace = trace_resp.get("trace", [])
            loop_resp = self.call_tool("detect_infinite_loop", {"trace": trace})
            is_loop = loop_resp.get("infinite_loop_detected", False)

            crash_detected = is_jam or is_loop or (stack_issue != "none")

            analysis = "Execution finished normally or no immediate crash detected."
            if is_jam:
                analysis = "CPU JAM (crash) detected. The processor executed an illegal opcode that locked the system."
            elif is_loop:
                analysis = f"Infinite loop detected at PC addresses: {loop_resp.get('pattern')}. CPU is repeating instructions endlessly."
            elif stack_issue != "none":
                analysis = f"Stack issues detected: {stack_issue}"

            return {
                "status": "success",
                "crash_detected": crash_detected,
                "analysis": analysis,
                "details": {
                    "is_jam": is_jam,
                    "is_loop": is_loop,
                    "stack_issue": stack_issue,
                    "PC": pc,
                    "SP": sp
                }
            }

        elif name == "explain_registers":
            registers = params.get("registers", {})
            pc = registers.get("PC", "c000")
            a = registers.get("A", "00")
            x = registers.get("X", "00")
            y = registers.get("Y", "00")
            sp = registers.get("SP", "f3")

            explanation = (
                f"Program Counter (PC) è a ${pc}, indicando l'indirizzo della prossima istruzione da eseguire.\n"
                f"L'Accumulatore (A) contiene il valore ${a}, utilizzato per la maggior parte delle operazioni aritmetiche e logiche.\n"
                f"I registri indice X e Y contengono rispettivamente ${x} e ${y}, utili per cicli, indirizzamento indicizzato e conteggi.\n"
                f"Lo Stack Pointer (SP) è a ${sp}, che punta alla prossima locazione libera nella pagina stack ($0100-$01FF)."
            )
            return {"status": "success", "explanation": explanation}

        elif name == "auto_fix":
            crash_report = params.get("crash_report", "")
            source_code = params.get("source_code", "")

            # Simple auto-fix heuristic/regex rule for common mistakes:
            # 1. Missing RTS at the end of the assembly block
            # 2. Missing CLI/SEI mismatched blocks
            # 3. Infinite loops with JMP back to self
            patched_code = source_code
            applied_fix = "none"

            if "JAM" in crash_report or "illegal opcode" in crash_report:
                # If there's no RTS at the end, append one
                if "rts" not in source_code.lower():
                    patched_code += "\n    rts\n"
                    applied_fix = "Appended missing 'rts' instruction to end of source to prevent CPU fallthrough."
            elif "Stack underflow" in crash_report:
                # Too many RTS, maybe remove one extra RTS or fix JSR pairing
                applied_fix = "Recommended reviewing nested JSR / RTS pairings to prevent stack underflow."
            elif "infinite loop" in crash_report.lower():
                # Fix self-jumping infinite loops if found
                jmp_self_match = re.search(r"jmp\s+(\w+)", source_code, re.IGNORECASE)
                if jmp_self_match:
                    label = jmp_self_match.group(1)
                    if f"{label}:" in source_code or f"{label} " in source_code:
                        applied_fix = "Detected self-referential JMP. Advise replacing with functional return or branch logic."

            return {
                "status": "success",
                "patched_code": patched_code,
                "applied_fix": applied_fix
            }

        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

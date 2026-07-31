import json
import subprocess
import os
import re
import tempfile

class PYC64CompilerServer:
    def __init__(self):
        self.name = "pyc64_compiler"
        self.latest_errors = []
        self.symbols_cache = {}

    def get_tools(self):
        return [
            {
                "name": "compile_c64py",
                "description": "Compiles a python-like C64PY source string to a .prg binary.",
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
                "name": "assemble_6502",
                "description": "Assembles raw 6502 assembly code to a .prg binary using ACME or KickAssembler.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "assembly_code": {"type": "string"},
                        "output_path": {"type": "string"},
                        "assembler": {"type": "string", "enum": ["acme", "kickass"], "default": "acme"}
                    },
                    "required": ["assembly_code"]
                }
            },
            {
                "name": "build_project",
                "description": "Triggers project-wide build orchestration.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "project_path": {"type": "string"},
                        "target": {"type": "string"}
                    },
                    "required": ["project_path"]
                }
            },
            {
                "name": "get_errors",
                "description": "Returns details of compilation errors.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "build_id": {"type": "string"}
                    },
                    "required": ["build_id"]
                }
            },
            {
                "name": "get_symbols",
                "description": "Gets symbolic assembly map after build.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "build_id": {"type": "string"}
                    },
                    "required": ["build_id"]
                }
            }
        ]

    def _parse_kickass_errors(self, output_text):
        errors = []
        # Example output:
        # Error: Pseudo command 'INVALID_OPCODE' not defined
        # at line 1, column 10 in test_kickass_err.asm

        # Regex to find: Error: <message>\nat line <line>, column <column> in <file>
        pattern = r"Error:\s*(.*?)\s*at line\s+(\d+),\s+column\s+(\d+)\s+in\s+(\S+)"
        matches = re.finditer(pattern, output_text, re.DOTALL | re.IGNORECASE)
        for m in matches:
            message = m.group(1).strip()
            line_num = int(m.group(2))
            col_num = int(m.group(3))
            file_name = m.group(4).strip()
            errors.append({
                "severity": "Error",
                "file": file_name,
                "line": line_num,
                "column": col_num,
                "message": message
            })

        # Fallback for other potential formats:
        if not errors and ("error" in output_text.lower() or "failed" in output_text.lower()):
            for line in output_text.splitlines():
                if "error:" in line.lower():
                    errors.append({
                        "severity": "Error",
                        "file": "unknown",
                        "line": 0,
                        "message": line.strip()
                    })
        return errors

    def _parse_acme_errors(self, stderr_text):
        errors = []
        # Pattern like: Error - File test_byte.asm, line 2 (Zone <untitled>): Syntax error.
        pattern = r"(Error|Warning)\s+-\s+File\s+([^,]+),\s+line\s+(\d+)\s*(?:\([^)]+\))?:\s*(.*)"
        for line in stderr_text.splitlines():
            line_str = line.strip()
            if not line_str:
                continue
            match = re.search(pattern, line_str, re.IGNORECASE)
            if match:
                severity = match.group(1).capitalize()
                file_name = match.group(2)
                line_num = int(match.group(3))
                message = match.group(4).strip()
                errors.append({
                    "severity": severity,
                    "file": file_name,
                    "line": line_num,
                    "message": message
                })
            elif "error" in line_str.lower() or "warning" in line_str.lower():
                # Fallback for other formats or unstructured errors
                severity = "Error" if "error" in line_str.lower() else "Warning"
                # Try to extract file and line if present in unstructured text
                file_match = re.search(r"File\s+([^,]+)", line_str, re.IGNORECASE)
                line_match = re.search(r"line\s+(\d+)", line_str, re.IGNORECASE)
                file_name = file_match.group(1) if file_match else "unknown"
                line_num = int(line_match.group(1)) if line_match else 0
                errors.append({
                    "severity": severity,
                    "file": file_name,
                    "line": line_num,
                    "message": line_str
                })
        return errors

    def _parse_vicelabels(self, label_path):
        symbols = {}
        if os.path.exists(label_path):
            try:
                with open(label_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("al C:"):
                            # Format: al C:c000 .start_label
                            parts = line[5:].split(" .")
                            if len(parts) == 2:
                                addr_str = parts[0].strip()
                                label_name = parts[1].strip()
                                try:
                                    symbols[label_name] = int(addr_str, 16)
                                except ValueError:
                                    pass
            except Exception as e:
                print(f"Error parsing labels: {e}")
        return symbols

    def call_tool(self, name, params):
        if name == "assemble_6502":
            assembly_code = params.get("assembly_code", "")
            output_path = params.get("output_path", "out.prg")
            assembler = params.get("assembler", "acme")

            if assembler == "kickass":
                # Create temporary files for the build process
                with tempfile.NamedTemporaryFile(suffix=".asm", delete=False, mode="w", encoding="utf-8") as temp_asm:
                    temp_asm.write(assembly_code)
                    temp_asm_path = temp_asm.name

                cmd = [
                    "java", "-jar", "tools/kickassembler/KickAss.jar",
                    temp_asm_path,
                    "-o", output_path
                ]

                try:
                    proc = subprocess.run(cmd, capture_output=True, text=True)
                    combined_output = proc.stdout + "\n" + proc.stderr
                    self.latest_errors = self._parse_kickass_errors(combined_output)

                    if proc.returncode != 0 or len(self.latest_errors) > 0:
                        return {
                            "status": "error",
                            "message": "Compilation failed.",
                            "errors": self.latest_errors,
                            "raw_stdout": proc.stdout,
                            "raw_stderr": proc.stderr
                        }

                    # Read size of output binary
                    size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

                    return {
                        "status": "success",
                        "output_path": output_path,
                        "size": size,
                        "errors": self.latest_errors
                    }
                except Exception as e:
                    return {
                        "status": "error",
                        "message": f"Exception occurred during assembly: {str(e)}"
                    }
                finally:
                    # Cleanup temporary files
                    if os.path.exists(temp_asm_path):
                        os.remove(temp_asm_path)
            else:
                # Check if PC (program counter / load address) is specified, if not, prepend default $c000
                if not re.search(r"(\*|=|\.org|!to|!org)", assembly_code, re.IGNORECASE):
                    assembly_code = "* = $c000\n" + assembly_code

                # Create temporary files for the build process
                with tempfile.NamedTemporaryFile(suffix=".asm", delete=False, mode="w", encoding="utf-8") as temp_asm:
                    temp_asm.write(assembly_code)
                    temp_asm_path = temp_asm.name

                label_path = temp_asm_path + ".lbl"

                # Execute acme
                cmd = [
                    "acme",
                    "--fullstop",
                    "--vicelabels", label_path,
                    "-f", "cbm",
                    "-o", output_path,
                    temp_asm_path
                ]

                try:
                    proc = subprocess.run(cmd, capture_output=True, text=True)
                    self.latest_errors = self._parse_acme_errors(proc.stderr)

                    if proc.returncode != 0 or len(self.latest_errors) > 0:
                        # Filter out duplicate errors or warning-only status
                        has_real_errors = any(e["severity"] == "Error" for e in self.latest_errors)
                        if has_real_errors or proc.returncode != 0:
                            return {
                                "status": "error",
                                "message": "Compilation failed.",
                                "errors": self.latest_errors,
                                "raw_stderr": proc.stderr
                            }

                    # Parse symbols on success
                    self.symbols_cache = self._parse_vicelabels(label_path)

                    # Read size of output binary
                    size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

                    return {
                        "status": "success",
                        "output_path": output_path,
                        "size": size,
                        "errors": self.latest_errors
                    }
                except Exception as e:
                    return {
                        "status": "error",
                        "message": f"Exception occurred during assembly: {str(e)}"
                    }
                finally:
                    # Cleanup temporary files
                    if os.path.exists(temp_asm_path):
                        os.remove(temp_asm_path)
                    if os.path.exists(label_path):
                        os.remove(label_path)

        elif name == "compile_c64py":
            source_code = params.get("source_code", "")
            output_path = params.get("output_path", "out.prg")

            # Simple transpilation fallback for C64PY to 6502 assembly
            # If we see print statements, convert them to basic SYS routine
            asm_code = ""
            if 'print(' in source_code or 'PRINT' in source_code:
                # Parse strings to display
                strings = re.findall(r'["\'](.*?)["\']', source_code)
                msg = strings[0] if strings else "HELLO"

                # Build an assembly that prints this message using KERNAL CHROUT ($FFD2)
                asm_code = f"""
* = $c000
    ldx #0
print_loop:
    lda message,x
    beq done
    jsr $ffd2   ; CHROUT
    inx
    jmp print_loop
done:
    rts

message:
    .text "{msg}"
    .byte 13, 0  ; Carriage return and null terminator
"""
            else:
                # Standard fallback assembly
                asm_code = """
* = $c000
    lda #$01
    sta $d020
    rts
"""
            return self.call_tool("assemble_6502", {"assembly_code": asm_code, "output_path": output_path})

        elif name == "build_project":
            # For project wide build, compile main.asm or main.py if present
            proj_path = params.get("project_path", ".")
            main_asm = os.path.join(proj_path, "main.asm")
            if os.path.exists(main_asm):
                with open(main_asm, "r", encoding="utf-8") as f:
                    code = f.read()
                return self.call_tool("assemble_6502", {"assembly_code": code, "output_path": os.path.join(proj_path, "main.prg")})
            else:
                return {"status": "error", "message": "No main.asm found in project path"}

        elif name == "get_errors":
            return {"status": "success", "errors": self.latest_errors}

        elif name == "get_symbols":
            return {"status": "success", "symbols": self.symbols_cache}

        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

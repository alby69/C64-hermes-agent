import re
import os
import subprocess
from mcp.pyc64_compiler_server import PYC64CompilerServer

class C64PYCompiler:
    """
    Core transpiler/compiler for C64PY (Python-like subset to MOS 6502 assembly).
    Parses basic constructs like loops, variables, and VIC/SID register writes
    and translates them into structured, comment-rich 6502 assembly,
    then compiles it to a Commodore .prg file.
    """
    def __init__(self):
        self.compiler_server = PYC64CompilerServer()

    def transpile(self, source_code: str) -> str:
        """Transpiles a Python-like source string to 6502 assembly code."""
        lines = source_code.splitlines()
        asm_lines = ["* = $c000", "    ; --- Transpiled from C64PY ---"]

        variables = {}
        for line in lines:
            line_strip = line.strip()
            if not line_strip or line_strip.startswith("#"):
                continue

            # Parse assignment: var = value
            assign_match = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.*)$', line_strip)
            if assign_match:
                var_name = assign_match.group(1)
                value_str = assign_match.group(2)

                # Check if register update or variable
                if var_name.lower() in ["border_color", "border", "$d020", "d020"]:
                    # STA $D020
                    val = self._parse_val(value_str, variables)
                    asm_lines.append(f"    lda #{val}")
                    asm_lines.append("    sta $d020")
                elif var_name.lower() in ["background_color", "background", "$d021", "d021"]:
                    val = self._parse_val(value_str, variables)
                    asm_lines.append(f"    lda #{val}")
                    asm_lines.append("    sta $d021")
                else:
                    # Save variable in symbol table
                    variables[var_name] = value_str
                    val = self._parse_val(value_str, variables)
                    asm_lines.append(f"    ; Local variable {var_name}")
                    asm_lines.append(f"    lda #{val}")
                    asm_lines.append(f"    sta {var_name}_val")
                continue

            # Parse print: print("HELLO")
            print_match = re.match(r'^print\s*\(\s*["\'](.*?)["\']\s*\)$', line_strip, re.IGNORECASE)
            if print_match:
                msg = print_match.group(1).upper()
                asm_lines.append("    ldx #0")
                asm_lines.append("print_loop:")
                asm_lines.append("    lda message_text,x")
                asm_lines.append("    beq print_done")
                asm_lines.append("    jsr $ffd2   ; CHROUT")
                asm_lines.append("    inx")
                asm_lines.append("    jmp print_loop")
                asm_lines.append("print_done:")

                # Append text block at the end of compilation, we store it in a deferred list
                variables["__message_text__"] = msg
                continue

        # Append RTS
        asm_lines.append("    rts")

        # Append variables definition block
        for k, v in variables.items():
            if k == "__message_text__":
                asm_lines.append("message_text:")
                asm_lines.append(f'    .text "{v}"')
                asm_lines.append('    .byte 13, 0')
            else:
                asm_lines.append(f"{k}_val:")
                asm_lines.append(f"    .byte {self._parse_val(v, {})}")

        return "\n".join(asm_lines)

    def _parse_val(self, val_str: str, variables: dict) -> str:
        val_str = val_str.strip()
        if val_str in variables:
            return variables[val_str]
        # Check hex: 0x01
        if val_str.startswith("0x") or val_str.startswith("0X"):
            return "$" + val_str[2:]
        return val_str

    def compile(self, source_code: str, output_path: str) -> dict:
        """Transpiles C64PY source to ASM and compiles it using ACME."""
        try:
            asm_code = self.transpile(source_code)
            res = self.compiler_server.call_tool("assemble_6502", {
                "assembly_code": asm_code,
                "output_path": output_path
            })
            if res["status"] == "success":
                return {
                    "status": "success",
                    "output_path": output_path,
                    "asm_code": asm_code,
                    "size": res.get("size", 0),
                    "errors": []
                }
            else:
                return {
                    "status": "error",
                    "message": res.get("message", "Compilation failed"),
                    "errors": res.get("errors", []),
                    "asm_code": asm_code
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Transpilation/Compilation exception: {str(e)}"
            }

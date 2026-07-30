OPCODES = {
    "LDA": {"description": "Load Accumulator with Memory", "flags": "N, Z"},
    "LDX": {"description": "Load Index X with Memory", "flags": "N, Z"},
    "LDY": {"description": "Load Index Y with Memory", "flags": "N, Z"},
    "STA": {"description": "Store Accumulator in Memory", "flags": "None"},
    "STX": {"description": "Store Index X in Memory", "flags": "None"},
    "STY": {"description": "Store Index Y in Memory", "flags": "None"},
    "JSR": {"description": "Jump to Subroutine", "flags": "None"},
    "RTS": {"description": "Return from Subroutine", "flags": "None"},
    "INC": {"description": "Increment Memory by One", "flags": "N, Z"},
    "DEC": {"description": "Decrement Memory by One", "flags": "N, Z"},
}

def run(opcode: str) -> dict:
    """
    Skill to explain a 6502 instruction opcode, its addressing modes, cycles and flags.
    """
    opcode_upper = opcode.strip().upper()[:3]
    if opcode_upper in OPCODES:
        info = OPCODES[opcode_upper]
        return {
            "status": "success",
            "opcode": opcode_upper,
            "description": info["description"],
            "flags_affected": info["flags"]
        }
    return {"status": "error", "message": f"Opcode '{opcode_upper}' is not in the common 6502 instructions subset."}

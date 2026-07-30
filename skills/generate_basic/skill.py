def run(basic_code: str) -> dict:
    """
    Skill to generate or structure standard BASIC V2 code, ensuring line numbers are correctly formatted.
    """
    lines = basic_code.strip().split("\n")
    formatted = []
    line_number = 10
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # If line doesn't start with digits, auto-assign line number
        parts = line_clean.split(" ", 1)
        if parts[0].isdigit():
            formatted.append(line_clean)
            line_number = int(parts[0]) + 10
        else:
            formatted.append(f"{line_number} {line_clean}")
            line_number += 10
    return {"status": "success", "code": "\n".join(formatted)}

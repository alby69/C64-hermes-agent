import json

class DiskCodeServer:
    def __init__(self):
        self.name = "disk_code"

    def get_tools(self):
        return [
            {
                "name": "create_disk",
                "description": "Creates a virtual .d64 disk image file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "label": {"type": "string"},
                        "output_path": {"type": "string"}
                    },
                    "required": ["label", "output_path"]
                }
            },
            {
                "name": "inject_prg",
                "description": "Injects a local PRG binary into a D64 disk image.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "d64_path": {"type": "string"},
                        "prg_path": {"type": "string"}
                    },
                    "required": ["d64_path", "prg_path"]
                }
            },
            {
                "name": "extract",
                "description": "Extracts files from a D64 disk image.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "d64_path": {"type": "string"},
                        "filename": {"type": "string"}
                    },
                    "required": ["d64_path", "filename"]
                }
            },
            {
                "name": "list",
                "description": "Lists contents of a D64 disk image directory.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "d64_path": {"type": "string"}
                    },
                    "required": ["d64_path"]
                }
            },
            {
                "name": "tokenize_basic",
                "description": "Converts plain-text BASIC string into binary .prg bytes format.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "basic_code": {"type": "string"}
                    },
                    "required": ["basic_code"]
                }
            },
            {
                "name": "detokenize",
                "description": "Reads tokenized .prg binary file and outputs plain text basic.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "prg_path": {"type": "string"}
                    },
                    "required": ["prg_path"]
                }
            },
            {
                "name": "petscii_convert",
                "description": "Converts string character maps between PETSCII and ASCII.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "direction": {"type": "string", "enum": ["ascii_to_petscii", "petscii_to_ascii"]}
                    },
                    "required": ["text", "direction"]
                }
            }
        ]

    def call_tool(self, name, params):
        if name == "create_disk":
            return {"status": "success", "created": True, "output_path": params.get("output_path")}
        elif name == "inject_prg":
            return {"status": "success", "injected": True}
        elif name == "extract":
            return {"status": "success", "content": "Extracted PRG bytes"}
        elif name == "list":
            return {"status": "success", "files": ["HELLO.PRG", "GAME.PRG"]}
        elif name == "tokenize_basic":
            return {"status": "success", "prg_bytes": [1, 8, 10, 0]}
        elif name == "detokenize":
            return {"status": "success", "text": "10 PRINT \"HELLO\""}
        elif name == "petscii_convert":
            return {"status": "success", "converted_text": params.get("text")}
        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

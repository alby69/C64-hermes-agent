import json

class C64TutorialServer:
    def __init__(self):
        self.name = "c64_tutorial"

    def get_tools(self):
        return [
            {
                "name": "list_chapters",
                "description": "Returns references of C64GameTutorial chapters.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "show_chapter",
                "description": "Provides contents of a tutorial chapter.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "chapter_id": {"type": "string"}
                    },
                    "required": ["chapter_id"]
                }
            },
            {
                "name": "get_solution",
                "description": "Fetches a sample game assembly solution.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "chapter_id": {"type": "string"},
                        "exercise_id": {"type": "string"}
                    },
                    "required": ["chapter_id", "exercise_id"]
                }
            },
            {
                "name": "validate_exercise",
                "description": "Compares user code to reference standard.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "chapter_id": {"type": "string"},
                        "user_code": {"type": "string"}
                    },
                    "required": ["chapter_id", "user_code"]
                }
            },
            {
                "name": "generate_template",
                "description": "Returns starting boilerplate template configurations.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "chapter_id": {"type": "string"},
                        "type": {"type": "string"}
                    },
                    "required": ["chapter_id"]
                }
            }
        ]

    def call_tool(self, name, params):
        if name == "list_chapters":
            return {"status": "success", "chapters": ["1_intro", "2_registers", "3_interrupts"]}
        elif name == "show_chapter":
            return {"status": "success", "title": f"Chapter {params.get('chapter_id')}", "content": "Tutorial content..."}
        elif name == "get_solution":
            return {"status": "success", "code": "LDA #$01\nSTA $D020\nRTS"}
        elif name == "validate_exercise":
            return {"status": "success", "valid": True, "score": 100}
        elif name == "generate_template":
            return {"status": "success", "template_code": "10 REM TEMPLATE\n20 PRINT \"START\""}
        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}

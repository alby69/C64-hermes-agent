import re

class CrawlProcessor:
    """
    Processes crawled raw data from the web spiders, parses frontmatter metadata,
    and structures the data into chunks.
    """
    def __init__(self):
        pass

    def parse_frontmatter(self, text: str) -> tuple:
        """Parses simple YAML-like frontmatter enclosed in --- blocks."""
        frontmatter = {}
        content = text
        match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)', text, re.DOTALL | re.MULTILINE)
        if match:
            fm_text = match.group(1)
            content = match.group(2)
            for line in fm_text.splitlines():
                if ":" in line:
                    parts = line.split(":", 1)
                    key = parts[0].strip()
                    val = parts[1].strip().strip('"').strip("'")
                    # Handle arrays: [x, y]
                    if val.startswith("[") and val.endswith("]"):
                        val = [item.strip().strip('"').strip("'") for item in val[1:-1].split(",")]
                    frontmatter[key] = val
        return frontmatter, content

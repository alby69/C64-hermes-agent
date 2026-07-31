import re

class SemanticChunker:
    """
    A specialized chunker for Commodore 64 documentation and assembly source code.
    Chunks text by sections/headers while preserving context and extracting rich metadata.
    """
    def __init__(self, chunk_size=1024):
        self.chunk_size = chunk_size

    def extract_metadata(self, text: str) -> dict:
        metadata = {
            "chip_hardware": [],
            "memory_addresses": [],
            "instruction_mnemonics": [],
            "language": "unknown"
        }

        # Language detection
        if "PRINT" in text or "GOTO" in text or "RUN" in text:
            metadata["language"] = "BASIC"
        elif "LDA" in text or "STA" in text or "JMP" in text or "RTS" in text:
            metadata["language"] = "Assembly"

        # Hardware Chips detection
        if any(term in text.upper() for term in ["VIC-II", "VIC20", "SPRITE", "RASTER", "BORDER", "$D020", "$D011", "$D012"]):
            metadata["chip_hardware"].append("VIC-II")
        if any(term in text.upper() for term in ["SID", "$D400", "SOUND", "ENVELOPE", "ADSR", "OSCILLATOR"]):
            metadata["chip_hardware"].append("SID")
        if any(term in text.upper() for term in ["CIA", "$DC00", "$DD00", "JOYSTICK", "TIMER", "KEYBOARD"]):
            metadata["chip_hardware"].append("CIA")

        # Memory Addresses matching: e.g. $D020 or $0400 or $C000
        addresses = re.findall(r'\$[0-9A-Fa-f]{4}', text)
        if addresses:
            metadata["memory_addresses"] = list(set(addresses))

        # 6502 Instructions matching
        mnemonics = ["LDA", "LDX", "LDY", "STA", "STX", "STY", "JSR", "JMP", "RTS", "BEQ", "BNE", "CMP", "CPX", "CPY", "INC", "DEC", "INX", "DEX", "INY", "DEY"]
        found_mnemonics = []
        for mne in mnemonics:
            if re.search(r'\b' + mne + r'\b', text, re.IGNORECASE):
                found_mnemonics.append(mne)
        if found_mnemonics:
            metadata["instruction_mnemonics"] = found_mnemonics

        return metadata

    def chunk_document(self, text: str, source_name: str) -> list:
        """Chunks a document into logical sections using Markdown headers as boundaries."""
        # Split by Markdown headers
        sections = re.split(r'(^#+\s+.*)', text, flags=re.MULTILINE)

        chunks = []
        current_header = ""
        current_text = []

        for part in sections:
            if not part.strip():
                continue
            if part.startswith("#"):
                # If we have gathered text, save it before starting new header
                if current_text:
                    full_content = current_header + "\n" + "\n".join(current_text)
                    chunks.append(self._create_chunk_dict(full_content, source_name))
                    current_text = []
                current_header = part
            else:
                current_text.append(part)

        # Save remaining chunk
        if current_text or current_header:
            full_content = current_header + "\n" + "\n".join(current_text)
            chunks.append(self._create_chunk_dict(full_content, source_name))

        return chunks

    def _create_chunk_dict(self, text: str, source_name: str) -> dict:
        metadata = self.extract_metadata(text)
        metadata["source"] = source_name
        return {
            "content": text,
            "metadata": metadata
        }

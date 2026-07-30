def run(width: int = 24, height: int = 21, pattern_type: str = "cross") -> dict:
    """
    Skill to generate the exact sprite hex/binary bytes for VIC-II (24x21 pixels).
    Standard C64 sprite takes 64 bytes (last byte is typically unused padding/pointer).
    """
    # 24 pixels wide = 3 bytes per row. 21 rows. 3 * 21 = 63 bytes.
    sprite_bytes = []
    for row in range(21):
        if pattern_type == "cross":
            if row == 10:
                sprite_bytes.extend([255, 255, 255])
            else:
                sprite_bytes.extend([0, 24, 0])  # centered dot
        elif pattern_type == "box":
            if row == 0 or row == 20:
                sprite_bytes.extend([255, 255, 255])
            else:
                sprite_bytes.extend([128, 0, 1])
        else:
            sprite_bytes.extend([170, 85, 170])  # checkerboard pattern
    # Pad to 64 bytes
    sprite_bytes.append(0)
    return {
        "status": "success",
        "sprite_bytes": sprite_bytes,
        "hex_representation": " ".join(f"${b:02X}" for b in sprite_bytes)
    }

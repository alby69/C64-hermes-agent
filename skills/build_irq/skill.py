def run(raster_line: int = 251) -> dict:
    """
    Skill to generate standard boilerplate assembly code for a stable VIC-II Raster Interrupt vector deviation.
    """
    code = f"""
; Standard stable raster interrupt routine setup
*=$0801
    ; BASIC SYS line: 10 SYS 2061 ($080D)
    .byte $0C, $08, $0A, $00, $9E, $20, $32, $30, $36, $31, $00, $00, $00

*=$080D
    SEI             ; Disable interrupts
    LDA #$7F
    STA $DC0D       ; Disable CIA 1 Timer interrupts
    STA $DD0D       ; Disable CIA 2 Timer interrupts
    LDA $DC0D       ; Acknowledge any pending CIA interrupts
    LDA $DD0D

    LDA #$01
    STA $D01A       ; Enable Raster Interrupts

    LDA $D011
    AND #$7F        ; Clear high bit of raster line
    STA $D011

    LDA #{raster_line:02X}
    STA $D012       ; Set low byte of target raster line

    LDA #<irq_handler
    STA $0314       ; Redirect standard IRQ vector to our handler
    LDA #>irq_handler
    STA $0315

    CLI             ; Re-enable interrupts
    RTS             ; Return to BASIC

irq_handler:
    DEC $D019       ; Acknowledge the raster interrupt
    INC $D020       ; Flash border color (visual validation)

    ; Return to standard system interrupt handler
    JMP $EA31
"""
    return {
        "status": "success",
        "assembly_code": code.strip(),
        "raster_line": raster_line
    }

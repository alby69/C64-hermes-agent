# KERNAL Standard Operating System Routines Guide

The C64 KERNAL is standard system software stored in ROM ($E000 - $FFFF). It exposes standardized routines at the jump table ($FF81 - $FFF6) allowing software to perform operations safely without direct hardware dependence.

## Most Useful KERNAL Routines

### **$FFD2 - CHROUT (Write Character)**
- **Inputs**: Accumulator (A) = PETSCII character to print.
- **Description**: Outputs character to current channel (screen, file, printer).
- **Assembly**:
```assembly
LDA #$41   ; character 'A'
JSR $FFD2  ; Print character
```

### **$FFE4 - GETIN (Read Keystroke)**
- **Inputs**: None.
- **Outputs**: Accumulator (A) = PETSCII character from keyboard buffer (0 if buffer empty).
- **Assembly**:
```assembly
wait_key:
    JSR $FFE4
    BEQ wait_key  ; loop until key pressed
```

### **$FFF0 - PLOT (Read or Write Cursor Position)**
- **Inputs**: Carry flag (0 = set cursor position, 1 = read cursor position).
  - X register = target row (0-24).
  - Y register = target column (0-39).
- **Assembly**:
```assembly
CLC
LDX #12    ; Middle row
LDY #20    ; Middle column
JSR $FFF0  ; Set cursor position
```

### **$FFC0 - OPEN (Open Logical File)**
- **Description**: Establishes link between logical file number, device, and secondary address (requires `SETLFS` at `$FFBA` and `SETNAM` at `$FFBD` first).

### **$FFC9 - CHKOUT (Set Output Channel)**
- **Description**: Directs subsequent `CHROUT` output to the opened file/device instead of the screen.

### **$FFCC - CLRCHN (Clear Channel Settings)**
- **Description**: Resets I/O channels to default screen output and keyboard input.

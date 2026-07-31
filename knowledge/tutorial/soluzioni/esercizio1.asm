; Esercizio 1: Cambiare colore di sfondo e bordo in Assembly 6502
* = $c000
    lda #$05    ; Colore Verde
    sta $d020   ; Imposta colore del bordo
    sta $d021   ; Imposta colore dello sfondo
    rts

# Capitolo 14: I Raster Interrupt

In questo capitolo vedremo come programmare i raster interrupt sul Commodore 64, una tecnica fondamentale per creare demo e giochi avanzati (es. split-screen, scroller colorati e barre di raster).

## 14.1 Cos'è un Raster Interrupt?
Il chip video VIC-II disegna lo schermo riga per riga (da 0 a 311 nell'emulazione PAL). Un raster interrupt permette di interrompere temporaneamente la CPU ad una specifica riga di scansione del pennello elettronico per eseguire una routine custom (es. cambiare colore del bordo o dello sfondo), per poi restituire il controllo al flusso principale.

## 14.2 I Registri Chiave del VIC-II
- `$D011` (Bit 7): L'8° bit della riga raster programmata (poiché le righe PAL arrivano a 311, serve un 9° bit oltre a `$D012`).
- `$D012`: Registro di lettura/scrittura per la riga raster a cui triggerare l'interrupt.
- `$D019` (Bit 0): Bit di stato dell'interrupt raster (va pulito scrivendo un 1 per consentire successivi interrupt).
- `$D01A` (Bit 0): Abilitazione dell'interrupt raster (1 = abilitato, 0 = disabilitato).

## 14.3 Struttura di una Routine Raster Interrupt
Ecco un esempio completo di una routine raster stabile:
```assembly
* = $c000
    sei         ; Disabilita gli interrupt di sistema
    lda #$7f
    sta $dc0d   ; Disabilita i timer della CIA 1 (per eliminare il jitter della tastiera)
    lda $dc0d   ; Conferma e pulisce eventuali interrupt CIA pendenti

    lda #$01
    sta $d01a   ; Abilita i raster interrupt sul VIC-II

    lda #$1b
    sta $d011   ; Imposta il bit 7 della riga raster a 0 (righe < 256)
    lda #$80
    sta $d012   ; Triggera l'interrupt alla riga raster 128 ($80)

    lda #<irq_handler
    sta $0314   ; Imposta il vettore di interrupt (low byte)
    lda #>irq_handler
    sta $0315   ; Imposta il vettore di interrupt (high byte)

    cli         ; Riabilita gli interrupt
    rts         ; Ritorna al BASIC

irq_handler:
    lda #$02
    sta $d020   ; Cambia colore del bordo a Rosso

    ; Ritardo per simulare una barra colorata stabile
    ldx #$10
delay:
    dex
    bne delay

    lda #$01
    sta $d020   ; Ripristina il colore del bordo a Bianco

    lsr $d019   ; Conferma l'avvenuto interrupt (scrive 1 sul bit 0 di $D019)
    jmp $ea31   ; Salta alla routine standard KERNAL di gestione interrupt
```

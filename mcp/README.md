# Model Context Protocol (MCP) Servers

In questa directory sono implementati i server Model Context Protocol (MCP). L'MCP è lo standard aperto che consente all'LLM (Hermes) di utilizzare in modo sicuro e strutturato strumenti di sistema esterni, database, emulatori e compilatori.

### Server MCP implementati o pianificati:

- **vice_server/**: Espone le API per l'avvio, l'esecuzione di comandi, l'invio di tasti, la lettura della memoria e lo scatto di screenshot sull'emulatore VICE (`x64sc`).
- **kickassembler_server/**: Fornisce i tool per compilare codice Assembly MOS 6502 usando l'assemblatore Java `KickAssembler`. Ritorna file `.PRG`, listati simbolici e tabelle di label per il debug.
- **acme_server/**: Server alternativo per l'assemblatore cross-platform `ACME`.
- **disassembler_server/**: Espone tool di disassemblaggio (es. `da65`) per estrarre listati sorgenti da binari C64 caricati.
- **docs_server/**: Server MCP specializzato per navigare rapidamente all'interno della documentazione locale memorizzata.
- **screenshot_server/**: Server specializzato nell'analisi visiva delle catture schermo provenienti dall'emulatore.
- **project_server/**: Gestisce il file system dei progetti dell'utente, creando la struttura corretta dei file per i sorgenti C64 generati.
- **memory_map_server/**: Fornisce informazioni dettagliate in tempo reale sulle zone di memoria del C64, rilevando conflitti tra variabili o routine.

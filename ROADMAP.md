# C64 Hermes Intelligence Platform - Master Roadmap di Sviluppo & Piano di Implementazione

Questo documento definisce le fasi di sviluppo necessarie per evolvere la base di codice da *C64-Intelligence-SDK* a **C64 Hermes Intelligence Platform**, un ambiente di sviluppo autonomo per Commodore 64 (**Autonomous Retro-Development Environment**) integrato nel framework **Hermes Agent (NousResearch)**, orchestrato tramite il **Model Context Protocol (MCP)**.

La filosofia del progetto è non fare fork di strumenti esistenti (VICE, ACME, KickAssembler), ma costruire adapter Python che li controllino programmaticamente, mantenendo aggiornamenti indipendenti e un'architettura pulita.

---

## 🗺️ Sintesi delle Fasi e Avanzamento

| Fase | Obiettivo Chiave | Componenti | Stato Generale |
| :--- | :--- | :--- | :--- |
| **Fase 0: Preparazione Infrastrutturale** | Setup Monorepo, Audit e Stub MCP iniziale | Monorepo, Submodules, Schemi MCP base | **Completata** |
| **Fase 1: MVP Core (ACME + VICE Base)** | Pipeline minima funzionante: Assembla ➔ Esegui ➔ Screenshot | Wrapper ACME, Adapter x64sc, Pipeline Closed Loop Sintattica | **Completata** |
| **Fase 2: Debug & Memoria (VICE Monitor)** | Ispezione runtime e controllo avanzato dell'emulatore | Monitor bidirezionale, Memory Agent, Debug Agent | **Completata** |
| **Fase 3: Multi-Assembler & KickAssembler** | Supporto multi-assemblatore e funzionalità avanzate | KickAssembler Python, Interfaccia Unificata, Linker | **Completata** |
| **Fase 4: Integrazione MCP & Loop Autonomo** | Esportazione server MCP, loop autonomo con self-healing | Server MCP conformi, Loop VLM/OCR, Integrazione client | **Completata** |
| **Fase 5: Knowledge Base & RAG Layer** | Database vettoriale e RAG per risposte contestuali | Qdrant Client, Scraper, Ingestione manuali storici, Snippet DB | **Completata** |
| **Fase 6: Funzionalità Avanzate & Polish** | Analisi SID/Sprite, profiling cicli, CI/CD, UI/UX | Profiler, SID/Sprite Analyzer, Supporto multi-piattaforma, UI | **Futuribile** |

---

## 🎯 PRIORITÀ DI SVILUPPO

| Priorità | Fase | Componente | Motivazione |
| :--- | :--- | :--- | :--- |
| 🔴 **P0** | Fase 1 | ACME Agent & Wrapper | Core della pipeline di compilazione |
| 🔴 **P0** | Fase 1 | VICE Agent & Adapter | Core della pipeline di esecuzione e feedback |
| 🟡 **P1** | Fase 2 | Memory Agent & Monitor | Debug essenziale in tempo reale |
| 🟡 **P1** | Fase 2 | Debug Agent & Tracing | Controllo runtime e crash detection |
| 🟢 **P2** | Fase 3 | KickAssembler Agent | Richiesto dalla community e supporto macro |
| 🟢 **P2** | Fase 4 | MCP Server Standard | Standardizzazione e integrazione client esterni |
| 🔵 **P3** | Fase 5 | Documentation & RAG | UX e accuratezza delle risposte migliorate |
| 🔵 **P3** | Fase 6 | Advanced Polish | Ottimizzazione e release finale |

---

## 🏗️ ARCHITETTURA FINALE DELLA PIATTAFORMA

```text
c64-hermes-agent/
│
├── vendor/                     # Sottomoduli e dipendenze esterne
│   └── hermes-agent/           # Sottomodulo Git di nousresearch/hermes-agent
│
├── skills/                     # Competenze atomiche riutilizzabili (Python)
│   ├── generate_basic/         # Generazione di listati BASIC V2 sintatticamente corretti
│   ├── explain_opcode/         # Assistente per istruzioni MOS 6502 (indirizzamenti, cicli)
│   ├── optimize_6502/          # Ottimizzatore di routine assembly per cicli/registri
│   ├── create_sprite/          # Generatore di sprite grafici (24x21 pixel)
│   └── build_irq/              # Generazione di routine raster/timer interrupt standard
│
├── mcp/                        # Server Model Context Protocol (Server e Tool)
│   ├── pyc64_compiler_server.py # Compilazione e assemblaggio (ACME + KickAssembler)
│   ├── vice_emulator_server.py  # Emulatore VICE (x64sc - esecuzione e monitor)
│   ├── debugger_server.py       # Debugging avanzato e ispezione memoria
│   ├── visual_debugger_server.py # Analisi screenshot (Vision-LLM)
│   ├── kb_server.py             # Ricerca nella base di conoscenza C64
│   └── geckos_server.py         # Supporto sviluppo OS multitasking (GeckOS)
│
├── agents/                     # Definizione e prompt degli agenti specializzati
│   ├── c64_llm/                # Project Orchestrator
│   ├── compiler/               # Gestione compilazione e build
│   ├── emulator/               # Controllo ed esecuzione VICE
│   ├── debugger/               # Analisi runtime e trace
│   ├── visual_debugger/        # Vision-LLM per analisi grafica
│   └── kb/                     # Ricerca e documentazione
│
├── workflows/                  # Pipeline orchestrate
│   └── closed_loop.py          # Generazione ➔ Compilazione ➔ Esecuzione ➔ Feedback ➔ Correzione
│
├── memory/                     # Gestione della memoria di sessione
│   └── sqlite_db.py            # Database SQLite per memoria a breve termine
│
└── rag/                        # Recupero semantico ad alte prestazioni
    └── qdrant_client.py        # Client vettoriale Qdrant (RAG Layer)
```

---

## 🚀 DETTAGLIO DELLE FASI

### 🏁 FASE 0: Preparazione Infrastrutturale
*L'obiettivo è configurare la struttura monorepo pulita, mappare gli agenti e definire i server MCP di base.*

- [x] **Setup Repository C64-Hermes-Agent**
  - Inizializzare il monorepo con Git submodules.
  - Aggiungere `vendor/hermes-agent` come submodule (`nousresearch/hermes-agent`).
  - Configurare la struttura di directory corretta.
- [x] **Analisi Completa Codice Sorgente**
  - Audit completo di ogni modulo per identificare API, entry point e dipendenze.
  - Documentare le interfacce e mappare le funzioni esportabili come MCP tools.
- [x] **Setup Infrastruttura MCP**
  - Definire lo schema JSON per i tool di ogni agente.
  - Creare server MCP base/stub in Python per la comunicazione iniziale Hermes ↔ MCP.

---

### 📅 FASE 1: MVP Core (ACME + VICE Base)
*Obiettivo: Pipeline minima funzionante: Assembla ➔ Esegui ➔ Screenshot ➔ Verifica.*

- [x] **C64 Assembler Agent — ACME Wrapper**
  - Sviluppare un wrapper Python reale per il cross-assembler `acme`.
  - API Hermes / Tool MCP: `assemble_6502(assembly_code, output_path)`.
  - Gestione ed esportazione dell'output di compilazione: `.prg`, `.map`, `.lst`.
  - Parsing avanzato dei log di errore di ACME per permettere l'autocorrezione del codice da parte dell'LLM in caso di fallimento sintattico.
- [x] **C64 Emulator Agent — VICE Base Adapter**
  - Sviluppare un adapter Python reale per `x64sc` (VICE).
  - Gestire l'avvio headless (tramite `xvfb-run` e parametri `-nogui`) o con finestra controllata.
  - API Hermes / Tool MCP: `launch()`, `load_prg(prg_path)`, `reset()`, `send_keys(keys)`, `screenshot(output_path)`.
  - Supportare il salvataggio automatico dello screenshot su uscita tramite `-exitscreenshot`.
- [x] **Pipeline MVP (Closed Loop Sintattico)**
  - Implementare il workflow orchestrato in `workflows/closed_loop.py` che unisce:
    1. Richiesta utente ➔ 2. Generazione codice (6502 Expert) ➔ 3. Compilazione (ACME) ➔ 4. Esecuzione (VICE) ➔ 5. Acquisizione Screenshot ➔ 6. Generazione Report.

---

### 📅 FASE 2: Debug & Memoria (VICE Monitor)
*Obiettivo: Ispezione runtime e controllo avanzato dell'emulatore.*

- [x] **Integrazione VICE Monitor Bidirezionale**
  - Abilitare il remote monitor di VICE via socket TCP (usando `-remotemonitor`, `+binarymonitor` e `-remotemonitoraddress`).
  - Implementare la comunicazione bidirezionale per inviare comandi ed estrarre risposte in formato testo.
  - Comandi da implementare nel wrapper:
    - `step()` — Esecuzione istruzione singola (single step).
    - `breakpoint(address)` — Impostazione di breakpoint.
    - `get_cpu_state()` — Lettura dei registri CPU (`A`, `X`, `Y`, `SP`, `PC`, `SR`).
    - `continue_execution()` / `stop_execution()`.
- [x] **C64 Memory Agent**
  - Implementare tool di ispezione RAM:
    - `peek(address)` / `poke(address, value)`.
    - `dump_memory(start, end)`.
    - `dump_screen_memory()` — Lettura area video `$0400-$07E7`.
    - `inspect_sprite(n)` — Estrazione e decodifica dei dati dello sprite *n* (0-7).
    - `inspect_vic_registers()` — Lettura dei registri del VIC-II (`$D000` - `$D02E`).
- [x] **C64 Debug Agent**
  - Implementare strumenti di analisi dinamica:
    - `trace_execution(steps)` — Tracciamento di *N* istruzioni.
    - `find_crash()` / `detect_infinite_loop()` — Rilevamento automatico di CPU crash (JAM) o loop infiniti tramite analisi PC/timeout.
    - `explain_registers()` — Spiegazione semantica dello stato attuale dei registri CPU.

---

### 📅 FASE 3: Multi-Assembler & KickAssembler
*Obiettivo: Supporto multi-assemblatore e funzionalità avanzate di build.*

- [x] **KickAssembler Agent**
  - Sviluppare un wrapper Python per `KickAssembler` (basato su Java).
  - API Hermes: `assemble(source, assembler="kickass")`.
  - Supporto per macro avanzate, scripting integrato, e direttive di build.
  - Generazione di simboli e file di debug (`.vs`) compatibili con il monitor di VICE per caricare le etichette in fase di debug.
- [x] **Unified Assembler Interface**
  - Creare un'interfaccia di compilazione comune e unificata in `mcp/pyc64_compiler_server.py`.
  - Switch a runtime tra gli assemblatori supportati: `assembler="acme" | "kickass"`.
  - Normalizzazione del formato degli errori di compilazione per l'agente.
  - Gestione di build multi-file e linking elementare.

---

### 📅 FASE 4: Integrazione MCP & Loop Autonomo
*Obiettivo: Integrazione formale con lo standard Model Context Protocol e automazione di feedback.*

- [x] **Server MCP C64 Conforme**
  - Esportare formalmente le skill e i tool degli agenti conformi alle specifiche MCP 2025+.
  - Garantire compatibilità con i client standard (Claude Desktop, Cursor, Windsurf).
- [x] **Autonomous Loop (Closed Loop Semantico)**
  - Loop di feedback visivo-semantico autonomo: Generazione ➔ Compilazione ➔ Esecuzione ➔ Screenshot ➔ Vision-LLM (Visual Debugger) ➔ Correzione logica/grafica.
  - Utilizzare Vision-LLM o librerie OCR per verificare la correttezza visiva della demo o del testo a schermo.
- [x] **Valutazione Integrazioni Esterne**
  - Integrare o interfacciarsi con adapter esistenti come `barryw/vice-mcp` o `c64bridge`.
  - Fornire supporto per `sim6502` o emulazione leggera per unit testing rapidi dell'assembly.

---

### 📅 FASE 5: Knowledge Base & RAG Layer
*Obiettivo: Ingestione manuali tecnici storici e recupero tramite RAG vettoriale.*

- [x] **C64 Documentation Agent**
  - Indicizzazione semantica di manuali di riferimento:
    - *Commodore 64 Programmer's Reference Guide* (BASIC comandi e variabili).
    - *Mapping the Commodore 64* (mappa di memoria cruciale).
    - Guide dei chip (VIC-II, SID, CIA) ed opcodes MOS 6502.
- [x] **RAG Implementation (Qdrant)**
  - Completare il client `rag/qdrant_client.py` con una pipeline reale di ingestion ed embedding.
  - Supportare query semantiche dettagliate (es. *"Come cambio il colore del bordo?"* ➔ `$D020`).
- [x] **Code Examples Database**
  - Creare un database ricercabile di snippet e pattern assembly comuni (scrolling, sprite animation, raster interrupt) inserito in `knowledge/examples/code_snippets.md`.

---

### 📅 FASE 6: Funzionalità Avanzate & Polish
*Obiettivo: Strumenti di ottimizzazione avanzati, supporto multi-piattaforma e CI/CD.*

- [ ] **SID/Sprite Analyzer**
  - Analisi in tempo reale dello stato dei registri audio SID (`$D400` - `$D41C`) e degli sprite attivi.
- [ ] **Performance Profiling**
  - Profiling accurato dei cicli di clock consumati dalle singole routine assembly per identificare bottleneck e proporre ottimizzazioni automatiche.
- [ ] **Supporto Multi-Piattaforma**
  - Estensione del supporto ad altre macchine a 8-bit Commodore (C128, VIC-20, Plus/4, PET) configurando i relativi emulatori di VICE (`x128`, `xvic`, ecc.).
- [ ] **Integrazione CI/CD**
  - Setup di GitHub Actions per test automatici del codice assembly e generazione automatica dei file `.PRG` di release.
- [ ] **Web UI Dashboard**
  - Pannello web per monitorare l'esecuzione degli agenti, visualizzare la memoria del C64 in tempo reale e visualizzare lo schermo dell'emulatore.

---

## 📊 METRICHE DI SUCCESSO

- **Fase 1**: Pipeline closed-loop end-to-end completata in meno di 10 secondi (generazione ➔ compilazione ACME ➔ esecuzione VICE ➔ screenshot).
- **Fase 2**: Copertura del 100% per i comandi principali del monitor di VICE e analisi memoria.
- **Fase 3**: Switch seamless e trasparente tra ACME e KickAssembler.
- **Fase 4**: Loop autonomo di auto-correzione in grado di risolvere almeno l'80% degli errori sintattici e semantici comuni in 3 iterazioni.
- **Fase 5**: Accuratezza del RAG vettoriale > 85% su domande tecniche specifiche sull'hardware C64.
- **Fase 6**: Deploy automatico di release funzionanti via CI/CD con test suite superata al 100%.

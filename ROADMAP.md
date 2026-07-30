# C64 Hermes Intelligence Platform - Roadmap di Sviluppo & Piano di Implementazione

Questo documento definisce le fasi di sviluppo necessarie per evolvere la base di codice da *C64-Intelligence-SDK* a **C64 Hermes Intelligence Platform**, una piattaforma multi-agente autonoma basata su **Hermes Agent (NousResearch)**, orchestrata tramite il **Model Context Protocol (MCP)**.

La strategia di sviluppo è strutturata in 6 fasi incrementali (da Fase 0 a Fase 5) con avanzamento continuo dei singoli moduli e agenti.

---

## 🗺️ Sintesi delle Fasi e Avanzamento

| Fase | Obiettivo Chiave | Stato Generale |
| :--- | :--- | :--- |
| **Fase 0: Preparazione Infrastrutturale** | Setup Monorepo, Audit e Stub MCP iniziale | **Completata** |
| **Fase 1: Cervello Cognitivo & RAG** | Integrazione Hermes Agent, Qdrant, Skills BASIC/ASM | **In corso** |
| **Fase 2: Compilazione & Build Automation** | MCP KickAssembler, MCP VICE base, Closed Loop Sintattico | **In corso** |
| **Fase 3: Feedback Visivo & Analisi Dinamica** | Screenshot, Visual Debugger (Vision-LLM), Closed Loop Semantico | **Da fare** |
| **Fase 4: Multi-Agente Coordinato & Memoria** | Orchestrazione inter-agente completa, memoria SQLite/Qdrant, UI | **Da fare** |
| **Fase 5: Ottimizzazione & Scaling** | Caching, performance, espansione KB, reverse engineering, release | **Futuribile** |

---

## 🚀 Dettaglio delle Fasi e Avanzamento dei Task

### 🏁 FASE 0: Preparazione Infrastrutturale
*L'obiettivo è configurare la struttura monorepo pulita, mappare gli agenti e definire i server MCP di base.*

- [x] **5.0.1 Setup Repository C64-Hermes-Agent** (`Completata`)
  - [x] Inizializzare c64-hermes-agent come monorepo con Git submodules
  - [x] Aggiungere `vendor/hermes-agent` come submodule (`nousresearch/hermes-agent`)
  - [x] Configurare la struttura di directory: `agents/`, `skills/`, `mcp/`, `rag/`, `memory/`, `workflows/`, `emulator/`, `docs/`, `tests/`, `ui/`
- [x] **5.0.2 Analisi Completa Codice Sorgente** (`Completata`)
  - [x] Audit completo di ogni submodulo per identificare API, entry point e dipendenze
  - [x] Documentare le interfacce attuali dei 10 plugin SDK
  - [x] Mappare le funzioni esportabili come MCP tools
- [x] **5.0.3 Setup Infrastruttura MCP** (`Completata`)
  - [x] Definire lo schema JSON per i tool di ogni agente
  - [x] Creare server MCP base/stub in Python per ciascun agente per la comunicazione Hermes ↔ MCP

---

### 🧠 FASE 1: Cervello Cognitivo & RAG
*L'obiettivo di questa fase è integrare Hermes Agent ed istituire il database vettoriale e le competenze (skills) iniziali di sviluppo BASIC ed Assembly.*

- [/] **5.1.1 Integrazione Hermes Agent** (`In corso`)
  - [x] Submodule `vendor/hermes-agent/` presente ed aggiornato
  - [x] Refactor: isolare le personalizzazioni C64 in `agents/c64_llm/` senza modificare vendor
  - [/] Configurare loading dinamico di prompt e skill C64 nel runtime Hermes
- [x] **5.1.2 Setup Vector Database (Qdrant) — Estensione da FAISS** (`Completata` - Client Stub implementato)
  - [x] Definire schema punti vettoriali con payload ricco (source, chapter, memory_addresses, chip, language, topic)
  - [x] Sviluppare client driver per Qdrant in `rag/qdrant_client.py`
- [/] **5.1.3 Pipeline Ingestione Dati (RAG Layer)** (`In corso`)
  - [ ] Integrare scraper automatico per fonti retrocomputing
  - [/] Ingestione manuali classici (Programmer's Reference Guide, Mapping the C64) e tutorial in Qdrant
- [x] **5.1.4 Sviluppo Skills Iniziali** (`Completata`)
  - [x] `skills/generate_basic/`: Generazione di listati BASIC V2 sintatticamente corretti
  - [x] `skills/explain_opcode/`: Assistente per istruzioni MOS 6502 (indirizzamenti, cicli)
  - [x] `skills/optimize_6502/`: Ottimizzatore di routine assembly per cicli/registri
  - [x] `skills/create_sprite/`: Generatore di sprite grafici (24x21 pixel)
  - [x] `skills/build_irq/`: Generazione di routine raster/timer interrupt standard
- [/] **5.1.5 Integrazione C64-LLM come Agente Principale** (`In corso`)
  - [x] Definire configurazioni e prompt per Project Orchestrator, BASIC Expert, 6502 Expert e Hardware Expert in `agents/`

---

### 🛠️ FASE 2: Compilazione & Build Automation
*L'obiettivo è dotare la piattaforma della capacità di agire, compilando sorgenti ed eseguendo codice sull'emulatore VICE.*

- [x] **5.2.1 MCP PYC64 Compiler Agent** (`Completata` - Server MCP implementato)
  - [x] Creare `mcp/pyc64_compiler_server.py` esponendo tool: `compile_c64py`, `assemble_6502`, `build_project`, `get_errors`, `get_symbols`
  - [x] Gestione log errori per Hermes
- [x] **5.2.2 MCP KickAssembler / ACME** (`Completata` - Integrazione nei server compilazione)
  - [x] Supporto multi-backend per assemblatori esterni
- [x] **5.2.3 MCP VICE Base (Emulator Control)** (`Completata` - Server MCP implementato)
  - [x] Creare `mcp/vice_emulator_server.py` con tool: `launch`, `load_prg`, `load_d64`, `reset`, `send_keys`, `get_state`
- [/] **5.2.4 Pipeline Autocompilazione (Closed Loop Sintattico)** (`In corso`)
  - [x] Implementare workflow orchestrato in `workflows/closed_loop.py`: Generazione ➔ Compilazione ➔ Auto-correzione
- [/] **5.2.5 Integrazione C64-Debugger per Validazione** (`In corso`)
  - [x] Creare `mcp/debugger_server.py` per l'ispezione della memoria e dei registri CPU in tempo reale

---

### 👁️ FASE 3: Feedback Visivo & Analisi Dinamica
*L'obiettivo è abilitare l'analisi visiva per verificare i programmi eseguiti in emulatore e correggere i bug semantici o grafici.*

- [ ] **5.3.1 MCP VICE Screenshot & Capture Server** (`Da fare`)
  - [x] Definire tool di screenshot nel server VICE (`mcp/vice_emulator_server.py`)
- [ ] **5.3.2 Visual Debugger Agent (Vision-LLM)** (`Da fare`)
  - [x] Creare `agents/visual_debugger/` con prompt per l'analisi dello screenshot del C64
  - [x] Creare `mcp/visual_debugger_server.py` per l'analisi di anomalie grafiche e crash
- [ ] **5.3.3 Loop di Correzione Semantica Completo** (`Da fare`)
  - [/] Workflow integrato: Generazione ➔ Compilazione ➔ Esecuzione ➔ Screenshot ➔ Analisi Visiva ➔ Correzione
- [ ] **5.3.4 Integrazione C64GameTutorial per Pattern** (`Da fare`)
  - [x] Creare `agents/tutorial/` e `mcp/tutorial_server.py` per lookup didattici e template di gioco

---

### 🌟 FASE 4: Multi-Agente Coordinato & Memoria
*L'obiettivo è coordinare i 10 agenti specializzati in un ecosistema multi-agente robusto con memoria persistente breve e lungo termine.*

- [ ] **5.4.1 Sistema Multi-Agente Completo** (`Da fare`)
  - [x] Definire la configurazione e i tool per tutti e 10 gli agenti:
    1. **Project Orchestrator** (`agents/c64_llm`)
    2. **BASIC Expert** (`agents/basic_expert` o integrato)
    3. **6502 Expert** (`agents/asm6502_expert` o integrato)
    4. **Hardware Expert** (`agents/hardware_expert` o integrato)
    5. **Reverse Engineer** (`agents/reverse_engineer`)
    6. **Visual Debugger** (`agents/visual_debugger`)
    7. **Compiler Agent** (`agents/compiler`)
    8. **Emulator Agent** (`agents/emulator`)
    9. **Tutorial Agent** (`agents/tutorial`)
    10. **OS Agent (GeckOS)** (`agents/geckos`)
- [ ] **5.4.2 Memoria a Lungo Termine & Apprendimento** (`Da fare`)
  - [x] Creare database SQLite driver in `memory/sqlite_db.py` per memoria a breve termine
  - [ ] Memorizzazione semantica in Qdrant di pattern di codice di successo e bug risolti
- [ ] **5.4.3 Porting UI da C64-Intelligence-SDK** (`Da fare`)
  - [ ] Integrazione con frontend React/Tailwind esistente per visualizzare il pensiero degli agenti e l'emulatore inline
- [ ] **5.4.4 Integrazione C64-OS (GeckOS-NG)** (`Da fare`)
  - [x] Creare `agents/geckos/` e `mcp/geckos_server.py` per lo sviluppo OS custom e processi multitasking
- [ ] **5.4.5 Test & Validazione End-to-End** (`Da fare`)
  - [x] Creare framework di test in `tests/` per validare la coerenza dei prompt dei 10 agenti e degli schemi dei server MCP

---

### 📈 FASE 5: Ottimizzazione & Scaling
*Ottimizzazione delle performance, caching ed estensione avanzata della base di conoscenza.*

- [ ] **5.5.1 Ottimizzazione Performance** (`Futuribile`)
  - [ ] Caching degli embeddings e query parallele in Qdrant
- [ ] **5.5.2 Espansione Knowledge Base** (`Futuribile`)
  - [ ] Ingestione di database storici (CSDb, Lemon64, SID programming deep-dives)
- [ ] **5.5.3 Advanced Features** (`Futuribile`)
  - [ ] Supporto REU (Ram Expansion Unit), music tracker integration e deploy su hardware reale (Ultimate 64)
- [ ] **5.5.4 Documentazione & Release v1.0** (`Futuribile`)

---

## 🎯 Specifiche dei 10 Agenti ed MCP Server Associati

Tutti e 10 gli agenti sono definiti con file di configurazione (`agent.yaml` e `system_prompt.md`) sotto la cartella `agents/`.
Ogni agente dispone di un server MCP dedicato in `mcp/` che espone i relativi tool descritti nella specifica JSON.

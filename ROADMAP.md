# C64 Hermes Intelligence Platform - Master Roadmap di Sviluppo & Piano di Implementazione Integrato

Questo documento definisce le fasi di sviluppo e il piano di refactoring evolutivo necessari per far evolvere e consolidare la base di codice da *C64-Intelligence-SDK* a **C64 Hermes Intelligence Platform**, un ambiente di sviluppo autonomo per Commodore 64 (**Autonomous Retro-Development Environment**) integrato nel framework **Hermes Agent (NousResearch)**, orchestrato tramite il **Model Context Protocol (MCP)**.

La filosofia del progetto è non fare fork di strumenti esistenti (VICE, ACME, KickAssembler), ma costruire adapter Python che li controllino programmaticamente, consolidando il monorepo come unico punto di verità ed eliminando la frammentazione dei repository orfani.

---

## 🗺️ Sintesi delle Fasi e Avanzamento Integrato

| Fase | Obiettivo Chiave / Migrazione SDK | Componenti | Stato Generale |
| :--- | :--- | :--- | :--- |
| **Fase 0: Preparazione Infrastrutturale & Audit** | Setup Monorepo, Audit, Struttura Cartelle, Stub MCP | Monorepo, Submodules, Schemi MCP base, Cartelle target | **Completata** |
| **Fase 1: MVP Core (ACME + VICE Base) + KB Migrata** | Pipeline minima + Migrazione C64GameTutorial, C64-KB-Agent, C64-Scrapy | Wrapper ACME, Adapter x64sc, Ingestione, Deduplicazione, Spiders | **In corso (In completamento)** |
| **Fase 2: Debug & Memoria + Porting PYC64** | Ispezione runtime + Migrazione PYC64 Compiler | Monitor, Memory/Debug Agent, Transpiler Python→6502, MCP Server | **In corso (In completamento)** |
| **Fase 3: Multi-Assembler & Agenti Specializzati** | Supporto KickAssembler + Migrazione Prompt Agenti C64-LLM | KickAssembler Python, Prompt YAML standardizzati, Wiki Grafo | **Completata** |
| **Fase 4: Loop Autonomo & Memoria Persistente** | Esportazione MCP, loop con self-healing, distillation, LoRA | Server MCP conformi, Loop VLM/OCR, Distillation, LoRA training | **Completata** |
| **Fase 5: RAG Layer & Consolidamento** | Database vettoriale Qdrant + Test suite E2E e migrazione | Qdrant Client, SQLite FTS5, Test Suite, docs migrazione | **Completata** |
| **Fase 6: Funzionalità Avanzate & Polish** | Analisi SID/Sprite, profiling cicli, CI/CD, UI/UX | Profiler, SID/Sprite Analyzer, Supporto multi-piattaforma, UI | **Futuribile** |

---

## 🏗️ ARCHITETTURA TARGET UNIFICATA

```text
c64-hermes-agent/
│
├── vendor/                     # Sottomoduli e dipendenze esterne
│   └── hermes-agent/           # Sottomodulo Git di nousresearch/hermes-agent
│
├── agents/                     # Definizione e prompt degli agenti specializzati (popolati)
│   ├── c64_llm/                # Project Orchestrator
│   ├── basic_expert/           # Esperto BASIC V2
│   ├── compiler/               # Gestione compilazione e build
│   ├── emulator/               # Controllo ed esecuzione VICE
│   ├── debugger/               # Analisi runtime e trace
│   ├── visual_debugger/        # Vision-LLM per analisi grafica
│   ├── kb/                     # Ricerca e documentazione
│   ├── scraper/                # Gestione crawling e spiders
│   ├── tutorial/               # Supporto didattico per capitoli ed esercizi
│   └── geckos/                 # Supporto sviluppo OS GeckOS
│
├── skills/                     # Competenze atomiche riutilizzabili (Python)
│   ├── generate_basic/         # Generazione di listati BASIC V2
│   ├── explain_opcode/         # Assistente per istruzioni MOS 6502
│   ├── optimize_6502/          # Ottimizzatore di routine assembly
│   ├── create_sprite/          # Generatore di sprite grafici (24x21 pixel)
│   ├── build_irq/              # Generazione di routine interrupt
│   └── crawl_web/              # [MIGRATO da C64-Scrapy] Logica spider e crawling fonti
│
├── knowledge/                  # Base di conoscenza unificata
│   ├── tutorial/               # [MIGRATO da C64GameTutorial] Capitoli, soluzioni .asm, template game
│   ├── basic_v2/               # Riferimento BASIC
│   ├── cia/                    # Chip CIA
│   ├── examples/               # Esempi e snippet assembly comuni
│   ├── kernal/                 # Routine KERNAL
│   ├── mos6502/                # Opcodes 6502
│   ├── sid/                    # Registri SID
│   ├── vicii/                  # Registri VIC-II
│   └── c64_wiki_graph.json     # Grafo concettuale SVG (87 nodi, 105 archi) navigabile
│
├── rag/                        # Recupero semantico ad alte prestazioni
│   ├── ingest/                 # Pipeline di ingestion dei manuali e del tutorial
│   ├── chunking/               # Chunking semantico con metadati C64
│   ├── dedup/                  # Deduplicazione SHA256 deterministica (da C64-KB-Agent)
│   └── vectorstore/            # Client vettoriale Qdrant (RAG Layer)
│
├── memory/                     # Gestione della memoria di sessione
│   ├── short_term/             # Database SQLite e ricerca full-text FTS5 (da C64-KB-Agent)
│   └── long_term/              # Esperienze Qdrant e Knowledge Graph
│
├── mcp/                        # Server Model Context Protocol (Server e Tool)
│   ├── pyc64_compiler_server.py # Compilazione e assemblaggio (ACME + KickAssembler)
│   ├── vice_emulator_server.py  # Emulatore VICE (x64sc)
│   ├── debugger_server.py       # Debugging avanzato e ispezione memoria
│   ├── visual_debugger_server.py # Analisi screenshot (Vision-LLM)
│   ├── kb_server.py             # Ricerca nella base di conoscenza C64
│   ├── pyc64_server/            # [MIGRATO da PYC64] Server wrapper compiler C64PY
│   └── ...                      # Altri server di supporto
│
├── tools/                      # Tooling locale (compilatori, emulatori binari)
│   ├── kickassembler/          # KickAssembler executable jar
│   └── pyc64/                  # [MIGRATO da PYC64] Core compiler Python→6502
│
├── workflows/                  # Pipeline orchestrate
│   ├── closed_loop.py          # Generazione ➔ Compilazione ➔ Esecuzione ➔ Feedback ➔ Correzione
│   ├── autocompile.yml         # Workflow di compilazione automatica closed-loop
│   ├── visual_feedback.yml     # Workflow closed-loop semantico/visivo
│   └── ingest_pipeline.yml     # Pipeline di ingestion crawling ➔ KB
│
└── tests/                      # Suite di test della piattaforma (inclusi test di migrazione)
```

---

## 🎯 PRIORITÀ DI SVILUPPO & REFATORING

| Priorità | Componente / Migrazione | Ruolo nel Refactoring | Motivazione |
| :--- | :--- | :--- | :--- |
| 🔴 **P0** | Ingestione & RAG (`rag/`, `knowledge/`) | Migrazione Tutorial + Deduplicazione + Chunking | Core della base cognitiva unificata |
| 🔴 **P0** | Spiders (`skills/crawl_web/`) | Migrazione Spiders C64-Scrapy | Pipeline di estrazione automatica delle fonti |
| 🟡 **P1** | PYC64 Compiler (`tools/pyc64/`, `mcp/pyc64_server/`) | Migrazione PYC64 Core | Compilazione unificata Assembly & Python→6502 |
| 🟡 **P1** | Agenti & Wiki Grafo (`agents/`, `knowledge/`) | Adattamento Prompt C64-LLM | Integrazione specialisti nel team agentico |
| 🟢 **P2** | Distillation & LoRA (`workflows/`) | Migrazione Capacità Avanzate | Apprendimento continuo sul closed-loop |
| 🔵 **P3** | Test Suite & Polish (`tests/`) | Consolidamento E2E e deprecazione | Validazione finale e disattivazione legacy |

---

## 🚀 DETTAGLIO DELLE FASI DI REFACTORING

### 🏁 FASE 0: Preparazione & Audit (Completata)
*L'obiettivo è configurare la struttura monorepo target, mappare gli agenti e identificare le cartelle necessarie.*

- [x] **Setup Repository & Submodule** (Inizializzato monorepo con `vendor/hermes-agent`).
- [x] **Audit Contenuti SDK** (Identificazione di ciò che va migrato, adattato o rimosso).
- [x] **Setup Infrastruttura Target** (Identificazione dei percorsi target e setup base del server MCP standard).

---

### 📅 FASE 1: Cervello Cognitivo + Knowledge Base Migrata
*Obiettivo: Integrazione completa dei contenuti del tutorial e della pipeline di crawling / KB.*

- [x] **C64 Assembler Agent — ACME Wrapper** (Implementato e testato con successo).
- [x] **C64 Emulator Agent — VICE Base Adapter** (Implementato e testato headless, incluse ROM C64 ufficiali scaricate e attive).
- [x] **Migrazione C64GameTutorial** ➔ `knowledge/tutorial/`
  - [x] Strutturare cartelle `it/`, `en/`, `soluzioni/`, `game/`.
  - [x] Scrivere script `rag/ingest/tutorial_ingest.py` per chunking ed indicizzazione capitoli.
  - [x] Estrarre gli esercizi assembly e template di gioco.
- [x] **Migrazione C64-KB-Agent (RAG & Memory)** ➔ `rag/`, `memory/`
  - [x] Implementare deduplicazione basata su SHA256 in `rag/dedup/sha256_dedup.py`.
  - [x] Implementare chunker semantico specializzato per C64 in `rag/chunking/semantic_chunker.py`.
  - [x] Integrazione di SQLite FTS5 per ricerca full-text locale veloce e indicizzazione relazioni.
- [x] **Migrazione C64-Scrapy** ➔ `skills/crawl_web/` + `workflows/ingest/`
  - [x] Spostare gli spider (`bbcelite`, `codebase64`, `c64wiki`, ecc.) in `skills/crawl_web/spiders/`.
  - [x] Creare il processor in `skills/crawl_web/processor.py` e il pipeline runner `workflows/ingest/scrape_and_index.py`.

---

### 📅 FASE 2: Strumenti & Compilazione + Porting PYC64
*Obiettivo: L'agente supporta la duplice compilazione ASM e Python→6502 (C64PY).*

- [x] **Integrazione VICE Monitor Bidirezionale & Memory Agent** (Completati e testati tutti i tool `peek`, `poke`, `dump_screen_memory`, `inspect_vic_registers`, `inspect_sprite`).
- [x] **C64 Debug Agent & Tracing** (Trace, infinite loop, registers explanation, auto-fix completati).
- [x] **Migrazione PYC64** ➔ `tools/pyc64/`, `mcp/pyc64_server/`
  - [x] Portare il core compiler transpiler Python→6502 in `tools/pyc64/core/compiler.py`.
  - [x] Creare il wrapper MCP in `mcp/pyc64_server/server.py` che fornisce `compile_python()`.
  - [x] Estendere il workflow closed-loop per supportare compilazione duale (se il prompt è Python-like, compila via C64PY, altrimenti via ACME/KickAssembler).

---

### 📅 FASE 3: Feedback Visivo + Agenti Specializzati
*Obiettivo: I cervelli dell'SDK diventano agenti specialisti operanti nel team Hermes.*

- [x] **Screenshot Capture & Visual Debugger** (Analisi visiva e crash detection integrati).
- [x] **Migrazione Agenti C64-LLM** ➔ `agents/`
  - [x] Mappare e adattare i prompt YAML da `C64-Intelligence-SDK` nei file `system_prompt.md` e `agent.yaml` degli agenti Hermes (`basic_expert`, `asm6502_expert` / `debugger`, `hardware_expert`, `visual_debugger`, ecc.).
  - [x] Integrare il Wiki Grafo interattivo C64 in `knowledge/c64_wiki_graph.json` per navigazione semantica tra nodi (es. VIC-II ➔ $D020).

---

### 📅 FASE 4: Multi-Agente Coordinato + Memoria Persistente + Training
*Obiettivo: Apprendimento e ottimizzazione continua.*

- [x] **Orchestrazione Multi-Agente & Closed Loop Semantico** (Autocorrezione e verifica visiva).
- [x] **Knowledge Distillation & LoRA Fine-Tuning** ➔ `workflows/distillation/`, `workflows/training/`
  - [x] Creare stubs/pipeline di distillation (`workflows/distillation/distiller.py`) e fine-tuning LoRA (`workflows/training/lora_train.py`) per abilitare l'apprendimento dai pattern closed-loop di successo.
  - [x] Migrare l'ottimizzatore `skills/optimize_6502/cycle_counter.py` per profiling cicli CPU.

---

### 📅 FASE 5: Consolidamento & Deprecazione Legacy
*Obiettivo: Test di integrazione finali, documentazione unificata e archiviazione dei vecchi repository.*

- [x] **Test Suite di Migrazione Integrata**
  - [x] Scrivere `tests/test_migration.py` per testare l'accuratezza RAG, la deduplicazione SHA256, il chunking, il crawl pipeline e la compilazione PYC64.
  - [x] Assicurarsi che tutti i test passino (`pytest tests/test_platform.py` + `pytest tests/test_migration.py`).
- [x] **Documentazione di Migrazione** (Creare `docs/MIGRATION_SDK_TO_HERMES.md` per chiarire la transizione).
- [x] **Deprecazione e Archiviazione Repository Orfani** (Istruzioni di dismissione per C64-Intelligence-SDK, C64-LLM, PYC64, C64GameTutorial, C64-Scrapy, C64-KB-Agent).

---

*Documento aggiornato e fuso da Google Jules per l'implementazione del refactoring unificato C64-Hermes-Agent.*

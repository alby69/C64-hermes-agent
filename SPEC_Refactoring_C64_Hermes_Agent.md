# SPECIFICHE DI REFACTORING ARCHITETTURALE
## C64-Hermes-Agent: Porting Evolutivo da C64-Intelligence-SDK
### Documento per Google Jules — v1.0 — 2026-07-31

---

## 1. EXECUTIVE SUMMARY

Il progetto **C64-Hermes-Agent** rappresenta l'evoluzione architetturale di **C64-Intelligence-SDK**. Questo documento definisce le specifiche tecniche per il refactoring evolutivo che:

1. **Trasforma** i submoduli dell'SDK (C64-LLM, PYC64, C64GameTutorial, C64-Scrapy, C64-KB-Agent) in componenti nativi dell'architettura agentica di Hermes.
2. **Integra** le fasi già definite nella ROADMAP esistente con nuove milestone di migrazione e ristrutturazione.
3. **Consolida** il monorepo Hermes come unico punto di verità, eliminando la frammentazione dei repository orfani.

**Principio guida**: *Non forkare, non duplicare — re-ingegnerizzare nel contesto agentico.*

---

## 2. STATO ATTUALE

### 2.1 Ecosistema Repository

| Repository | Stato | Ruolo Attuale | Destinazione in Hermes |
|---|---|---|---|
| `C64-hermes-agent` | **Attivo** | Runtime agentico Hermes + RAG base | Monorepo target unificato |
| `C64-Intelligence-SDK` | Legacy | Monolite integrato (LLM + RAG + compilatore + tutorial) | **Da deprecare** |
| `C64-LLM` (submodulo SDK) | Legacy | Engine AI multi-agente con UI Gradio | Re-ingegnerizzato come agenti specializzati in `agents/` |
| `PYC64` (submodulo SDK) | Legacy | Compilatore Python→6502 + TUI IDE | Trasformato in MCP Server `mcp/pyc64_server/` |
| `C64GameTutorial` (submodulo SDK) | Legacy | Manuale didattico 27 capitoli + soluzioni asm | Migrato in `knowledge/tutorial/` |
| `C64-Scrapy` | Orfano | Pipeline Scrapy per crawling fonti C64 | Integrato come `skills/crawl_web/` + `workflows/ingest/` |
| `C64-KB-Agent` | Orfano | KB centralizzata (dedup SHA256, chunking, SQLite FTS5) | Assorbito in `rag/` + `memory/` |

### 2.2 ROADMAP Esistente (C64-Hermes-Agent)

La ROADMAP attuale prevede 4 fasi:

- **Fase 1** (Sett. 1-3): Setup submodule Hermes, Qdrant, ingestione manuale base, prime skills (BASIC, ASM).
- **Fase 2** (Mese 1-2): MCP KickAssembler, MCP VICE base, closed-loop sintattico.
- **Fase 3** (Mese 2-3): Screenshot capture, Visual Debugger agent, loop correzione semantica.
- **Fase 4** (Mese 3-4): Multi-agente coordinato, memoria a lungo termine, porting UI indipendente.

**Gap identificato**: La ROADMAP esistente non prevede la migrazione dei contenuti e delle logiche dell'SDK. Le fasi 1-4 costruiscono l'architettura agentica ma partono da zero per quanto riguarda knowledge base, tutorial, compilatore Python e pipeline di crawling.

---

## 3. ROADMAP DI REFACTORING EVOLUTIVO

La nuova roadmap **sovrappone** le fasi di migrazione SDK alle fasi esistenti, creando un piano integrato in **5 Fasi + Transizione Finale**.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ROADMAP INTEGRATA: SDK → HERMES                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  FASE 0: Preparazione & Audit                                               │
│  ├── Audit contenuti SDK (what to migrate)                                  │
│  ├── Refactor struttura cartelle Hermes per accogliere i nuovi moduli       │
│  └── Setup branch `refactor/sdk-migration`                                  │
│                                                                             │
│  FASE 1: Cervello Cognitivo + Knowledge Base Migrata                        │
│  ├── [ROADMAP ORIG] Setup submodule, Qdrant, ingestione base                │
│  ├── MIGRAZIONE: C64GameTutorial → knowledge/tutorial/                      │
│  ├── MIGRAZIONE: C64-KB-Agent → rag/ + memory/                              │
│  └── MIGRAZIONE: C64-Scrapy → skills/crawl_web/ + workflows/ingest/         │
│                                                                             │
│  FASE 2: Strumenti & Compilazione + Porting PYC64                           │
│  ├── [ROADMAP ORIG] MCP KickAssembler, MCP VICE base                        │
│  ├── MIGRAZIONE: PYC64 → mcp/pyc64_server/ (o tools/pyc64/)                 │
│  └── Closed-loop sintattico con supporto Python→6502                        │
│                                                                             │
│  FASE 3: Feedback Visivo + Agenti Specializzati                             │
│  ├── [ROADMAP ORIG] Screenshot, Visual Debugger, loop semantico             │
│  └── MIGRAZIONE: Agenti C64-LLM → 6502 Expert, BASIC Expert, etc.           │
│                                                                             │
│  FASE 4: Multi-Agente Coordinato + Memoria Persistente                      │
│  ├── [ROADMAP ORIG] Orchestrazione, learning system, UI indipendente        │
│  └── MIGRAZIONE: Wiki Grafo SVG, Knowledge Distillation, LoRA training      │
│                                                                             │
│  FASE 5: Consolidamento & Deprecazione Legacy                               │
│  ├── Test di integrazione end-to-end                                        │
│  ├── Documentazione di migrazione per utenti SDK                            │
│  └── Archiviazione repo legacy                                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. DETTAGLIO TECNICO DELLE FASI

### FASE 0: Preparazione & Audit (Settimana 0)

**Obiettivo**: Creare le condizioni per la migrazione senza perdita di dati.

#### 0.1 Audit Contenuti SDK
- Inventariare tutti i file in `C64-Intelligence-SDK/` con classificazione:
  - `[MIGRATE]` — da portare in Hermes (codice, dati, documenti)
  - `[ADAPT]` — da ristrutturare per l'architettura agentica
  - `[DROP]` — obsoleto o sostituito da Hermes nativo
  - `[ARCHIVE]` — da conservare per riferimento storico

#### 0.2 Refactor Struttura Cartelle
Creare la struttura target nel monorepo Hermes:

```
c64-hermes-agent/
├── vendor/hermes-agent/          # (esistente)
├── agents/                       # (esistente, da popolare)
│   ├── project_orchestrator/
│   ├── basic_expert/
│   ├── asm6502_expert/
│   ├── hardware_expert/
│   ├── reverse_engineer/
│   ├── visual_debugger/
│   └── documentation_writer/
├── skills/                       # (da estendere)
│   ├── generate_basic/
│   ├── optimize_6502/
│   ├── create_sprite/
│   ├── build_irq/
│   ├── disassemble_prg/
│   └── crawl_web/                # ← NUOVO: da C64-Scrapy
├── knowledge/                    # ← NUOVO: da C64GameTutorial
│   ├── tutorial/
│   │   ├── it/                   # 27 capitoli + appendici
│   │   ├── en/                   # Traduzione inglese
│   │   ├── soluzioni/            # .asm risolti
│   │   └── game/                 # Template gioco completo
│   ├── docs/                     # Manuali storici (PRG, Mapping...)
│   ├── magazines/                # Compute's Gazette, Transactor...
│   └── c64_wiki_graph.json       # Grafo concettuale SVG (87 nodi, 105 archi)
├── rag/                          # ← NUOVO: da C64-KB-Agent
│   ├── ingest/
│   │   ├── pdf_extractor.py      # da SDK pipeline/
│   │   ├── d64_extractor.py
│   │   ├── prg_extractor.py
│   │   └── web_ingestor.py       # da C64-Scrapy
│   ├── chunking/
│   │   └── semantic_chunker.py   # logica da C64-KB-Agent
│   ├── embedding/
│   │   └── embedder.py
│   ├── dedup/
│   │   └── sha256_dedup.py       # logica da C64-KB-Agent
│   └── vectorstore/
│       └── qdrant_client.py
├── memory/                       # ← NUOVO: da C64-KB-Agent
│   ├── short_term/
│   │   └── sqlite_session.py
│   └── long_term/
│       ├── qdrant_experiences.py
│       └── knowledge_graph.py
├── mcp/                          # (esistente, da estendere)
│   ├── vice_server/
│   ├── kickasm_server/
│   ├── acme_server/
│   └── pyc64_server/             # ← NUOVO: da PYC64
├── tools/                        # (esistente)
│   ├── vice/
│   ├── exomizer/
│   └── pyc64/                    # ← NUOVO: binari runtime PYC64
├── workflows/                    # ← NUOVO
│   ├── autocompile.yml           # Closed-loop sintattico
│   ├── visual_feedback.yml       # Closed-loop semantico
│   └── ingest_pipeline.yml       # Pipeline crawling → KB
├── emulator/                     # (esistente)
├── ui/                           # (esistente)
├── tests/                        # (esistente)
└── docs/                         # (esistente)
```

#### 0.3 Branch Strategy
- `main`: stabile, non toccare durante la migrazione.
- `refactor/sdk-migration`: branch di lavoro per tutte le PR di migrazione.
- `feature/fase-X-...`: sotto-branch per ogni milestone.

---

### FASE 1: Cervello Cognitivo + Knowledge Base Migrata (Sett. 1-4)

**Obiettivo**: Hermes parla C64 con la stessa profondità dell'SDK, ma con architettura agentica.

#### 1.1 [ROADMAP ORIG] Setup Base (Sett. 1-2)
- Mantenere milestone 1.1, 1.2, 1.3, 1.4 della ROADMAP esistente.

#### 1.2 Migrazione C64GameTutorial → `knowledge/tutorial/` (Sett. 2-3)
- **Sorgente**: `C64-Intelligence-SDK/tutorial/` (submodulo `C64GameTutorial`)
- **Destinazione**: `knowledge/tutorial/`
- **Azioni**:
  - Copiare contenuti mantenendo struttura `it/`, `en/`, `soluzioni/`, `game/`.
  - Convertire il formato MkDocs in un formato ingestibile da Qdrant (chunking per capitolo + sezione).
  - Estrarre i 28 esercizi assembly come `skills/exercises/` (dati strutturati per l'agente).
  - Migrare il template gioco completo in `examples/game_template/`.
- **Divergenza dall'originale**: Invece di essere un manuale statico, ogni capitolo diventa un documento RAG. L'agente può citare "Capitolo 14 — Raster Interrupt" come fonte.

#### 1.3 Migrazione C64-KB-Agent → `rag/` + `memory/` (Sett. 3-4)
- **Sorgente**: `github.com/alby69/C64-KB-Agent`
- **Destinazione**: `rag/` (pipeline ingestione) + `memory/` (persistenza)
- **Azioni**:
  - **Deduplicazione SHA256**: Portare `sha256_dedup.py` in `rag/dedup/`. Ogni record deve mantenere l'ID deterministico SHA256 dell'URL originale per evitare duplicati.
  - **Chunking semantico**: Portare la logica di chunking da C64-KB-Agent in `rag/chunking/`. Aggiungere metadati specifici C64: `chip_hardware`, `memory_address`, `instruction_mnemonic`, `language` (BASIC/ASM).
  - **SQLite FTS5**: Portare `search_index.db` in `memory/short_term/`. Usare SQLite per ricerca full-text rapida, Qdrant per ricerca semantica.
  - **Knowledge Graph**: Portare `knowledge_graph.json` in `memory/long_term/`. Integrare con il grafo concettuale SVG dell'SDK (87 nodi → struttura navigabile per l'agente).
- **Schema dati Qdrant**:
  ```json
  {
    "id": "sha256:abc123...",
    "vector": [0.12, -0.05, ...],
    "payload": {
      "source": "c64game_tutorial",
      "chapter": "14",
      "section": "raster_interrupt",
      "language": "asm",
      "chip": "VIC-II",
      "registers": ["$D011", "$D012"],
      "url": null,
      "file_path": "knowledge/tutorial/it/capitolo14.md"
    }
  }
  ```

#### 1.4 Migrazione C64-Scrapy → `skills/crawl_web/` + `workflows/ingest/` (Sett. 3-4)
- **Sorgente**: `github.com/alby69/C64-Scrapy`
- **Destinazione**: `skills/crawl_web/` (logica spiders) + `workflows/ingest/` (orchestrazione)
- **Azioni**:
  - **Spiders**: Portare gli spiders (`bbcelite`, `codebase64`, `c64wiki`, `archiveorg`, `github`) in `skills/crawl_web/spiders/`.
  - **Processor**: Portare `c64_scraper/utils/processor.py` in `skills/crawl_web/processor.py`.
  - **Frontmatter YAML**: Mantenere lo schema frontmatter esistente come contratto dati.
  - **Pipeline ingest**: Creare `workflows/ingest/scrape_and_index.yml` che:
    1. Esegue `skills/crawl_web/` (output in `data/scraped/`)
    2. Chiama `rag/dedup/sha256_dedup.py`
    3. Chiama `rag/chunking/semantic_chunker.py`
    4. Carica su Qdrant via `rag/vectorstore/qdrant_client.py`
  - **GitHub Actions**: Migrare la Action di C64-Scrapy in `.github/workflows/weekly_scrape.yml` nel monorepo Hermes. La Action pusha direttamente in `data/scraped/` del monorepo (non in un repo esterno).
- **Divergenza dall'originale**: Lo scraper non è più un servizio standalone ma una **skill invocabile** dall'agente. L'agente può dire: *"Aggiorna la KB con le ultime novità da codebase64"* → triggera lo spider.

---

### FASE 2: Strumenti & Compilazione + Porting PYC64 (Mese 1-2)

**Obiettivo**: L'agente non solo scrive codice, ma compila anche da Python e gestisce toolchain multiple.

#### 2.1 [ROADMAP ORIG] MCP KickAssembler + VICE (Mese 1)
- Mantenere milestone 2.1, 2.2, 2.3 della ROADMAP esistente.

#### 2.2 Migrazione PYC64 → `mcp/pyc64_server/` (Mese 1-2)
- **Sorgente**: `C64-Intelligence-SDK/tools/` (submodulo `PYC64`)
- **Destinazione**: `mcp/pyc64_server/` (wrapper MCP) + `tools/pyc64/` (binari/core)
- **Azioni**:
  - **Core compiler**: Portare `pyc64c/` (lexer, parser, codegen, runtime, assembler) in `tools/pyc64/core/`.
  - **TUI IDE**: Valutare se portare la TUI Textual in `ui/tui/` o deprecarla (Hermes ha UI propria). **Raccomandazione**: deprecare la TUI, mantenere solo il core compiler come libreria.
  - **MCP Wrapper**: Creare `mcp/pyc64_server/server.py` che espone:
    - `compile_python(source: str) -> {"prg_path": str, "asm_path": str, "errors": list}`
    - `get_runtime_info() -> dict`
  - **Docker**: Integrare il Dockerfile PYC64 nel `docker-compose.yml` principale di Hermes come servizio `pyc64-server`.
- **Closed-loop esteso**: Il workflow autocompilazione deve supportare sia KickAssembler che PYC64. Se l'utente scrive Python-like, l'agente usa PYC64; se scrive Assembly, usa KickAssembler.

---

### FASE 3: Feedback Visivo + Agenti Specializzati (Mese 2-3)

**Obiettivo**: I "cervelli" dell'SDK diventano specialisti nel team Hermes.

#### 3.1 [ROADMAP ORIG] Screenshot + Visual Debugger (Mese 2)
- Mantenere milestone 3.1, 3.2, 3.3 della ROADMAP esistente.

#### 3.2 Migrazione Agenti C64-LLM → `agents/` (Mese 2-3)
- **Sorgente**: `C64-Intelligence-SDK/core/agent/` (submodulo `C64-LLM`)
- **Destinazione**: `agents/` (specialisti Hermes)
- **Mappatura agenti**:

| Agente SDK | Agente Hermes | Prompt/Skill ereditati |
|---|---|---|
| `Researcher` | `hardware_expert` + `documentation_writer` | Ricerca registri hardware, query KB |
| `Coder` | `basic_expert` + `asm6502_expert` | Generazione BASIC/ASM, ottimizzazione cicli |
| `Validator` | *Integrato in workflow* | Validazione sintattica via MCP ACME/KickAssembler |
| `Orchestrator` | `project_orchestrator` | Decomposizione task, delega specialisti |

- **Azioni**:
  - Estrarre i template prompt YAML da `C64-Intelligence-SDK/core/prompts/`.
  - Adattarli al formato prompt di Hermes (JSON/YAML compatibile con NousResearch/hermes-agent).
  - Migrare la logica di "Self-Healing" dell'SDK nel loop di correzione di Fase 3 della ROADMAP.
  - **Wiki Grafo**: Il grafo SVG interattivo (87 nodi, 105 archi) dell'SDK viene migrato in `knowledge/c64_wiki_graph.json` e reso navigabile dall'agente. L'agente può "attraversare" il grafo per trovare relazioni tra concetti.

---

### FASE 4: Multi-Agente + Memoria Persistente + Training (Mese 3-4)

**Obiettivo**: Scalare verso l'autonomia completa, ereditando le capacità avanzate dell'SDK.

#### 4.1 [ROADMAP ORIG] Multi-Agente Coordinato + Learning System (Mese 3)
- Mantenere milestone 4.1, 4.2 della ROADMAP esistente.

#### 4.2 Migrazione Capacità Avanzate SDK (Mese 3-4)
- **Knowledge Distillation** (`C64-Intelligence-SDK/core/`):
  - Portare il sistema Teacher→Student in `workflows/distillation/`.
  - Creare pipeline che prende codice di successo dal loop chiuso e lo usa per fine-tuning continuo.
- **LoRA Fine-Tuning**:
  - Portare la logica di training LoRA in `workflows/training/`.
  - Supportare training su CPU/GPU con checkpoint loading/unloading runtime.
  - Integrare con il learning system: i pattern di successo diventano dati di training.
- **Cycle Counter**:
  - Portare `utils/cycle_counter.py` in `skills/optimize_6502/cycle_counter.py`.
  - L'agente `asm6502_expert` lo usa per ottimizzare routine critiche.

---

### FASE 5: Consolidamento & Deprecazione Legacy (Mese 4-5)

**Obiettivo**: Chiusura della migrazione, test di integrazione, gestione dei repo orfani.

#### 5.1 Test End-to-End
- **Test suite**:
  - `test_rag_accuracy.py`: Verifica che le query su registri VIC-II restituiscano i valori corretti dai documenti migrati.
  - `test_autocompile_loop.py`: Verifica il closed-loop sintattico con 10 snippet ASM/BASIC di complessità crescente.
  - `test_visual_feedback.py`: Verifica che il Visual Debugger rilevi correttamente sprite mancanti o crash.
  - `test_pyc64_integration.py`: Verifica che il compilatore Python→6502 produca PRG validi.
  - `test_scrape_pipeline.py`: Verifica che lo spider codebase64 produca record con ID SHA256 validi e che la dedup funzioni.

#### 5.2 Documentazione di Migrazione
- Creare `docs/MIGRATION_SDK_TO_HERMES.md` che spieghi:
  - Cosa è cambiato per gli utenti dell'SDK.
  - Come avviare Hermes invece dell'SDK (`docker compose up` unificato).
  - Mappatura comandi: `python -m agent.agent_pro` (SDK) → `docker compose up c64-hermes` (Hermes).

#### 5.3 Deprecazione Repository Legacy
- Vedi Sezione 6 per dettaglio operativo.

---

## 5. CRONOGRAMMA RIASSUNTIVO

| Fase | Durata | Milestone Chiave | Deliverable |
|---|---|---|---|
| **0** | 1 sett. | Audit + struttura cartelle | Branch `refactor/sdk-migration`, inventario contenuti |
| **1** | 3 sett. | KB migrata + RAG avanzato | `knowledge/`, `rag/`, `memory/`, `skills/crawl_web/` popolati |
| **2** | 4 sett. | Compilazione multi-toolchain | MCP KickAssembler, MCP VICE, MCP PYC64, autocompile loop |
| **3** | 4 sett. | Visione + Specialisti | Visual Debugger, agenti specializzati, wiki grafo navigabile |
| **4** | 4 sett. | Autonomia + Apprendimento | Multi-agente, memoria LTM, LoRA training, distillation |
| **5** | 3 sett. | Consolidamento | Test E2E passati, docs migrazione, repo legacy archiviati |
| **TOTALE** | **~5 mesi** | | |

---

## 6. GESTIONE REPOSITORY ORFANI

### 6.1 Matrice Decisionale

| Repository | Azione | Motivazione | Dettaglio Operativo |
|---|---|---|---|
| **C64-Intelligence-SDK** | **Archiviare** (Archive) | Sostituito completamente da Hermes | Impostare repo su "Archive" in GitHub. Aggiungere banner in README: *"⚠️ Deprecato — migrato a C64-Hermes-Agent"*. Mantenere in sola lettura. **NON eliminare**: preserva stelle, issue storiche, riferimenti esterni. |
| **C64-LLM** | **Archiviare** | Codice re-ingegnerizzato in `agents/` | Banner + link a Hermes. I submoduli dell'SDK puntano a questo repo; archiviandolo si "rompe" il clone ricorsivo dell'SDK, ma è corretto perché l'SDK è deprecato. |
| **PYC64** | **Archiviare** | Core migrato in `tools/pyc64/` + `mcp/pyc64_server/` | Banner + link. Se PYC64 ha utenti standalone (improbabile), valutare mantenerlo attivo. Ma dato il contesto nicchia, archiviare è sufficiente. |
| **C64GameTutorial** | **Archiviare** | Contenuti migrati in `knowledge/tutorial/` | Banner + link. Il contenuto CC BY 4.0 / MIT resta accessibile. |
| **C64-Scrapy** | **Archiviare** | Logica migrata in `skills/crawl_web/` | Banner + link. La GitHub Action settimanale viene disattivata e sostituita da quella in Hermes. |
| **C64-KB-Agent** | **Archiviare** | Logica migrata in `rag/` + `memory/` | Banner + link. I dati storici in `data/` restano leggibili. |

### 6.2 Procedure Operative

#### Per ogni repo da archiviare:
1. **Aggiornare README.md**:
   ```markdown
   # ⚠️ DEPRECATO / ARCHIVED

   Questo repository è stato migrato in **[C64-Hermes-Agent](https://github.com/alby69/C64-hermes-agent)**.

   - Motivo: Ri-fondazione architetturale verso agente autonomo.
   - Data migrazione: 2026-Q3.
   - Stato: Sola lettura. Nessun aggiornamento futuro.
   ```
2. **Chiudere issue aperte** con label `migrated-to-hermes` e commento che rimanda al nuovo repo.
3. **Disattivare GitHub Actions** (specialmente per C64-Scrapy e C64-KB-Agent).
4. **Archiviare il repo**: Settings → Danger Zone → Archive this repository.
5. **Aggiornare il profilo GitHub** se ci sono pinned repo: sostituire con C64-Hermes-Agent.

#### Eccezione — se vuoi mantenere qualcosa di attivo:
- **C64GameTutorial** potrebbe essere mantenuto attivo se vuoi che sia un progetto didattico indipendente (es. sito MkDocs pubblico). Ma il contenuto è già in Hermes, quindi duplicheresti. **Raccomandazione**: archiviare e generare il sito da Hermes (`docs/`).

### 6.3 Comunicazione alla Community
- Pubblicare una **Release Note** in C64-Hermes-Agent che spieghi la migrazione.
- Aggiornare la descrizione del profilo GitHub.
- Se hai un account su X/Twitter o un blog, annunciare la transizione.

---

## 7. APPENDICE: CHECKLIST PER JULES

### Task iniziali (Fase 0)
- [ ] Creare branch `refactor/sdk-migration` da `main`.
- [ ] Creare tutte le cartelle mancanti nella struttura target.
- [ ] Aggiungere `.gitkeep` nelle cartelle vuote per tracciarle in git.
- [ ] Aggiornare `docker-compose.yml` con i nuovi servizi (pyc64-server, qdrant, etc.).
- [ ] Creare `docs/ARCHITECTURE.md` con il diagramma delle componenti aggiornato.

### Task Fase 1
- [ ] Copiare contenuti `C64GameTutorial` in `knowledge/tutorial/`.
- [ ] Scrivere script `rag/ingest/tutorial_ingest.py` per chunking dei capitoli.
- [ ] Portare logica C64-KB-Agent in `rag/dedup/`, `rag/chunking/`, `memory/`.
- [ ] Portare spiders C64-Scrapy in `skills/crawl_web/spiders/`.
- [ ] Creare `workflows/ingest/scrape_and_index.yml`.
- [ ] Testare ingestione end-to-end: spider → dedup → chunk → Qdrant.

### Task Fase 2
- [ ] Portare core PYC64 in `tools/pyc64/core/`.
- [ ] Creare `mcp/pyc64_server/server.py` con interfaccia MCP.
- [ ] Integrare pyc64-server in `docker-compose.yml`.
- [ ] Testare closed-loop: prompt Python → PYC64 → PRG → VICE.

### Task Fase 3
- [ ] Estrarre prompt YAML da `C64-Intelligence-SDK/core/prompts/`.
- [ ] Creare definizioni agenti in `agents/*/config.yaml`.
- [ ] Migrare wiki grafo in `knowledge/c64_wiki_graph.json`.
- [ ] Testare interazione multi-agente: Orchestrator → 6502 Expert → MCP KickAssembler → MCP VICE → Visual Debugger.

### Task Fase 4
- [ ] Portare LoRA training in `workflows/training/`.
- [ ] Portare knowledge distillation in `workflows/distillation/`.
- [ ] Integrare cycle counter in `skills/optimize_6502/`.
- [ ] Testare memoria LTM: l'agente riusa pattern di successo da sessioni precedenti.

### Task Fase 5
- [ ] Eseguire test suite end-to-end.
- [ ] Scrivere `docs/MIGRATION_SDK_TO_HERMES.md`.
- [ ] Archiviare tutti i repository legacy con banner README.

---

*Documento prodotto per Google Jules — Esecuzione refactoring architetturale C64-Hermes-Agent.*

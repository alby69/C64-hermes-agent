# C64 Hermes Intelligence Platform - Roadmap di Sviluppo

Questa roadmap delinea le fasi di sviluppo necessarie per trasformare l'attuale idea architetturale in una piattaforma software completa, autonoma e funzionante per la programmazione del Commodore 64.

La strategia prevede un approccio incrementale in 4 fasi, passando da un sottomodulo integrato con RAG a un agente closed-loop multi-agente in grado di programmare, compilare, testare e correggere codice autonomamente, preservando la pulizia architetturale grazie all'uso di **Git Submodules**.

---

## 🗺️ Sintesi della Roadmap

```text
 ┌─────────────────────────┐     ┌─────────────────────────┐
 │   FASE 1: Setup & RAG   │ ──> │   FASE 2: Compilation   │
 │   - Submodule Integration│     │   - MCP KickAssembler   │
 │   - Qdrant Vector DB    │     │   - MCP VICE Basico     │
 │   - Skill BASIC & ASM   │     │                         │
 └─────────────────────────┘     └────────────┬────────────┘
                                              │
                                              ▼
 ┌─────────────────────────┐     ┌─────────────────────────┐
 │   FASE 4: Multi-Agent   │ <── │   FASE 3: Visual Loop   │
 │   - Multi-agent completo│     │   - Screenshot Analysis │
 │   - Apprendimento pers. │     │   - Visual Debugger     │
 └─────────────────────────┘     └─────────────────────────┘
```

---

## 🎯 Dettaglio delle Fasi

### 🏁 Fase 1: Il Cervello Cognitivo & RAG Iniziale (Settimane 1-3)
*L'obiettivo di questa fase è impostare l'architettura a sottomoduli e creare un'interfaccia di conversazione intelligente in grado di consultare i manuali storici senza allucinare sui registri hardware e sulle istruzioni assembly.*

*   **Milestone 1.1: Integrazione Sottomodulo (Completato)**
    *   Integrazione di `nousresearch/hermes-agent` all'interno della cartella `vendor/hermes-agent/` come Git Submodule.
    *   Configurazione della pipeline di caricamento dei prompt e delle skill esterne sul runtime Hermes.
*   **Milestone 1.2: Setup del Vector Database (Qdrant)**
    *   Configurazione di un'istanza locale o cloud di Qdrant.
    *   Definizione degli schemi dei punti vettoriali (`payload` contenente sorgente del documento, capitolo, indirizzi di memoria coinvolti, chip hardware).
*   **Milestone 1.3: Pipeline di Ingestione Dati (RAG Layer)**
    *   Scrittura degli script di ingestione in `rag/ingest/`.
    *   Parsing di testi classici come *Programmer's Reference Guide* e *Mapping the Commodore 64*.
    *   Generazione degli embeddings e caricamento su Qdrant.
*   **Milestone 1.4: Sviluppo delle prime Skills**
    *   Creazione di `skills/generate_basic/`: Generatore di listati BASIC V2 sintatticamente corretti.
    *   Creazione di `skills/explain_opcode/`: Assistente interattivo per la spiegazione delle istruzioni del MOS 6502 (indirizzamenti, cicli macchina, flag interessati).
*   **Risultato di Fase 1**: Una chat specializzata sul C64 che risponde in modo estremamente accurato, fornendo frammenti di codice BASIC ed Assembly pronti all'uso, referenziando fonti storiche reali, basata sul sottomodulo runtime Hermes.

---

### 🛠️ Fase 2: Integrazione Strumenti & Compilazione Automatica (Mese 1-2)
*L'obiettivo di questa fase è dotare l'agente della capacità di agire, permettendogli di compilare codice assembly ed eseguire programmi su un emulatore reale.*

*   **Milestone 2.1: Sviluppo di MCP KickAssembler**
    *   Sviluppo di un server MCP in Python o Node.js che espone strumenti di compilazione (`assemble()`, `build_project()`).
    *   Gestione dei log degli errori di compilazione e formattazione strutturata degli stessi per permettere la correzione da parte di Hermes.
*   **Milestone 2.2: Sviluppo di MCP VICE (Basico)**
    *   Integrazione iniziale dell'emulatore `x64sc` (VICE).
    *   Creazione di strumenti MCP per avviare l'emulatore, caricare un file `.PRG`, simulare la pressione dei tasti (es. `RUN\n`) e arrestare l'emulatore.
*   **Milestone 2.3: Pipeline di Autocompilazione (Closed Loop Sintattico)**
    *   Implementazione del workflow: *Generazione Codice ➔ Compilazione ➔ Analisi Errore di Sintassi ➔ Correzione ➔ Compilazione con Successo*.
*   **Risultato di Fase 2**: L'agente non scrive solo codice "sulla carta", ma garantisce che compili correttamente e lo avvia all'interno dell'emulatore C64.

---

### 👁️ Fase 3: Feedback Visivo & Analisi Dinamica (Mese 2-3)
*L'obiettivo di questa fase è "dare la vista" all'agente per verificare se il programma eseguito si comporta effettivamente come desiderato.*

*   **Milestone 3.1: Screenshot & Capture Server**
    *   Estensione di MCP VICE per scattare screenshot dell'emulatore a intervalli regolari o su richiesta dell'agente.
    *   Estrazione e lettura dello stato dei registri di memoria dell'emulatore durante l'esecuzione (`read_memory()`).
*   **Milestone 3.2: Agente Visual Debugger**
    *   Configurazione di un agente che utilizza modelli Vision-LLM (es. GPT-4o, Claude 3.5 Sonnet, o modelli locali specializzati) per analizzare lo screenshot del C64.
    *   Riconoscimento di crash (es. schermate piene di caratteri casuali, blocco dell'emulatore), errori di sintassi visualizzati a schermo, o anomalie grafiche (es. lo sprite non si muove o i colori sono errati).
*   **Milestone 3.3: Loop di Correzione Semantica**
    *   Workflow completo: *Generazione ➔ Compilazione ➔ Esecuzione su VICE ➔ Analisi Screenshot ➔ Rilevamento Bug Visivo/Logico ➔ Correzione del Codice*.
*   **Risultato di Fase 3**: L'agente è in grado di auto-testare e auto-correggere la logica del software (es. se uno sprite non appare a schermo perché manca l'abilitazione del registro `$D015`, l'agente se ne accorge guardando l'immagine e corregge il bug).

---

### 🌟 Fase 4: Multi-Agente & Apprendimento Continuo (Mese 3-4)
*L'obiettivo di questa fase è scalare la piattaforma verso un livello di sviluppo software autonomo ed estremamente avanzato.*

*   **Milestone 4.1: Sistema Multi-Agente Coordinato**
    *   Orchestrazione completa tra diversi agenti specializzati (BASIC Expert, 6502 Expert, Hardware Expert, Reverse Engineer).
    *   I vari esperti comunicano tra loro, si scambiano file di contesto del progetto e cooperano alla stesura di software complessi (es. giochi completi con grafica e musica).
*   **Milestone 4.2: Memoria a Lungo Termine ed Apprendimento (Learning System)**
    *   Salvataggio dei pattern di codice di successo e delle soluzioni ai bug riscontrati nella memoria persistente Qdrant/SQLite.
    *   Prima di scrivere una nuova routine, l'agente interroga la propria memoria di "esperienze passate" per riutilizzare codice precedentemente testato e verificato come funzionante.
*   **Milestone 4.3: Porting a C64 Hermes Indipendente**
    *   Distacco completo in un repository autonomo integrato con una Web UI per monitorare in tempo reale il pensiero dell'agente, l'albero di compilazione e lo schermo dell'emulatore.
*   **Risultato di Fase 4**: Nasce **C64 Hermes**, un copilot e sviluppatore autonomo per Commodore 64, capace di produrre autonomamente giochi e demo software di alta complessità con un elevatissimo tasso di successo.

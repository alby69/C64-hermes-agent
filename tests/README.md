# Tests Directory

La directory `tests/` contiene la suite di test globale per verificare il corretto funzionamento di tutti i moduli della piattaforma C64 Hermes Intelligence Platform.

### Struttura dei test:

- **unit/**: Test unitari sui singoli moduli (es. parser dei registri, modulo RAG, gestore dei database SQLite e Qdrant).
- **mcp/**: Test di integrazione per verificare che i server MCP (VICE, KickAssembler, ecc.) rispondano correttamente alle specifiche del protocollo.
- **workflows/**: Test end-to-end che verificano l'esecuzione automatica dei flussi, come ad esempio la compilazione corretta di un piccolo listato assembly di test o la correzione automatica guidata da log di errore di sintassi.

# RAG Layer Directory

Questa directory ospita l'infrastruttura necessaria per implementare il Retrieval-Augmented Generation (RAG). Qui si trovano gli script per l'ingestione della documentazione, l'interfaccia con il database vettoriale Qdrant (o simili), la generazione degli embeddings e le pipeline di ricerca semantica.

### Organizzazione dei moduli:

- **ingest/**: Script per leggere PDF, file TXT, file HTML o file di codice sorgente, eseguirne il parsing e suddividerli in chunk logici intelligenti (preservando contesti storici e tabelle di registri).
- **embeddings/**: Gestore dei modelli di embedding (es. OpenAI, HuggingFace o modelli locali veloci) per convertire il testo in vettori multidimensionali.
- **retriever/**: Pipeline di interrogazione di Qdrant, con supporto a filtri metadata avanzati (es. filtra solo per "VIC-II" o solo per "registro di memoria").
- **reranker/**: Algoritmi di reranking per ordinare i risultati estratti in base alla rilevanza esatta con la domanda dell'utente prima di passarli a Hermes.
- **pipelines/**: Orchestrazione end-to-end della catena RAG.

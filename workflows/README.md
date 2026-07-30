# Workflows Directory

La directory `workflows/` ospita i flussi di lavoro automatici di alto livello che coordinano i vari agenti e strumenti MCP per realizzare compiti complessi in modo autonomo.

I workflow descrivono la sequenza di passaggi logici, decisioni, cicli di feedback e condizioni di arresto.

### Principali Workflow previsti:

1. **BASIC Generator**:
   - Riceve la richiesta utente.
   - Scompone il gioco/utility in moduli logici.
   - Genera codice BASIC V2, ne valida la sintassi e scrive file di test.
2. **Assembly Generator**:
   - Progetta la routine ottimale.
   - Consulta il RAG per i timing del VIC-II o del SID.
   - Genera il codice Assembly e chiama il server MCP KickAssembler per compilarlo.
3. **Auto Test & Debug (Closed Loop)**:
   - Compila l'eseguibile.
   - Lo carica nell'emulatore VICE tramite MCP.
   - Scatta uno screenshot a intervalli programmati.
   - Invia lo screenshot al Visual Debugger per la verifica visiva.
   - Se vengono rilevati bug, re-inoltra il problema con l'immagine di errore all'agente di sviluppo per correggere il codice, riavviando il ciclo di compilazione.

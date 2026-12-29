# pyArchInit

*Versione 0.1.0, 29 dicembre 2026 · mappatura US 1.6.12.*

Il pacchetto dice come la scheda US di pyArchInit (la tabella `us_table`) diventa
un grafo di Extended Matrix, e come il grafo torna nella scheda. Contiene un solo
file di lavoro, `mappings/pyarchinit_us_mapping.json`.

## Che cosa c'è nel file

- `column_mappings`: le colonne che hanno un posto nel grafo, con la regola che lo
  dice (un nodo, una proprietà, un luogo, un gruppo).
- `excluded_columns`: le colonne che restano nel database, ognuna con il perché.
- `notes`: su ogni colonna la descrizione del campo di Enzo Cocca e lo stato della
  decisione (certa, incerta, da validare, mancante).
- `source_list`: la lista del thesaurus da cui si sceglie la voce. Le liste sono i
  moduli SKOS `pyarchinit-us` dei vocabolari EM; qui c'è solo il puntatore.

## Andata e ritorno

Il ritorno non ha un elenco suo: s3Dgraphy lo ricava da questo file, rovesciando
ogni regola. Fanno eccezione, scritte a parte, l'identità della riga (`node_uuid`,
sito, area, numero, tipo), i `rapporti` e le epoche. Una colonna che il file non
mappa non viene mai toccata.

## Dove si apre

- **In EMStudio**: *Strumenti ▸ Estensioni* installa il pacchetto; la mappatura
  compare nel mapper e nella finestra d'importazione.
- **Da riga di comando**: `python -m s3dgraphy.extensions install <pacchetto>`.

## L'esempio

`examples/scavo-archeologico.em.json`: otto unità dello «Scavo archeologico» del
database di esempio di pyArchInit, importate con questa mappatura.

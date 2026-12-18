# STARC · The Cyprus Institute

*Versione 0.1.0, 18 dicembre 2026.*

Il pacchetto porta nel grafo di Extended Matrix le schede XML del Cyprus
Institute: le schede **STARC** (caso di studio CS03) e gli otto file del caso
**Derynia** (l'icona, le sue indagini, la conservazione, i restauri, gli
strumenti, i luoghi, gli enti e la valutazione). L'XML è solo letto.

## Che cosa fa

- **Nove mapping d'importazione**, uno per tipo di file. Ogni mapping dice,
  per ogni elemento dell'XML, dove va nel grafo (un nodo, una proprietà,
  un'entità CIDOC collegata) **o perché non va ancora da nessuna parte**.
- **Un solo gesto.** In EMStudio *Porta dentro…* (o il pannello del pacchetto
  *XML del Cyprus Institute*) riconosce quale mapping è il file, dai record che
  contiene, e lo importa nel grafo aperto come un solo atto (un solo annulla).
- **Prima CIDOC.** Ciò che ha un tipo di nodo di EM diventa quel nodo (l'icona
  un bene, una decorazione un'*unità di lavorazione* — UL, E25; uno strumento,
  una valutazione, una dichiarazione); il resto diventa un'**entità CIDOC**
  della sua classe, disegnata con il glifo della sua famiglia.
- **Tre piccoli vocabolari** SKOS (materiali, stati di conservazione, tipi),
  provvisori: le liste controllate del CyI citate dalle schede non erano nella
  cartella ricevuta.
- **Le note nel file**, con lo stato *certa · incerta · da validare ·
  mancante*: si leggono nella scrivania del mapper (*Importa mapping… ▸ da
  file*).

## Che cosa resta da fare

Le liste controllate del CyI con la loro licenza; un identificativo stabile
fra i file (oggi i file si incontrano per nome); l'icona come oggetto fisico
(il bene di EM è E70: *consiste di*, *ha stato*, *si trova in* restano legami
generici, 23 nel grafo di Derynia, ciascuno con la sua nota); valore e unità
delle misure; la revisione delle note *da validare* e *incerte* da parte del
CyI.

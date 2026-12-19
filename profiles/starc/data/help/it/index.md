# STARC · The Cyprus Institute

*Versione 0.2.0, 19 dicembre 2026.*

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
- **Prima CIDOC.** Ciò che ha un tipo di nodo di EM diventa quel nodo: l'icona
  è **due nodi**, il bene (HC1, E70) e l'**oggetto fisico** (SF, E19) legati da
  *identificato con*; i legami materiali (materiali, stato, luogo, misure) e le
  qualia (inventario, attribuzione, scuola) stanno sull'oggetto. Gli **strati**
  dell'icona (preparazione inferiore e superiore, pittura originale, ritocco)
  sono **US** dell'oggetto con i loro rapporti (*copre*); le **decorazioni**
  (doratura) restano **UL** (E25). Il resto diventa un'**entità CIDOC** della
  sua classe, disegnata con il glifo della sua famiglia.
- **Misure con la loro unità**: 34 × 23 × 6 cm arrivano come tre proprietà
  (lunghezza, larghezza, spessore) con l'unità.
- **I file si incontrano per chiave**: lo stesso record in file diversi è
  riconosciuto dal suo `IdentificationNumber` (scritto come *etichetta
  alternativa*), prima che dal nome.
- **Tre piccoli vocabolari** SKOS (materiali, stati di conservazione, tipi),
  provvisori: le liste controllate del CyI citate dalle schede non erano nella
  cartella ricevuta.
- **Le note nel file**, con lo stato *certa · incerta · da validare ·
  mancante*: si leggono nella scrivania del mapper (*Importa mapping… ▸ da
  file*).

## Che cosa resta da fare

Le liste controllate del CyI con la loro licenza; un identificativo stabile
per ogni record **scritto anche dove un file cita un altro** (dove manca, i
file si incontrano ancora per nome, con una nota); la revisione delle note *da
validare* e *incerte* da parte del CyI.

Curatori: Emanuel Demetrescu (CNR-ISPC), Valentina Vassallo e Sorin Hermon
(The Cyprus Institute).

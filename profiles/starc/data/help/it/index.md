# STARC · The Cyprus Institute

*Versione 0.3.0, 19 dicembre 2026.*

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
- **Prima CIDOC, come lo disegna ECHOES D7.1 Fig. 11.** Ciò che ha un tipo di
  nodo di EM diventa quel nodo. L'icona è **un solo nodo**, un **HC3 Tangible
  Heritage Entity** (⊂ HC1 ed E18): i suoi identificatori (E42 A.296, E42 ΓΦ-93
  con il suo tipo, E41 «Nativity») per P1, il detentore (E74) per P50, gli stati
  (E3) per P44, l'immagine (E36) per P138, la produzione (E12 «Painting of the
  Icon of Nativity», con data, luogo e autori) per P108, l'HC4 che porta per
  HP5, il modello 3D (HC8) per HP21 e il gemello digitale (HC2) per HP1. Gli
  **strati** dell'icona (preparazione inferiore e superiore, pittura originale,
  ritocco) sono **US**, parti dell'HC3, con i loro rapporti (*copre*); le
  **decorazioni** (doratura) restano **UL** (E25). Il resto diventa
  un'**entità CIDOC** della sua classe, disegnata con il glifo della sua
  famiglia. Dove i record tacciono (l'E12, l'HC4, l'HC8, l'HC2, la
  denominazione «Nativity», il tipo «other») il mapping dichiara il valore, come
  fa la figura, e lo segna *da validare*.
- **Misure con la loro unità**: 34 × 23 × 6 cm arrivano come tre proprietà
  (lunghezza, larghezza, spessore) con l'unità; in RDF ognuna è un E54
  Dimension con il tipo (P2), il valore (P90) e l'unità (P91).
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

# pyArchInit

*Versione 0.8.0, 2 gennaio 2027 · tutte le mappature 1.6.18.*

Il pacchetto dice come la scheda US di pyArchInit (la tabella `us_table`) diventa
un grafo di Extended Matrix, e come il grafo torna nella scheda. Dalla versione
0.2.0 fa lo stesso per altre tredici tabelle: un file di mappatura per ciascuna.

## Che cosa c'è nel file

- `column_mappings`: le colonne che hanno un posto nel grafo, con la regola che lo
  dice (un nodo, una proprietà, un luogo, un gruppo).
- `excluded_columns`: le colonne che restano nel database, ognuna con il perché.
- `notes`: su ogni colonna la descrizione del campo di Enzo Cocca e lo stato della
  decisione (certa, incerta, da validare, mancante).
- `source_list`: la lista del thesaurus da cui si sceglie la voce. Le liste sono i
  moduli SKOS `pyarchinit-*` dei vocabolari EM, e sono dentro il pacchetto.

## Tre regole da conoscere

- **Interpretazione senza definizione.** `d_stratigrafica` è la definizione
  dell'unità, `interpretazione` la sua descrizione. Se la definizione manca, il testo
  dell'interpretazione viene letto come definizione: non va perso.
- **I vecchi campi dei componenti.** `organici` e `inorganici` si leggono solo quando
  `componenti_organici` e `componenti_inorganici` sono vuoti. Il ritorno scrive i
  campi nuovi; quelli vecchi restano come sono.
- **La struttura.** `struttura` è un'unità funzionale di cui la US fa parte, non un
  luogo. Vale anche per il raggruppamento facoltativo della sincronizzazione. Un grafo
  più vecchio, con la struttura come luogo, si legge ancora.

## Le voci delle liste

Una voce della lista diventa un concetto, con il suo
indirizzo e le sue traduzioni. Una voce fuori lista resta testo, com'è scritta:
«Antropico» non diventa «Antropica». Un concetto ritirato porta a quello che lo
sostituisce.

Gli otto vocabolari si installano con il pacchetto, senza scaricare nulla. Sono il
thesaurus di pyArchInit, di Enzo Cocca e dei contributori, con licenza GPL-2.0-or-later:
puoi ridistribuirli con la stessa licenza e la stessa attribuzione (`vocab/GPL-2.0.txt`).
Se li togli, l'importazione funziona lo stesso e le voci restano testo.

Al ritorno puoi indicare la lingua del database di destinazione: se il concetto ha
un'etichetta in quella lingua, si scrive quella; altrimenti resta la voce di partenza.

## Le altre tabelle

| Tabella | Che cosa contiene | Mappatura |
|---|---|---|
| `site_table` | siti | `pyarchinit_site_mapping` |
| `periodizzazione_table` | periodi e fasi | `pyarchinit_periodizzazione_mapping` |
| `struttura_table` | strutture | `pyarchinit_struttura_mapping` |
| `inventario_materiali_table` | reperti | `pyarchinit_inventario_materiali_mapping` |
| `campioni_table` | campioni | `pyarchinit_campioni_mapping` |
| `tma_materiali_archeologici` | cassette (TMA) | `pyarchinit_tma_mapping` |
| `tma_materiali_ripetibili` | conteggi delle cassette (TMA) | `pyarchinit_tma_ripetibili_mapping` |
| `documentazione_table` | documenti | `pyarchinit_documentazione_mapping` |
| `ut_table` | unità topografiche | `pyarchinit_ut_mapping` |
| `personale_table` | personale | `pyarchinit_personale_mapping` |
| `presenze_table` | presenze | `pyarchinit_presenze_mapping` |
| `attrezzature_table` | attrezzature | `pyarchinit_attrezzature_mapping` |
| `budget_table` | spese | `pyarchinit_budget_mapping` |

Qui una riga non è un'unità stratigrafica: è un reperto, un campione, un documento,
una persona. Si importa prima `us_table`, poi le altre **nello stesso grafo**: un
reperto trova così la sua US. L'ordine della tabella qui sopra va bene. Una US che
non c'è viene contata e detta, mai inventata.

Serve una versione di s3Dgraphy 1.6.0.dev256 o successiva, con la grammatica delle mappature
1.13: una più vecchia non conosce i componenti del muro.

Del personale entra nel grafo solo il nome. Codice fiscale, IBAN, recapiti, data di
nascita, compensi, ferie e malattie restano nel database.

## I conteggi delle cassette

Ogni riga di `tma_materiali_ripetibili` dice tre cose distinte: **che cosa** (la categoria,
e al suo interno la classe), **quale parte** (orlo, fondo, parete, ansa) e **quanti**. Così
si può chiedere quanti orli di ceramica da fuoco ci sono, e sommare fra cassette e fra
scavi. Categoria e parte diventano chiavi dei vocabolari EM dove questi hanno la parola; la
classe diventa il concetto della lista di pyArchInit. Una classe che non sta in nessuna
lista resta nel database, e l'importazione lo dice.

## Proposte e domande aperte

Una nota «to validate» firmata da Emanuel Demetrescu è una **proposta**: Enzo Cocca, che
mantiene queste mappature, la conferma o la cambia con una pull request. Una nota
«uncertain» che comincia con «question for E. Cocca» aspetta una risposta, finché accanto
non c'è una nota «Answer of the curator». Tre hanno la risposta: il tipo del reperto viene
da `tipo`; «CS-001» e «1» sono il modo in cui è stato riempito il database di esempio, non
una regola; una riga della tabella della ceramica può essere un frammento o un gruppo.

Dalla 0.7.0 cinque proposte sono confermate: il diametro dell'orlo, la fauna, le tombe, gli
individui, le cassette (TMA). Una tomba è parte della sua struttura, e contiene i resti
dell'individuo che la sua scheda nomina.

Dalla 0.8.0 i laterizi, la pietra e il legante di un muro sono tre **componenti** del muro
(`serCOMP`, legati con `is_part_of`), ciascuno con le sue caratteristiche. Nascono solo se la
riga è una USM e ha almeno un valore in quel gruppo di colonne; non contano come unità, e al
ritorno i loro valori tornano nelle colonne del muro.

La cartella `drafts/` contiene le **bozze** di cinque tabelle, non decise e non offerte
all'importazione: ceramica, lapidei, fauna, tombe, individui. Ceramica, fauna e individui
hanno due file ciascuna, perché una riga fa due nodi: un gruppo e il suo conteggio, oppure
i resti umani e la persona.

## Andata e ritorno

Il ritorno non ha un elenco suo: s3Dgraphy lo ricava da questo file, rovesciando
ogni regola. Fanno eccezione, scritte a parte, l'identità della riga (`node_uuid`,
sito, area, numero, tipo), i `rapporti` e le epoche. Una colonna che il file non
mappa non viene mai toccata.

## Dove si apre

- **In EMStudio**: *Impostazioni… ▸ Estensioni* installa il pacchetto; la mappatura
  compare nel mapper e nella finestra d'importazione.
- **Da riga di comando**: `python -m s3dgraphy.extensions install <pacchetto>`.

## Correggere una mappatura

Conosci il campo, e la mappatura lo legge male o lo lascia fuori? C'è un solo file da
cambiare.

1. Aprilo in EMStudio (*File ▸ Importa ▸ Editor di mapping…*) con una tua tabella
   accanto, oppure in un editor di testo.
2. Correggi la voce e aggiungi una nota: il tuo nome, la data, lo stato.
3. Controllalo: `python -m s3dgraphy.mappings.contract <file>`.
4. Manda una pull request a
   [em-profiles](https://github.com/ExtendedMatrix/em-profiles), cartella
   `profiles/pyarchinit/`, alzando la versione.

Il ritorno segue da sé, perché legge lo stesso file. Se il grafo non ha una parola per
il tuo dato, lascia la colonna in `excluded_columns` con una nota `missing`, e chiedi la
parola a s3Dgraphy. Non scrivere il dato in `node.data`: lì nessun altro strumento lo
legge.

Le fotografie e le piante non viaggiano nel grafo: i file vanno nel magazzino di un nodo
StratiGraph, ciascuno con autore, data e licenza, e il grafo li cita. Nel database di
esempio di pyArchInit questi tre dati sono vuoti: li dichiara chi deposita i file.

Tutti i passi, con la scheda US come esempio:
[La guida di chi porta i dati](https://github.com/ExtendedMatrix/em-profiles/blob/main/docs/data-provider.it.md).

## L'esempio

`examples/scavo-archeologico.em.json`: otto unità dello «Scavo archeologico» del
database di esempio di pyArchInit, importate con questa mappatura.

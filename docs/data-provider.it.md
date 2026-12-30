# La guida di chi porta i dati

*In English: [data-provider.md](data-provider.md).*

Tieni uno scavo, una collezione o una ricognizione in un database, in un foglio di
calcolo o in un insieme di schede XML, e vuoi che quei dati entrino in Extended
Matrix (EM) senza riscriverli. Questa guida ti accompagna da una cartella vuota
fino a un pacchetto che i colleghi installano, e che correggi da te quando una
colonna cambia.

Non serve saper programmare. Serve conoscere bene i propri dati, e scrivere, per
ogni campo, che cosa significa. Due fornitori di dati lo hanno già fatto, e la guida
li segue: **pyArchInit**, le cui tabelle vanno nel grafo e ne tornano, e **STARC**
(The Cyprus Institute), le cui schede XML si leggono e non si riscrivono mai.

- [Come funziona, in una pagina](#come-funziona-in-una-pagina)
- [1. Il tuo pacchetto](#1-il-tuo-pacchetto)
- [2. Il file di mappatura](#2-il-file-di-mappatura)
- [3. Scriverlo in EMStudio](#3-scriverlo-in-emstudio)
- [4. Controllarlo](#4-controllarlo)
- [5. Installarlo](#5-installarlo)
- [Il tuo pacchetto nel tuo repo](#il-tuo-pacchetto-nel-tuo-repo)
- [6. Proporre una riga, chiedere una parola](#6-proporre-una-riga-chiedere-una-parola)
- [7. Che cosa non va in `node.data`](#7-che-cosa-non-va-in-nodedata)
- [8. Andata e ritorno](#8-andata-e-ritorno)
- [9. Fotografie, piante e altri file](#9-fotografie-piante-e-altri-file)
- [Esempio: la scheda US di pyArchInit](#esempio-la-scheda-us-di-pyarchinit)
- [Esempio: le schede XML di STARC](#esempio-le-schede-xml-di-starc)

## Come funziona, in una pagina

Fra i tuoi dati e il grafo c'è un solo file, la **mappatura** (in inglese *mapping*).
Dice di ogni colonna dove arriva in EM, o perché resta dov'è. Il programma che
importa i dati legge quel file e nient'altro: una colonna che il file non nomina non
viaggia.

Tre luoghi, ciascuno con chi ne risponde:

| Che cosa | Dove | Chi decide |
|---|---|---|
| la tua mappatura, il tuo esempio, le tue pagine d'aiuto | il tuo pacchetto: `profiles/<id>/` in questo repository, o [un repository tuo](#il-tuo-pacchetto-nel-tuo-repo) | tu, che ne sei il curatore |
| le liste di termini che possono servire anche ad altri | [ExtendedMatrix/vocabularies](https://github.com/ExtendedMatrix/vocabularies) | i curatori di ogni lista |
| il linguaggio: classi di nodo, relazioni, qualia | [s3Dgraphy](https://github.com/ExtendedMatrix/s3Dgraphy) | il responsabile di EM, Emanuel Demetrescu |

Un **quale** (al plurale *qualia*) è una qualità della cosa che EM conosce per nome:
il colore, l'altezza, la consistenza. Si sceglie fra i qualia che ci sono, e si
[chiede](#6-proporre-una-riga-chiedere-una-parola) quando ne manca uno.

## 1. Il tuo pacchetto

Un pacchetto è una cartella con la tua carta d'identità e i tuoi file. Il più piccolo
che funziona, per un foglio di unità, è questo:

```
my-dig/
  em-extension.toml              la busta: id, versione, chi lo mantiene
  data/
    profile.json                 il manifesto: che cosa contiene il pacchetto
    mappings/my_dig_units.json   la mappatura
    examples/my-dig.em.json      un piccolo esempio, fatto con la mappatura
```

`em-extension.toml`:

```toml
schema_version = "1.0.0"
id = "my-dig"
version = "0.1.0"
name = "My dig"
tagline = "The unit sheets of my dig into EM"
maintainer = "Anna Rossi"
license = ["SPDX:CC-BY-4.0"]
em_api_min = "1.2"
type = "community-package"

[requires]
core = { em = ">=1.6,<1.7" }

[data]
version = "0.1.0"
root = "data/"
profile = "profile.json"
```

`data/profile.json`:

```json
{
  "$schema": "https://w3id.org/extendedmatrix/schemas/profile.v0.2.schema.json",
  "profile_format": "0.2",
  "iri": "https://w3id.org/extendedmatrix/profile/my-dig",
  "name": "my-dig",
  "prefix": "mydig",
  "version": "0.1.0",
  "lifecycle": "proposed",
  "scope": "project",
  "title": {"en": "The sheets of my dig", "it": "Le schede del mio scavo"},
  "languages": ["en", "it"],
  "curators": ["Anna Rossi — GitHub @your-handle"],
  "license": "CC-BY-4.0",
  "is_profile_of": [
    {"iri": "https://w3id.org/extendedmatrix/spec/em-json/", "version": "1.1"},
    {"iri": "https://w3id.org/extendedmatrix/core/", "version": "1.6"}
  ],
  "requires": {"core": {"em": ">=1.6,<1.7"}},
  "mappings": [
    {
      "id": "my-dig:my_dig_units",
      "path": "mappings/my_dig_units.json",
      "kind": "generic",
      "format": "xlsx",
      "label": {"en": "My dig · units", "it": "Il mio scavo · unità"}
    }
  ],
  "examples": ["examples/my-dig.em.json"]
}
```

`scope` è `project` per il pacchetto di un progetto, di un partner o di un programma,
e `community` per il dialetto di un'intera disciplina. pyArchInit e STARC sono
entrambi `project`. `kind` è `generic`; `pyarchinit` vale solo per le tabelle di un
database di pyArchInit. Tutte le altre chiavi sono in [SPEC.md](../SPEC.md), §4 e §6.

## 2. Il file di mappatura

**Un file per ogni tabella**, o per ogni genere di file XML. Eccone uno intero, per un
foglio che si chiama *Units* e ha cinque colonne:

```json
{
  "name": "my_dig_units",
  "description": "The unit sheets of my dig (sheet Units).",
  "version": "1.6.0",
  "table_settings": {"format_type": "xlsx", "sheet_name": "Units", "start_row": 1},
  "column_mappings": {
    "unit": {"is_id": true, "node_type": "US"},
    "description": {"is_description": true},
    "colour": {
      "property_name": "color",
      "display_name": "Colour",
      "source_list": {"name": "Colours of the dig", "open": true},
      "notes": [
        {"text": "The dominant colour, chosen from our list or written.",
         "status": "certain", "author": "Anna Rossi", "date": "2026-12-29"}
      ]
    },
    "covers": {"is_relation": true}
  },
  "relations": [
    {"source_column": "unit", "target_column": "covers", "edge_type": "overlies"}
  ],
  "excluded_columns": {
    "drawer": {
      "notes": [
        {"text": "Where the paper sheet is kept: archive work, not a datum of the unit.",
         "status": "certain", "author": "Anna Rossi", "date": "2026-12-29"}
      ]
    }
  }
}
```

Leggilo ad alta voce: *ogni riga è un'unità stratigrafica che si chiama come dice
`unit`; `description` la descrive; `colour` è il suo colore; `covers` nomina le unità
che copre; `drawer` resta nel foglio, ed ecco perché.*

Quattro abitudini fanno una mappatura che dura.

**Ogni colonna è nominata.** O è mappata, o sta in `excluded_columns` con il suo
perché. Una colonna che nessuno nomina è una colonna a cui nessuno ha pensato.

**Ogni decisione porta una nota, e ogni nota uno stato.** La nota dice che cosa
significa il campo per chi lo compila, con le sue parole. Lo stato è uno di quattro:

| `status` | Vuol dire |
|---|---|
| `certain` | deciso |
| `uncertain` | una lettura di cui non siamo sicuri |
| `to_validate` | una proposta, che aspetta chi conosce il dato |
| `missing` | EM non ha ancora un posto per questo |

Si può pubblicare una mappatura con note aperte. È meglio dire *da validare* che
sembrare certi.

**`source_list` dice da quale lista si sceglie il valore.** È un puntatore: la lista
sta nei vocabolari, o nel tuo pacchetto se la usi solo tu. `"open": true` vuol dire
che si può scrivere anche una parola fuori lista.

**Un'etichetta composta non si scompone.** Puoi comporre un'etichetta leggibile da più
colonne (`name_compose`), come fa pyArchInit con `GT16.1.1.USM102`: sito, area,
settore, tipo e numero. Serve all'occhio, e distingue in una scena 3D due unità con lo
stesso numero. Nessun programma ricava l'area dall'etichetta: l'area è un luogo del
grafo, con il suo nodo. Mappa quindi anche ogni colonna dell'etichetta per conto suo.

L'elenco completo delle chiavi è nel
[riferimento della grammatica](https://docs.extendedmatrix.org/projects/s3dgraphy/en/v1.6/importers/mapping_schema.html)
(in inglese).

## 3. Scriverlo in EMStudio

Il file si può scrivere a mano, ma è più comodo farlo all'editor di mapping di
EMStudio, con un campione dei tuoi dati accanto.

1. `File ▸ Importa ▸ Editor di mapping…`, poi **Nuovo da file d'esempio…** e scegli il
   foglio, la tabella SQLite o il file XML. EMStudio legge i campi e propone una linea
   per ogni nome che riconosce, tutte *da validare*.
2. Trascina un campo sul suo arrivo, o premi **Collega a…** e cerca per nome. Un campo
   che non deve viaggiare: **Non viaggia (escludi)**.
3. In **Note e dubbi** scrivi che cosa significa il campo, e scegline lo **Stato**.
4. L'**anteprima** mostra le prime tre righe come le fa la mappatura.
5. **Esporta per il tavolo** stampa le domande aperte, da portare a una riunione con
   chi conosce la fonte.
6. Salva, e metti il file in `data/mappings/` del tuo pacchetto.

Per correggere una mappatura che è già in un pacchetto, aprila, cambiala e premi
**Salva nel pacchetto**. Il manuale descrive ogni passo:
[Modificare un file di mappatura](https://docs.extendedmatrix.org/projects/emstudio-doc/it/1.6/how-to/bring-in/edit-a-mapping-file.html).

## 4. Controllarlo

Servono Python 3.9 o successivo, una copia di questo repository e la libreria:

```sh
git clone https://github.com/ExtendedMatrix/em-profiles
cd em-profiles
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Metti la tua cartella in `profiles/`. I comandi qui sotto partono da lì
(`cd profiles`).

**La mappatura.** Ogni nome che indica esiste nel linguaggio?

```sh
python -m s3dgraphy.mappings.contract my-dig/data/mappings/*.json
```

Risponde `ok`, oppure una frase che nomina la colonna:

```
FAIL  my-dig/data/mappings/my_dig_units.json
   target: column 'colour': property_name 'colour_of_soil' is not a quale of em_qualia_types.json …
```

**L'esempio.** Ogni pacchetto mostra come si usa, con un piccolo documento fatto dalla
sua stessa mappatura. Scegli poche righe che puoi pubblicare ed esegui:

```python
from pathlib import Path
from s3dgraphy.exporter.emjson_exporter import export_emjson
from s3dgraphy.mappings.authoring import apply_mapping
from s3dgraphy.mappings.registry import mapping_registry
from s3dgraphy.undeclared import undeclared_data

mapping_registry.add_mapping_directory("generic", "my-dig/data/mappings")
mapping = mapping_registry.load_mapping("my_dig_units", "generic")
result = apply_mapping(mapping, "units.xlsx", mapping_name="my_dig_units", mode="bake")
for line in result["errors"] + result["warnings"]:
    print("-", line)
graph = result["graph"]
print(result["rows"], "rows,", len(graph.nodes), "nodes,", len(graph.edges), "edges")
print("undeclared:", undeclared_data(graph))
graph.declared_profiles = [{"iri": "https://w3id.org/extendedmatrix/profile/my-dig",
                            "name": "my-dig", "prefix": "mydig", "version": "0.1.0"}]
Path("my-dig/data/examples").mkdir(exist_ok=True)
export_emjson(graph, "my-dig/data/examples/my-dig.em.json")
```

Leggi gli avvisi: parlano dei tuoi dati. `undeclared` deve essere vuoto
([§7](#7-che-cosa-non-va-in-nodedata)). Poi apri l'esempio in EMStudio e guardalo: una
mappatura può essere corretta e dire lo stesso la cosa sbagliata.

**Il pacchetto**, e poi l'intero repository, come fa il controllo automatico (la CI) di
una pull request:

```sh
python -m s3dgraphy.extensions validate my-dig
cd ..
python tools/validate.py
pytest -q
```

`tools/validate.py` chiede anche la tua riga in `.github/CODEOWNERS`
([CONTRIBUTING](../CONTRIBUTING.md)): è quella che fa di te il revisore della tua
cartella.

## 5. Installarlo

Un pacchetto si usa appena è valido, anche prima di pubblicarlo.

**Per il tuo programma**, o per uno script:

```sh
python -m s3dgraphy.extensions build my-dig --output-dir dist
python -m s3dgraphy.extensions install dist/my-dig-0.1.0.zip
```

`install` accetta anche la cartella. Da quel momento s3Dgraphy trova la mappatura per
nome, `mapping_registry.load_mapping("my_dig_units", "generic")`, e il tuo programma non
deve sapere dov'è il file. Se il programma porta con sé una copia di s3Dgraphy, deve
essere una versione che conosce le chiavi usate dalla tua mappatura.

**In EMStudio**: `Impostazioni… ▸ Estensioni ▸ Installa da disco…`, o dal repository
ufficiale quando il pacchetto è nell'indice. La mappatura compare allora nell'editor di
mapping e in `File ▸ Importa ▸ Tabella con mappatura…`.

Se un pacchetto cita vocabolari che non sono sul computer, l'installazione dice
*incompleto*. L'importazione funziona lo stesso.

## Il tuo pacchetto nel tuo repo

Quasi tutti i pacchetti abitano qui, in `profiles/`, e ci arrivano con una pull request
([CONTRIBUTING](../CONTRIBUTING.md)). È la strada più semplice, e quella giusta per
cominciare. Un pacchetto che cresce, con i suoi collaboratori e i suoi tempi, può
abitare invece in un repository tuo. Lì decidi tutto tu: chi scrive, quando entra una
modifica, come si organizza il lavoro. Chi installa il pacchetto non vede differenze,
perché l'indice in cui arriva è lo stesso.

1. **Crea un repository pubblico su GitHub** e metti il pacchetto in una cartella che si
   chiama come il suo `id`, fatta esattamente come quelle di `profiles/`:

   ```
   my-repository/
     README.md
     my-dig/
       em-extension.toml
       LICENSE
       CHANGELOG.md
       data/
   ```

   Accanto a quella cartella puoi tenere quello che vuoi: appunti, test, script. Dentro,
   solo il pacchetto. Il repository può anche *essere* il pacchetto, con
   `em-extension.toml` nella radice; in quel caso non può contenere altro che un README,
   una licenza e un changelog.
2. **Controllalo** con lo stesso validatore, dalla radice del repository:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate          # on Windows: .venv\Scripts\activate
   pip install -r https://raw.githubusercontent.com/ExtendedMatrix/em-profiles/main/requirements.txt
   python -m s3dgraphy.extensions validate my-dig
   ```

   I controlli della mappatura e dell'esempio sono quelli del [§4](#4-controllarlo).
   `tools/validate.py` resta qui: guarda i pacchetti di questo repository.
3. **Chiedi che il tuo repository sia ammesso**, con una issue o una pull request in
   [em-extensions](https://github.com/ExtendedMatrix/em-extensions/blob/main/CONTRIBUTING.md#a-package-in-your-own-repository)
   (in inglese). Dici quale repository, quale pacchetto e chi sono i curatori. Decidono
   gli editori.
4. **Pubblica.** Da quel momento alza la versione e porta la modifica sul ramo che hai
   indicato. Circa una volta l'ora l'indice guarda il tuo repository e prepara la pull
   request; quando l'editore la fonde, la versione è pubblicata.

Se il tuo pacchetto è già qui, prima si ammette il nuovo repository, poi una pull request
toglie la cartella da `profiles/`. Un id abita in un posto solo.

Due cose da ricordare. Una versione pubblicata non si riusa mai: qualunque modifica ai
file del pacchetto, anche al suo README, è una versione nuova. E non riscrivere la storia
del ramo, né cancellare il repository: l'indice è fatto a partire da un commit preciso, e
deve poterlo ritrovare.

## 6. Proporre una riga, chiedere una parola

**Una colonna da aggiungere o da correggere** è una pull request al repository in cui
abita il pacchetto (questo, per i pacchetti di `profiles/`), sulla sua mappatura:

1. cambia la voce, e aggiungi una nota con il tuo nome, la data e lo stato;
2. alza la `version` della mappatura (`1.6.x`) e quella del pacchetto (due volte in
   `em-extension.toml`, in testa e in `[data]`, e in `profile.json`): una versione
   pubblicata non si riusa mai;
3. di' nel `CHANGELOG.md` del pacchetto che cosa cambia per chi importa;
4. fai i controlli del [§4](#4-controllarlo) e apri la pull request. La rivedono i
   curatori del pacchetto.

**Un quale, una classe o una relazione che EM non ha** non si inventano in una
mappatura: il controllo li rifiuta, perché nessun altro strumento saprebbe leggerli.
Fai così:

1. lascia la colonna in `excluded_columns`, con una nota che ha `status` `missing` e
   `request` `property` o `class`. I dati restano al sicuro nel tuo database, e la
   domanda resta accanto alla colonna;
2. apri una issue in s3Dgraphy con uno dei suoi due moduli (in inglese),
   [per un quale](https://github.com/ExtendedMatrix/s3Dgraphy/issues/new?template=quale_request.yml) o
   [per una classe o una relazione](https://github.com/ExtendedMatrix/s3Dgraphy/issues/new?template=class_or_relation_request.yml).
   Chiedono la definizione, due o tre valori veri, la classe del CIDOC CRM se la conosci,
   e perché le parole che ci sono non bastano. Che cosa sta in s3Dgraphy è scritto nel suo
   [CONTRIBUTING](https://github.com/ExtendedMatrix/s3Dgraphy/blob/main/CONTRIBUTING.md);
3. decide il responsabile di EM. Quando la parola esiste, la colonna passa da
   `excluded_columns` a `column_mappings`.

Sette qualia di EM sono nati così il 29 dicembre 2026, dalla scheda US di pyArchInit:
fra questi gli inclusi, il modo di formazione e la faccia del muro.

**Una lista di termini** va nei
[vocabolari](https://github.com/ExtendedMatrix/vocabularies/blob/main/CONTRIBUTING.md) se
può servire ad altri. Se è solo tua può viaggiare nel tuo pacchetto, come i materiali di
STARC.

## 7. Che cosa non va in `node.data`

Ogni nodo di un file em.json ha un campo `data`. Viene la tentazione di copiarci dentro
la scheda intera, per non perdere niente. Non farlo: una chiave che EM non dichiara non
la legge nessun altro strumento, qualcuno può ripulirla, e potrebbe non tornare indietro.

Un dato ha un posto suo nel grafo: una proprietà, un nodo, una relazione. Se non ce l'ha,
resta nel tuo database, con la sua nota.

s3Dgraphy non rifiuta queste chiavi, le dice, ogni volta che scrive o legge un em.json e
quando esporta:

```
DATI NON DICHIARATI — 1 chiavi in node.data, su 2 nodi. Dato non dichiarato: nessun
altro strumento lo legge, può essere ripulito altrove e potrebbe non tornare indietro.
  · US · drawer — 2 nodi: 1, 2
```

L'elenco per un grafo è `s3dgraphy.undeclared.undeclared_data(graph)`.

## 8. Andata e ritorno

Una mappatura porta sempre i dati **nel** grafo. Il **ritorno**, dal grafo alla tabella,
esiste oggi per le tabelle di un database di pyArchInit. I fogli di calcolo e i file XML
si leggono soltanto.

Non c'è un secondo elenco da tenere: s3Dgraphy ricava il ritorno dallo stesso file,
rovesciando ogni regola. Ne segue che:

- una colonna che non hai mappato non viene mai toccata;
- un grafo che nessuno ha cambiato non scrive niente;
- quando cambia un valore, si scrive solo la sua cella;
- un valore svuotato nel grafo viene elencato, e si cancella solo se lo chiedi.

Quando correggi una regola, quindi, correggi insieme le due direzioni. Provale su una
copia del database, mai sull'originale:

```python
from s3dgraphy.sync import TableIngestor

report = TableIngestor("pyarchinit_inventario_materiali_mapping").update(
    graph, "sqlite:///copy-of-my-database.sqlite", site="Scavo archeologico", dry_run=True)
print(report.rows, report.matched, report.changes)
```

`dry_run=True` risponde senza scrivere. Su un grafo appena importato `changes` deve essere
vuoto: è la prova migliore che una mappatura possa superare. (`TableIngestor` vuole
`pip install sqlalchemy`. La tabella delle unità torna con `GraphIngestor`.)

## 9. Fotografie, piante e altri file

Il grafo **cita** un file, non lo contiene. I byte vanno nel magazzino di un nodo
StratiGraph (il *bucket* di una stanza), insieme alla scheda che dice da dove vengono:
chi ha fatto il file, quando, con che cosa, sotto quale licenza. La scheda è un record
DTC (la provenienza di un oggetto digitale), nel profilo `em-bucket-dtc/1`.

Una sola richiesta porta l'una e gli altri, prima la scheda:

```
POST /v1/rooms/{room}/objects        multipart: the part `dtc`, then the part `file`
```

La licenza è obbligatoria. Sopra i 64 MiB il file sale a pezzi da `/uploads`, e la scheda
lo segue. La descrizione completa, con un esempio di scheda, è nel manuale del nodo (in
inglese):
[Depositing an object with its story](https://github.com/StratiGraph-ECCCH/stratigraph-server/blob/main/docs/REST-API.md#depositing-an-object-with-its-story).

**Come raggruppare i file.** Un lotto è un atto di acquisizione: lo stesso giorno, lo
stesso autore, lo stesso strumento, lo stesso genere di ripresa. Una campagna
fotogrammetrica è un lotto. Le fotografie e il rilievo a mano sono due, anche se della
stessa mattina, e il nodo rifiuta di mescolarli.

**Come legarli al grafo.**

| Hai | Diventa | Si lega con |
|---|---|---|
| la fotografia o la pianta di uno strato o di un reperto | un documento di quell'unità | `has_documentation` |
| un file collegato a un'unità, una cassetta, un'unità topografica o un documento | una risorsa | `has_linked_resource` |
| un documento che parla di una struttura (unità funzionale) | un documento | `is_referred_to_by` |

Se il database non registra autore, data e licenza di una fotografia (nel database di
esempio di pyArchInit sono vuoti tutti e tre), nessuno potrà ricavarli dopo: deve
dichiararli chi deposita i file.

## Esempio: la scheda US di pyArchInit

**Il pacchetto**: [`profiles/pyarchinit/`](../profiles/pyarchinit/), di soli dati. Una
mappatura per ogni tabella, quattordici in tutto; la prima è
[`pyarchinit_us_mapping.json`](../profiles/pyarchinit/data/mappings/pyarchinit_us_mapping.json),
per la tabella `us_table`. Ogni colonna si apre con la descrizione del campo scritta da
Enzo Cocca, che sviluppa pyArchInit: è quella frase che ha permesso agli altri di
decidere.

L'unità 1 del database di esempio, colonna per colonna:

| Colonna | Nella scheda | Nel grafo |
|---|---|---|
| `us`, `unita_tipo` | 1, US | un'unità stratigrafica |
| `descrizione` | Strato di terra bruna, compatta… | la sua descrizione |
| `d_stratigrafica` | Strato di macerie | la proprietà `definition` |
| `interpretazione` | Livellamento del piano di calpestio. | la descrizione di quella definizione |
| `colore` | Arancione | la proprietà `color`, dalla lista 201.201 |
| `altezza_min`, `altezza_max` | 0.18, 0.42 | **una** proprietà `height`, con i suoi limiti |
| `inclusi` | Ghiaia; Frammenti di laterizio | due proprietà `inclusions` |
| `campioni` | CS-001 | un campione, prelevato dall'unità |
| `quad_par` | Q1 | un luogo, il quadrato della griglia |
| `rapporti` | Copre 2, Copre 8 | due relazioni `overlies` |
| `datazione` | Età contemporanea | niente: lo dice già l'epoca |

Tre cose da impararne.

*Due colonne possono essere un dato solo.* Minimo e massimo sono i limiti di una sola
altezza, e la mappatura lo dice con `range_limit`.

*La stessa colonna può voler dire due cose.* Su uno strato `quad_par` è un quadrato della
griglia; su un muro è la faccia della muratura. La chiave `by_unit_kind` le tiene
distinte.

*Una parola non è un codice.* In `campioni` vanno i codici dei campioni, ma una scheda
dice «Carboni»: è un materiale, non un campione. L'importazione non inventa niente:
lascia la parola nella sua cella e lo dice.

**Le altre tabelle** (reperti, campioni, strutture, documenti, personale…) non sono unità:
una riga è un reperto, una persona, una spesa. Le loro mappature dicono
`"reader": "records"` e legano ogni riga alla sua US con `row_link`. Si importa prima
`us_table`, poi le altre nello stesso grafo, così ogni reperto incontra il suo strato.

**Che cosa resta fuori**, per scelta: codici fiscali, coordinate bancarie, compensi,
malattie. Fatti la stessa domanda sulle persone che stanno nei tuoi dati.

## Esempio: le schede XML di STARC

**Il pacchetto**: [`profiles/starc/`](../profiles/starc/), nove mappature per nove generi
di file XML, curate con The Cyprus Institute. Il caso è un'icona della Natività, con i
suoi esami, i restauri e le istituzioni che la conservano. Guarda
[`derynia_object.json`](../profiles/starc/data/mappings/derynia_object.json).

**Un file XML contiene più generi di scheda.** Questo ne ha tre: l'oggetto, le sue
decorazioni, le sue iscrizioni. La mappatura è quindi un pacchetto di `records`, ciascuno
con il suo `record_path`, e `record_links` dice come sono legati.

| Nell'XML | Nel grafo |
|---|---|
| `MainObjectName` | l'icona, un'entità di patrimonio tangibile (`hdto:HC3`) |
| `IdentificationNumber` | la **chiave** della scheda (`is_key`): gli altri file citano l'icona con questa |
| `OtherNumber/Code` | un identificativo (`crm:E42`), legato con `crm:P1` |
| `ObjectDimensions/Dimensions` | una proprietà per ogni misura, con la sua unità |
| `ObjectExaminations/ObjectExamination` | un nodo per ogni esame (`repeated`), trovato con la sua chiave |

Tre cose da impararne.

*Non tutto è un'unità stratigrafica.* Dove EM ha un tipo suo, usa quello. Dove non ce
l'ha, nomina la classe del CIDOC CRM: il nodo porta quella classe e si disegna con il
glifo della sua famiglia.

*I file si incontrano per chiave.* La stessa istituzione è scritta in due modi in due
file. Un identificativo stabile li riunisce; il nome ne avrebbe fatte due.

*Una mappatura può dichiarare ciò che la fonte non dice*, con `constant`, purché lo
scriva. Qui il nome breve dell'icona, «Nativity», lo dichiara la mappatura, segnato *da
validare* finché il partner non lo conferma.

**Perché STARC porta anche codice.** Le nove mappature sono dati e funzionano da sole. Il
piccolo plugin che le accompagna aggiunge solo comodità: riconosce quale delle nove è un
file XML, e lo importa in un gesto. Comincia senza codice. Se scopri che ti serve, leggi
[em-extensions, CONTRIBUTING](https://github.com/ExtendedMatrix/em-extensions/blob/main/CONTRIBUTING.md)
(in inglese).

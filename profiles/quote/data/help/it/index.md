# Quote — punti quota da sondaggi, mappe e testimonianze

Un **punto quota** è una lettura: una quota con il suo rapporto con l'interfaccia
(il codice PQ del vocabolario *em-spot-height-type*), letta in un documento — un
sondaggio, una mappa storica, una testimonianza («a –3,50 dal piano del nuovo
fabbricato»), una quota di scavo. Nel grafo è un **estrattore** con i valori letti,
la sua **regione** nel mondo quando la riga ha una posizione, e una **USD** con le
quote massima e minima nell'**epoca** della sua categoria.

## Che cosa porta questo pacchetto

| | |
|---|---|
| `vocab/categorie-metro-c.ttl` | le categorie delle tabelle dei carotaggi Metro C (MOD, AL_M, TA, GEO, ST_I, S_A1…) |
| `colors/pq.emc`, `colors/categorie.emc` | i colori dei codici PQ e delle categorie, per concetto |
| `mappings/punti_quota_sondaggi.json` | la mappa della tabella Amba Aradam (un foro per riga, gruppi di colonne ripetuti) |
| `mappings/punti_quota_testimonianze.json` | la mappa dei punti quota del Celio (una fonte per riga, la cronologia come categoria) |

## Dove sta che cosa

| che cosa | dove | perché |
|---|---|---|
| estrattore, regione, quote, epoca a cui si riferisce, campagna; l'import mappato generico; la resa a cerchietti o estrusi | il **nucleo** (s3Dgraphy, EMStudio) | è la grammatica: vale per ogni comunità |
| il vocabolario dei tipi PQ | **ExtendedMatrix/vocabularies** (`em-spot-height-type`) | serve a più comunità: il pacchetto lo cita, non lo copia |
| le categorie Metro C, i colori, le mappe d'esempio | **questo pacchetto** | sono di una comunità: un'altra porta le sue senza toccare il nucleo |
| definizioni (estrattore con `spot_height`, combinatore con `interpolation`, USV/s, proprietà `palaeosurface`), connessioni, interrogazioni del grafo (paleosuperficie di un'epoca, carote, campagne, anomalie), regole visive dichiarative (rampe, rese), validazione strutturale (`paleosurface.check`), il puntatore al vocabolario PQ, l'RDF; i risultati sono **risorse** (DEM, curve, mesh, carta degli interri: gis_layer o proxy con la loro DTC) | il **nucleo**, `s3dgraphy.paleosurface` | è la lingua: chi legge un grafo deve capirlo senza il plugin |
| l'algoritmo e tutto ciò che produce o legge numeri su griglie: spline regolarizzata in tensione, IDW, validazione incrociata, calibrazione della tensione, griglie e ricampionamento, lettura/scrittura di raster, curve e classi, triangolazione della mesh, spessori fra due superfici | il **plugin** del pacchetto: `code/quote_core` (libreria pura: solo numpy, nessun s3dgraphy, importabile da sola come `geofisica_core`) | è calcolo: cambia con il metodo, non con la lingua |
| la lettura delle tabelle Metro C (categorie, colonne, proposte di epoca) e la scrittura nel grafo di ciò che il calcolo produce | il **plugin** del pacchetto: `code/quote` (adattatori: `quote.boreholes`, `quote.paleo`, i comandi `quote.*`) | lega il calcolo alla grammatica, con gli scrittori del nucleo |
| la scena (griglie ridotte per il disegno, colori dei vertici, la vista della carta degli interri) | **EMStudio** (il ponte) | è un bisogno di uno strumento |

## Il plugin (MICRO-PT17)

Il codice del pacchetto (`code/`, GPL-3.0-or-later) ha due strati:

- **`quote_core`** — la libreria pura: interpolazione (RST in tensione, normalizzazione GRASS, IDW), validazione incrociata, calibrazione della tensione, griglie, raster ASCII, classi, triangoli. Solo numpy; si importa e si prova senza s3Dgraphy.
- **`quote`** — gli adattatori: leggono e scrivono il grafo con la grammatica del nucleo (`s3dgraphy.paleosurface.declare_interpolation`, `declare_output`, `attach_mesh`, `declare_burial_map`…) e dichiarano i comandi `quote.interpolate`, `quote.calibrate`, `quote.dem`, `quote.contours`, `quote.mesh`, `quote.burial`, `quote.attgeo`.

EMStudio lo usa dal ponte: il pacchetto installato (o la cartella di sviluppo dei plugin). Senza il plugin la paleosuperficie si **legge** — le superfici, le carte, le DTC già nel grafo — ma non si **calcola**: le rotte di calcolo rispondono 501 e lo dicono in italiano e in inglese.

## Importare

In EMStudio: *File ▸ Importa ▸ Tabella con mappatura*, «Punti quota». Si sceglie la
tabella (xlsx, csv, ods, dbf, shp di punti) e una mappa; l'editor mostra i gruppi di
colonne, la tabella **categoria → epoca** (si conferma o si cambia: nessuna epoca è
indovinata), l'anteprima delle prime righe e, dopo l'import, il rapporto.

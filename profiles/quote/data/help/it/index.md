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
| spline in tensione, DEM, curve, carta degli interri | il **plugin** del pacchetto (MICRO-PT17) | sono calcoli fuori dall'insieme chiuso di SPEC §5.4 |

## Importare

In EMStudio: *File ▸ Importa ▸ Tabella con mappatura*, «Punti quota». Si sceglie la
tabella (xlsx, csv, ods, dbf, shp di punti) e una mappa; l'editor mostra i gruppi di
colonne, la tabella **categoria → epoca** (si conferma o si cambia: nessuna epoca è
indovinata), l'anteprima delle prime righe e, dopo l'import, il rapporto.

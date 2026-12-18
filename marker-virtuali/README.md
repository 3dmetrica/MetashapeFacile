# Marker virtuali per un fotopiano dritto (Metashape Professional)

Script del video di Metashape Facile "Fotopiano dritto con i marker virtuali" ([guarda il video](https://youtu.be/YGyuCbEjytQ)).

## marker_virtuali.py · cosa cambiare per il tuo progetto

Lo script crea quattro marker virtuali (H1, H2, V1, V2) sul piano di una facciata, partendo dai target misurati. Poi il fotopiano si fa con Build Orthomosaic, proiezione Planar, piano definito dai Markers: asse orizzontale H1 → H2, asse verticale V1 → V2 (dal basso verso l'alto), verticale come asse principale.

Verificato con Agisoft Metashape Professional 2.3.2.

## Prima di usarlo

- Serve **Metashape Professional**: la Standard non ha lo scripting Python.
- Il chunk deve essere **georeferenziato in metri**, con un sistema proiettato (UTM, Gauss-Boaga) o locale. Con latitudine e longitudine i calcoli in pianta non funzionano; senza georeferenziazione manca la verticale vera.
- Servono **marker reali misurati** sulla facciata: i marker virtuali si costruiscono da quelli.
- Le foto devono essere **da un solo lato del muro**: lo script capisce da che parte si trova il muro guardando dove sono le fotocamere.
- Crea i marker **dopo l'ultimo Optimize**.

## Le sole righe da cambiare

Tutto quello che devi cambiare si trova nel blocco **DA CAMBIARE PER IL TUO PROGETTO**, in testa allo script. Il resto non va toccato.

| N. | Variabile | Cosa metterci | Attenzione |
| --- | --- | --- | --- |
| 1 | `TARGET` | I tuoi punti misurati sulla facciata: nome, Est, Nord, quota, in metri | Almeno 3, distribuiti su tutta la lunghezza; solo punti di quella facciata. Li copi dal pannello Reference |
| 2 | `PRIMO` | Il nome del target all'estremo sinistro, guardando la facciata da fuori | Se metti quello di destra, il fotopiano si guarda da dentro (esce vuoto o capovolto) |
| 3 | `OFFSET` | La distanza tra la linea dei target e il muro, in metri | 0 se i target sono incollati sul muro. Sposta solo lo zero delle coordinate, non l'immagine |
| 4 | `QUOTA_H` | La quota dell'asse orizzontale, un numero tondo vicino alla base | Nel fotopiano la quota vera è Y + QUOTA_H |
| 4 | `QUOTA_V1`, `QUOTA_V2` | Base e cima dell'asse verticale | Basta che siano diverse; meglio dentro l'altezza dell'edificio |
| 5 | `PREFISSO` | Una sigla per facciata | Se nel chunk hai più facciate, evita di sovrascrivere i marker |

## Come si lancia

1. Apri il progetto e rendi attivo il chunk della facciata.
2. Menu Tools, voce Run Script, scegli `marker_virtuali.py`.
3. Nel pannello Console leggi gli scarti dei target dalla retta e le coordinate dei quattro marker.
4. Nel pannello Reference controlla i marker con il prefisso scelto: spunta tolta, errore zero.
5. Se rilanci lo script, i marker con lo stesso prefisso vengono sostituiti.

## Lo script

Il file è [`marker_virtuali.py`](marker_virtuali.py), in questa cartella.

## Cosa fa la parte che non tocchi

1. Calcola in pianta la retta che passa più vicino a tutti i target (regressione ortogonale): è la direzione media del muro.
2. Orienta la retta dal target `PRIMO` verso l'altro estremo.
3. Capisce da che parte si trova il muro: dalla parte opposta alle fotocamere.
4. Sposta la retta di `OFFSET` verso il muro e stampa lo scarto di ogni target.
5. Mette H1 e H2 sulla retta, all'altezza del primo e dell'ultimo target, a `QUOTA_H`; V1 e V2 sulla verticale di H1, a `QUOTA_V1` e `QUOTA_V2`.
6. Crea i marker nella posizione calcolata, scrive le coordinate nel Reference e toglie la spunta: servono solo a definire il piano, non entrano nella georeferenziazione.

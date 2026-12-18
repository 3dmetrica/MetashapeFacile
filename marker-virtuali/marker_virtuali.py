# -*- coding: utf-8 -*-
import math
import sys
import Metashape

# =========================================================================
# >>>>>>>>>>>>>>>>>>>>   DA CAMBIARE PER IL TUO PROGETTO   <<<<<<<<<<<<<<<<<<
# =========================================================================

# [1] TARGET - i tuoi punti misurati sulla facciata (solo quella facciata)
#     formato: ("nome", Est, Nord, quota)  in metri, nel sistema del chunk
#     almeno 3 punti, distribuiti su tutta la lunghezza del fronte
TARGET = [
    ("21", 566150.862, 4883994.099, 2.035),   # <-- sostituisci con i tuoi
    ("22", 566148.453, 4883995.684, 3.003),
    ("23", 566145.802, 4883997.986, 3.760),
    ("24", 566140.627, 4884002.241, 1.912),
    ("25", 566138.894, 4884003.942, 3.048),
    ("26", 566134.986, 4884007.419, 2.233),
    ("27", 566133.433, 4884008.682, 3.111),
]

# [2] PRIMO - nome del target all'estremo SINISTRO, guardando la facciata da fuori
#     se metti quello di destra, il fotopiano si guarda da dentro
PRIMO = "21"        # <-- cambia

# [3] OFFSET - metri tra la linea dei target e la superficie del muro
#     0 se i target sono incollati sul muro; altrimenti misuralo sulla nuvola
OFFSET = 0.065      # <-- cambia

# [4] QUOTE - in metri, nel sistema del chunk
QUOTA_H = 3.00      # <-- quota dell'asse orizzontale: un numero tondo vicino alla base
                    #     nel fotopiano: quota vera = Y + QUOTA_H
QUOTA_V1 = 2.00     # <-- base dell'asse verticale
QUOTA_V2 = 22.00    # <-- cima dell'asse verticale (basta che sia diversa da QUOTA_V1)

# [5] PREFISSO - una sigla per facciata, se nel chunk ne hai piu' di una
PREFISSO = "MI_"    # <-- cambia (es. "NORD_", "EST_")

# =========================================================================
# >>>>>>>>>>>>>>>   DA QUI IN GIU' NON SERVE TOCCARE NIENTE   <<<<<<<<<<<<<<
# =========================================================================


def retta_regressione(punti):
    """Retta di regressione ortogonale in pianta: centroide e direzione (versore)."""
    n = len(punti)
    ce = sum(p[0] for p in punti) / n
    cn = sum(p[1] for p in punti) / n
    sxx = sum((p[0] - ce) ** 2 for p in punti)
    syy = sum((p[1] - cn) ** 2 for p in punti)
    sxy = sum((p[0] - ce) * (p[1] - cn) for p in punti)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)   # direzione di massima dispersione
    return (ce, cn), (math.cos(ang), math.sin(ang))


def main():
    # 1. progetto e chunk
    if len(sys.argv) > 1 and sys.argv[1].lower().endswith(".psx"):
        doc = Metashape.Document()
        doc.open(sys.argv[1])
    else:
        doc = Metashape.app.document
    chunk = doc.chunk
    crs = chunk.crs
    print("Chunk:", chunk.label, "| sistema:", crs.name)

    # 2. retta di regressione dei target in pianta
    pianta = [(e, n) for _, e, n, _ in TARGET]
    (ce, cn), (de, dn) = retta_regressione(pianta)
    # verso dell'asse: dal PRIMO target verso l'altro estremo
    primo = next(t for t in TARGET if t[0] == PRIMO)
    if (primo[1] - ce) * de + (primo[2] - cn) * dn > 0:
        de, dn = -de, -dn
    ne, nn = -dn, de                       # normale alla retta, in pianta

    # 3. da che parte e' il muro? Dalla parte opposta alle fotocamere.
    lato_camere = 0.0
    for cam in chunk.cameras:
        if cam.transform is None:
            continue
        c = crs.project(chunk.transform.matrix.mulp(cam.center))
        lato_camere += (c.x - ce) * ne + (c.y - cn) * nn
    if lato_camere > 0:                   # la normale guarda le fotocamere: la giro
        ne, nn = -ne, -nn                 # ora (ne, nn) punta verso il muro
    ce, cn = ce + OFFSET * ne, cn + OFFSET * nn

    scarti = [(e - ce) * ne + (n - cn) * nn + OFFSET for _, e, n, _ in TARGET]
    media = sum(scarti) / len(scarti)
    dev = math.sqrt(sum((s - media) ** 2 for s in scarti) / len(scarti))
    print("Scarti dei target dalla retta (m):",
          ", ".join("%s %+.3f" % (t[0], s) for t, s in zip(TARGET, scarti)))
    print("Deviazione standard degli scarti: %.3f m" % dev)

    # 4. estremi del fronte: proiezione dei target sulla retta
    ascisse = [(e - ce) * de + (n - cn) * dn for _, e, n, _ in TARGET]
    s1, s2 = min(ascisse), max(ascisse)
    h1 = (ce + s1 * de, cn + s1 * dn)
    h2 = (ce + s2 * de, cn + s2 * dn)
    azimut = math.degrees(math.atan2(de, dn)) % 360
    print("Asse X: azimut %.2f gradi, lunghezza H1-H2 %.3f m" % (azimut, s2 - s1))

    marker_nuovi = [
        ("H1", h1[0], h1[1], QUOTA_H),
        ("H2", h2[0], h2[1], QUOTA_H),
        ("V1", h1[0], h1[1], QUOTA_V1),
        ("V2", h1[0], h1[1], QUOTA_V2),
    ]

    # 5. creazione dei marker: coordinate di progetto -> coordinate interne del chunk
    T = chunk.transform.matrix.inv()
    for nome, e, n, q in marker_nuovi:
        label = PREFISSO + nome
        for m in [m for m in chunk.markers if m.label == label]:
            chunk.remove(m)                       # se lo script gira due volte
        v = Metashape.Vector([e, n, q])
        m = chunk.addMarker(T.mulp(crs.unproject(v)))
        m.label = label
        m.reference.location = v
        m.reference.enabled = False               # non entra nella georeferenziazione
        print("%-6s %.3f %.3f %.3f" % (label, e, n, q))

    if len(sys.argv) > 1 and sys.argv[1].lower().endswith(".psx"):
        doc.save()
    print("Fatto: 4 marker virtuali creati.")


main()

from logic import *
from dataclasses import replace

ALGORITMI = {
    "FFD după volum": {
        "cheie": lambda c: c.volum,
        "descriere": "Sortează cutiile descrescător după volum (lățime × lungime × înălțime), "
                     "deci cele mai mari intră primele.",
        "avantaj": "Cutiile mari sunt cele mai greu de plasat, iar cele mici umplu golurile rămase.",
        "limita": "Ignoră greutatea: cutii mari și ușoare pot ocupa loc înaintea unora grele.",
    },
    "FFD după greutate": {
        "cheie": lambda c: c.greutate,
        "descriere": "Sortează cutiile descrescător după greutate, deci cele mai grele intră primele.",
        "avantaj": "Cutiile grele ajung jos și în fundul camionului, ceea ce ajută la stabilitate "
                   "și la respectarea limitei de greutate de deasupra.",
        "limita": "Nu ține cont de dimensiuni, deci pot rămâne goluri între cutii.",
    },
    "FFD după înălțime": {
        "cheie": lambda c: c.inaltime,
        "descriere": "Sortează cutiile descrescător după înălțime, deci cele mai înalte intră primele.",
        "avantaj": "Cutiile de aceeași înălțime tind să formeze straturi uniforme.",
        "limita": "Poate lăsa cutii late și joase la final, greu de așezat.",
    },
    "FFD după suprafața bazei": {
        "cheie": lambda c: c.latime * c.lungime,
        "descriere": "Sortează cutiile descrescător după suprafața bazei (lățime × lungime).",
        "avantaj": "Bazele mari acoperă podeaua întâi, deci formează un strat stabil.",
        "limita": "O cutie în picioare își schimbă baza, iar sortarea folosește dimensiunile inițiale.",
    },
}


def ffd(camion, cutii , cheie = None):
    if cheie is None:
        cheie = lambda c:c.volum
    placements = []
    neincarcate = []
    puncte = [(0, 0, 0)]
    greutate_curenta = 0
    normale = [c for c in cutii if c.tipul != TipColet.FRAGIL]
    fragile = [c for c in cutii if c.tipul == TipColet.FRAGIL]

    normale = sorted(normale, key=cheie, reverse=True)
    fragile = sorted(fragile, key=cheie, reverse=True)

    cutii_sortate = normale + fragile
    for cutie in cutii_sortate:
        if greutate_curenta + cutie.greutate > camion.greutate_max:
            neincarcate.append(cutie)
            continue
        plasata = False
        puncte.sort(key=lambda pt: (pt[2], pt[1], pt[0]))
        for (x, y, z) in puncte:
            for (dx, dy, dz) in sorted(rotatii(cutie), key=lambda r: r[2]):
                p = Placement(cutie, x, y, z, dx, dy, dz, len(placements) + 1)
                if incape(camion, p, placements) and are_suport(p, placements) and respecta_greutatea_deasupra(p,placements):
                    greutate_curenta +=cutie.greutate
                    placements.append(p)
                    puncte.append((p.x+p.dim_x,p.y,p.z))
                    puncte.append((p.x,p.y+p.dim_y,p.z))
                    puncte.append((p.x,p.y,p.z+p.dim_z))
                    plasata = True
                    break
            if plasata:
                break
        if not plasata:
            neincarcate.append(cutie)
            
    return placements, neincarcate

def ordine_incarcare(placements):
    sortate = sorted(placements, key=lambda p: (p.y, p.z, p.x))
    rezultat = []
    for numar, p in enumerate(sortate, start=1):
        p_nou = replace(p, ordine=numar )
        rezultat.append(p_nou)
    return rezultat

def gaseste_loc(camion, cutie, placements):
    if sum(q.box.greutate for q in placements) + cutie.greutate > camion.greutate_max:
        return None
    puncte = [(0, 0, 0)]
    for p in placements:
        puncte.append((p.x + p.dim_x, p.y, p.z))
        puncte.append((p.x, p.y + p.dim_y, p.z))
        puncte.append((p.x, p.y, p.z + p.dim_z))
    puncte.sort(key=lambda pt: (pt[2], pt[1], pt[0]))
    for (x, y, z) in puncte:
        for (dx, dy, dz) in sorted(rotatii(cutie), key=lambda r: r[2]):
            p = Placement(cutie, x, y, z, dx, dy, dz, len(placements) + 1)
            if incape(camion, p, placements) and are_suport(p, placements) and respecta_greutatea_deasupra(p,placements):
                return p
    return None

def calculeaza_matrici(camion, placements, total_cutii):
    
    volum_cutii = sum(p.box.volum for p in placements)
    volum_camion = camion.latime * camion.lungime * camion.inaltime
    umplere = volum_cutii / volum_camion * 100
    
    greutate = sum(p.box.greutate for p in placements)
    
    return {
    "umplere": umplere,
    "greutate": greutate,
    "incarcate": len(placements),
    "neincarcate": total_cutii - len(placements),
    }


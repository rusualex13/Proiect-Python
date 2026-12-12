from dataclasses import dataclass
from enum import Enum
from itertools import permutations

class TipColet(Enum):
    NORMAL = "normal"
    FRAGIL = "fragil"
    PALET = "palet"
    
@dataclass(frozen=True) # te ajuta sa fie protejata sa nu fie modificata doar cum vrei tu
class Box:
    id: int
    nume: str
    greutate: float
    latime: float
    lungime: float
    inaltime: float
    tipul: TipColet = TipColet.NORMAL
    rotatii_permise : bool =True
    greutate_max_deasupra : float = float("inf") #ex 200 deasupra
    
    @property
    def volum(self) -> float:
        return self.latime* self.lungime * self.inaltime
    
@dataclass(frozen=True)
class Camion:
    id: int
    nume: str
    latime: float
    lungime: float
    inaltime: float
    greutate_max: float
    
@dataclass(frozen=True)
class Placement:
    box: Box
    x:float
    y:float
    z:float
    dim_x : float
    dim_y : float
    dim_z :float
    ordine:int

def valideaza(camion,placements):
    
    lista_erori = []
    
    for p in placements:
        if not are_suport(p,placements):
            lista_erori.append(f"Cutia {p.box.nume} sta in aer")
    
    for p in placements:
        if greutate_deasupra(p,placements)> p.box.greutate_max_deasupra:
            lista_erori.append(f"Depaseste greutatea cutii {p.box.nume}")
    
    for p in placements:
        if not p.box.rotatii_permise:
            if p.dim_x != p.box.latime or p.dim_y != p.box.lungime or p.dim_z != p.box.inaltime:
                    lista_erori.append(f"Nu corespunde {p.box.nume}")
    for p in placements:
        if iese_din_camion(camion, p):
            lista_erori.append(f"Cutia {p.box.nume} (id {p.box.id}) iese din camion")
    
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            if se_suprapune(placements[i], placements[j]):
                lista_erori.append(
                f"Cutia {placements[i].box.nume} se suprapune cu cutia {placements[j].box.nume}"
            )
                
    greutate_totala = 0
    for p in placements:
         greutate_totala += p.box.greutate
    if(greutate_totala > camion.greutate_max):
        lista_erori.append("Depaseste greutatea camionului")
    
    
    return lista_erori

def se_suprapune(p1,p2):
    suprapune_x = p1.x < p2.x + p2.dim_x and p2.x < p1.x + p1.dim_x
    suprapune_y = p1.y < p2.y + p2.dim_y and p2.y < p1.y + p1.dim_y
    suprapune_z = p1.z < p2.z + p2.dim_z and p2.z < p1.z + p1.dim_z
    
    return suprapune_x and suprapune_y and suprapune_z

def este_deasupra(p1,p2):
    deasupra_x = p1.x < p2.x + p2.dim_x and p2.x < p1.x + p1.dim_x
    deasupra_y = p1.y < p2.y + p2.dim_y and p2.y < p1.y + p1.dim_y
    pe_nivelul_potrivit = p1.z == p2.z + p2.dim_z
    return deasupra_x and deasupra_y and pe_nivelul_potrivit
    
def rotatii(box):
    if not box.rotatii_permise:
        return[(box.latime,box.lungime,box.inaltime)]
    return set(permutations((box.latime,box.lungime,box.inaltime)))

def iese_din_camion(camion,p):
    return(p.x<0 or p.x+p.dim_x>camion.latime 
           or p.y<0 or p.y+p.dim_y>camion.lungime
           or p.z <0 or p.z+p.dim_z>camion.inaltime)
    
def incape(camion,p,placements):
    if iese_din_camion(camion,p):
        return False
    for alta in placements:
        if se_suprapune(p, alta):
            return False
    return True

def are_suport(p, placements):
    if p.z == 0:
        return True
    for alta in placements:
        if este_deasupra(p, alta):
            return True
    return False

def respecta_greutatea_deasupra(p, placements):
    toate = placements + [p]
    for jos in placements:
        if greutate_deasupra(jos,toate) > jos.box.greutate_max_deasupra:
            return False
    return True

def greutate_deasupra(jos,placements):
    total = 0
    for q in placements:
        if este_deasupra(q,jos):
            total +=q.box.greutate + greutate_deasupra(q,placements)
    return total
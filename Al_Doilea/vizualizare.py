import plotly.graph_objects as go

# Triunghiurile unei cutii (indici în lista celor 8 colțuri); aceleași pentru orice cutie
I = [0, 0, 4, 4, 0, 0, 3, 3, 1, 1, 0, 0]
J = [1, 2, 5, 6, 1, 5, 2, 6, 2, 6, 3, 7]
K = [2, 3, 6, 7, 5, 4, 6, 7, 6, 5, 7, 4]

# Muchiile unei cutii (perechi de colțuri)
MUCHII = [(0, 1), (1, 2), (2, 3), (3, 0),    # baza
          (4, 5), (5, 6), (6, 7), (7, 4),    # sus
          (0, 4), (1, 5), (2, 6), (3, 7)]    # verticale


def colturi(x, y, z, dx, dy, dz):
    """Returnează listele xs, ys, zs cu cele 8 colțuri ale unei cutii."""
    xs = [x, x+dx, x+dx, x,    x, x+dx, x+dx, x]
    ys = [y, y, y+dy, y+dy,    y, y, y+dy, y+dy]
    zs = [z, z, z, z,    z+dz, z+dz, z+dz, z+dz]
    return xs, ys, zs


def deseneaza(camion, placements,pas= None):
    fig = go.Figure()
    # 1. Cutiile
    for p in placements:
        if pas != None and p.ordine>pas:
            continue
        xs, ys, zs = colturi(p.x, p.y, p.z, p.dim_x, p.dim_y, p.dim_z)
        culoare = "blue" if pas == p.ordine else None
        fig.add_trace(go.Mesh3d(
            x=xs, y=ys, z=zs, i=I, j=J, k=K,
            opacity=0.6, name=p.box.nume,
            hovertext=f"{p.box.nume} | ordine {p.ordine} | {p.box.greutate} kg",
            hoverinfo="text", color=culoare))
    # 2. Camionul: fața aproape transparentă
    cxs, cys, czs = colturi(0, 0, 0, camion.latime, camion.lungime, camion.inaltime)
    fig.add_trace(go.Mesh3d(
        x=cxs, y=cys, z=czs, i=I, j=J, k=K,
        opacity=0.03, color="gray", name="Camion", hoverinfo="skip"))

    # 3. Camionul: muchiile negre
    lx, ly, lz = [], [], []
    for a, b in MUCHII:
        lx += [cxs[a], cxs[b], None]
        ly += [cys[a], cys[b], None]
        lz += [czs[a], czs[b], None]
    fig.add_trace(go.Scatter3d(
        x=lx, y=ly, z=lz, mode="lines",
        line=dict(color="black", width=5),
        name="Contur camion", hoverinfo="skip"))

    # 4. Aspect: scară egală pe cele 3 axe, cu etichete
    fig.update_layout(
        scene=dict(aspectmode="data",
                   xaxis_title="Lățime",
                   yaxis_title="Lungime (fundul camionului la 0)",
                   zaxis_title="Înălțime"),
        showlegend=False)

    return fig
import streamlit as st
from logic import Placement, rotatii, iese_din_camion, se_suprapune, are_suport,respecta_greutatea_deasupra
from vizualizare import deseneaza
from algoritmi import gaseste_loc

if "camion" not in st.session_state or "cutii" not in st.session_state:
    st.warning("Salvează camionul și cutiile pe pagina 1")
    st.stop()

camion = st.session_state["camion"]
cutii = st.session_state["cutii"]

if "plasari_client" not in st.session_state:
    st.session_state["plasari_client"] = []
plasari = st.session_state["plasari_client"]

id_puse = {p.box.id for p in plasari}
ramase = [c for c in cutii if c.id not in id_puse]

zona_controale = st.container()
zona_desen = st.container()


with zona_desen:
    st.plotly_chart(deseneaza(camion, plasari), use_container_width=True)


with zona_controale:
    if not ramase:
        st.success("Toate cutiile sunt puse")
        if st.button("Șterge ultima cutie"):
            plasari.pop()
            st.rerun()
        st.stop()

    cutia = st.selectbox("Alege cutia", ramase, format_func=lambda c: c.nume)

    orientari = sorted(rotatii(cutia))
    orientare = st.selectbox("Orientare", orientari,
                             format_func=lambda o: f"{o[0]} × {o[1]} × {o[2]}")

    col_x, col_y, col_z = st.columns(3)
    with col_x:
        poz_x = st.number_input("Poziția x", min_value=0.0, step=1.0)
    with col_y:
        poz_y = st.number_input("Poziția y", min_value=0.0, step=1.0)
    with col_z:
        poz_z = st.number_input("Poziția z", min_value=0.0, step=1.0)

    c1, c2, c3 = st.columns(3)
    with c1:
        buton_pune = st.button("Pune cutia")
    with c2:
        buton_sterge = st.button("Șterge ultima cutie")
    with c3:
        buton_auto = st.button("Adaugă automat o cutie")

    if buton_pune:
        placement = Placement(cutia, poz_x, poz_y, poz_z,
                              orientare[0], orientare[1], orientare[2],
                              len(plasari) + 1)
        conflict = None
        for alta in plasari:
            if se_suprapune(placement, alta):
                conflict = alta
                break

        greutate_noua = sum(q.box.greutate for q in plasari) + cutia.greutate

        if iese_din_camion(camion, placement):
            st.error("Cutia iese din camion")
        elif conflict is not None:
            st.error(f"Se suprapune cu {conflict.box.nume}")
        elif not are_suport(placement, plasari):
            st.error("Cutia stă în aer: pune-o pe podea (z = 0) sau exact pe înălțimea de sus a altei cutii")
        elif greutate_noua > camion.greutate_max:
            st.error("Depășește greutatea maximă a camionului")
        elif not respecta_greutatea_deasupra(placement,plasari):
            st.error("Depășește greutatea suportată de cutia de dedesubt")
        else:
            plasari.append(placement)
            st.rerun()

    if buton_sterge:
        if plasari:
            plasari.pop()
            st.rerun()
        else:
            st.warning("Camionul e gol")

    if buton_auto:
        loc = gaseste_loc(camion, cutia, plasari)
        if loc is None:
            st.error("Nu am găsit loc pentru această cutie")
        else:
            plasari.append(loc)
            st.rerun()
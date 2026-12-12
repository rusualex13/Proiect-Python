import random
import streamlit as st
from logic import Camion, Box, valideaza
from algoritmi import ffd, ordine_incarcare
from vizualizare import deseneaza
import pandas as pd
from date import tabel_la_cutii

st.set_page_config(page_title="Încărcare camion", layout="wide")
st.title("Planificator de încărcare")


col1, col2 = st.columns([1, 2 ])

# ---------- Coloana stângă: datele de intrare ----------
with col1:
    st.header("Camion")
    nume = st.text_input("Nume", value="Camion 1")
    latime = st.number_input("Lățime", min_value=1.0, value=240.0)
    lungime = st.number_input("Lungime", min_value=1.0, value=600.0)
    inaltime = st.number_input("Înălțime", min_value=1.0, value=250.0)
    greutate_max = st.number_input("Greutate maximă (kg)", min_value=1.0, value=5000.0)

    st.header("Cutii (test)")
    nr_cutii = st.number_input("Număr de cutii", min_value=1, value=100)
    
    st.header("Cutii introduse de client")

    tabel_initial = pd.DataFrame([
        {
            "nume": "Cutie mica",
            "bucati": 10,
            "greutate": 5.0,
            "latime": 50.0,
            "lungime": 40.0,
            "inaltime": 30.0,
            "tipul": "normal",
            "rotatii_permise" : True,
            "greutate_max_deasupra" : 200
        },
        {
            "nume": "Cutie mare",
            "bucati": 5,
            "greutate": 10.0,
            "latime": 80.0,
            "lungime": 60.0,
            "inaltime": 50.0,
            "tipul": "normal",
            "rotatii_permise" : True,
            "greutate_max_deasupra" : 200
        }
    ])

    tabel = st.data_editor(
    tabel_initial,
    num_rows="dynamic",
    use_container_width=True,
    key="tabel_cutii",
    column_config={
        "tipul": st.column_config.SelectboxColumn(
            "tipul", options=["normal", "fragil", "palet"], required=True
        )
    },
)
    c1,c2 = st.columns(2)
    with c1:
        buton_ffd = st.button("Rulează FFD")
    with c2:
        buton_ffd_manual = st.button("FFD cu cutiile alese de tine")
    
    button_salveaza  = st.button("Salveaza camionul si cutiile")
    


camion = Camion(1, nume, latime, lungime, inaltime, greutate_max)

if buton_ffd:
    random.seed(1)
    cutii = [Box(i, f"Cutia{i}", random.randint(5, 40),
                 random.randint(30, 80), random.randint(30, 80), random.randint(20, 60))
             for i in range(1, nr_cutii + 1)]
    placements, neincarcate = ffd(camion, cutii)
    placements = ordine_incarcare(placements)
    st.session_state["rezultat"] = (camion, placements, neincarcate)
    



if button_salveaza:
    cutii , avertismente = tabel_la_cutii(tabel)
    for msg in avertismente:
        st.warning(msg)
    if not cutii:
        st.warning("Nu s-a putut salva")
    else:
        st.session_state["plasari_client"] = []
        st.session_state["camion"] = camion
        st.session_state["cutii"] = cutii
        st.success("Camionul și cutiile au fost salvate")

if buton_ffd_manual:
    cutii, avertismente = tabel_la_cutii(tabel)
    for msg in avertismente:
        st.warning(msg)

    if not cutii:
        st.warning("Nu există cutii valide de încărcat.")
    else:
        placements, neincarcate = ffd(camion, cutii)
        placements = ordine_incarcare(placements)
        st.session_state["rezultat"] = (camion, placements, neincarcate)
# ---------- Coloana dreaptă: rezultatul ----------
with col2:
    if "rezultat" not in st.session_state:
        st.info("Completează datele și apasă „Rulează FFD”.")
    else:
        camion_r, placements, neincarcate = st.session_state["rezultat"]

        if len(placements) == 0:
            st.warning("Nicio cutie nu a încăput în camion.")
        else:
            volum_cutii = sum(p.box.volum for p in placements)
            volum_camion = camion_r.latime * camion_r.lungime * camion_r.inaltime
            greutate = sum(p.box.greutate for p in placements)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Umplere", f"{volum_cutii / volum_camion * 100:.1f}%")
            m2.metric("Încărcate", len(placements))
            m3.metric("Neîncărcate", len(neincarcate))
            m4.metric("Greutate", f"{greutate:.0f} / {camion_r.greutate_max:.0f} kg")

            erori = valideaza(camion_r, placements)
            if erori:
                st.error(erori)

            pas = st.slider("Pasul de încărcare", 1, len(placements), len(placements))
            curenta = next(p for p in placements if p.ordine == pas)
            st.write(f"Pasul {pas}: **{curenta.box.nume}** la poziția "
                     f"({curenta.x}, {curenta.y}, {curenta.z})")

            fig = deseneaza(camion_r, placements, pas)
            st.plotly_chart(fig, use_container_width=True)
            

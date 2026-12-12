import streamlit as st
from vizualizare import deseneaza
from algoritmi import ffd, ordine_incarcare, calculeaza_matrici, ALGORITMI
from logic import valideaza


if "camion" not in st.session_state or "cutii" not in st.session_state:
    st.warning("Salvează camionul și cutiile pe pagina 1")
    st.stop()

camion = st.session_state["camion"]
cutii = st.session_state["cutii"]
plasari = st.session_state.get("plasari_client", [])

st.title("Comparație")
st.caption("Descrierea fiecărui algoritm o găsești pe pagina „Algoritmi”.")

ales = st.selectbox("Alege algoritmul", list(ALGORITMI.keys()))

if st.button("Compara"):
    placements_ffd, neincarcate_ffd = ffd(camion, cutii, ALGORITMI[ales]["cheie"])
    placements_ffd = ordine_incarcare(placements_ffd)
    st.session_state["rezultat_ffd"] = placements_ffd
    st.session_state["algoritm_ales"] = ales

if "rezultat_ffd" in st.session_state:
    placements_ffd = st.session_state["rezultat_ffd"]
    nume_algoritm = st.session_state["algoritm_ales"]

    m_client = calculeaza_matrici(camion, plasari, len(cutii))
    m_ffd = calculeaza_matrici(camion, placements_ffd, len(cutii))
    diferenta_noastra = m_ffd["umplere"] - m_client["umplere"]
    diferenta_client = m_client["umplere"] - m_ffd["umplere"]

    erori = valideaza(camion, placements_ffd)
    if erori:
        st.error(erori)

    c1, c2 = st.columns(2)

    with c1:
        st.header("Varianta ta")
        a, b = st.columns(2)
        a.metric("Umplere", f"{m_client['umplere']:.1f}%", delta=f"{diferenta_client:.1f} puncte")
        b.metric("Greutate", f"{m_client['greutate']:.0f} / {camion.greutate_max:.0f} kg")
        a.metric("Încărcate", m_client["incarcate"])
        b.metric("Neîncărcate", m_client["neincarcate"])
        st.plotly_chart(deseneaza(camion, plasari), use_container_width=True)

    with c2:
        st.header(f"{nume_algoritm}")
        a, b = st.columns(2)
        a.metric("Umplere", f"{m_ffd['umplere']:.1f}%", delta=f"{diferenta_noastra:.1f} puncte")
        b.metric("Greutate", f"{m_ffd['greutate']:.0f} / {camion.greutate_max:.0f} kg")
        a.metric("Încărcate", m_ffd["incarcate"])
        b.metric("Neîncărcate", m_ffd["neincarcate"])
        st.plotly_chart(deseneaza(camion, placements_ffd), use_container_width=True)
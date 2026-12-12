import streamlit as st
from algoritmi import ALGORITMI

st.title("Algoritmii folosiți")

st.header("Cum funcționează plasarea")
st.write(
    "Toți algoritmii au aceeași structură și diferă doar prin ordinea în care iau cutiile:"
)
st.markdown(
    "1. Cutiile se împart în normale și fragile. Fiecare grup se sortează după regula algoritmului, "
    "iar fragilele rămân la final.\n"
    "2. Pentru fiecare cutie se încearcă pozițiile candidate (colțul camionului și colțurile "
    "cutiilor deja puse) și toate orientările permise.\n"
    "3. Prima poziție care respectă toate regulile este aleasă."
)

st.subheader("Reguli respectate")
st.markdown(
    "- cutia încape în camion și nu se suprapune cu alta\n"
    "- cutia stă pe podea sau pe alte cutii (fără cutii în aer)\n"
    "- greutatea totală nu depășește limita camionului\n"
    "- greutatea de deasupra unei cutii nu depășește limita ei\n"
    "- cutiile fragile nu se rotesc și nu au nimic deasupra"
)

st.header("Regulile de sortare")
for nume, info in ALGORITMI.items():
    with st.expander(nume):
        st.write(info["descriere"])
        st.write(f"**Avantaj:** {info['avantaj']}")
        st.write(f"**Limită:** {info['limita']}")
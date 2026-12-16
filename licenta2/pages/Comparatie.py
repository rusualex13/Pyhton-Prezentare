import streamlit as st
import pandas as pd
from vizualizare import deseneaza
from algoritmi import ffd, ordine_incarcare, calculeaza_matrici, ALGORITMI, ruleaza_toti
from logic import valideaza


def afiseaza(titlu, m, placements, camion):
    """Afișează metricile și desenul 3D pentru o variantă de încărcare."""
    st.subheader(titlu)
    a, b = st.columns(2)
    a.metric("Umplere", f"{m['umplere']:.1f}%")
    b.metric("Greutate", f"{m['greutate']:.0f} / {camion.greutate_max:.0f} kg")
    a.metric("Încărcate", m["incarcate"])
    b.metric("Neîncărcate", m["neincarcate"])
    fig = deseneaza(camion, placements)
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)


if "camion" not in st.session_state or "cutii" not in st.session_state:
    st.warning("Salvează camionul și cutiile pe pagina 1")
    st.stop()

camion = st.session_state["camion"]
cutii = st.session_state["cutii"]
plasari = st.session_state.get("plasari_client", [])

st.title("Comparație")
st.caption("Descrierea fiecărui algoritm o găsești pe pagina „Algoritmi”.")

tab1, tab2 = st.tabs(["Tu vs algoritm", "Toți algoritmii"])

# ---------- Fila 1: varianta ta față de un algoritm ----------
with tab1:
    ales = st.selectbox("Alege algoritmul", list(ALGORITMI.keys()))

    if st.button("Compară", type="primary"):
        placements_ffd, neincarcate_ffd = ffd(camion, cutii, ALGORITMI[ales]["cheie"])
        placements_ffd = ordine_incarcare(placements_ffd)
        st.session_state["rezultat_ffd"] = placements_ffd
        st.session_state["algoritm_ales"] = ales

    if "rezultat_ffd" in st.session_state:
        placements_ffd = st.session_state["rezultat_ffd"]
        nume_algoritm = st.session_state["algoritm_ales"]

        m_client = calculeaza_matrici(camion, plasari, len(cutii))
        m_ffd = calculeaza_matrici(camion, placements_ffd, len(cutii))
        diferenta = m_ffd["umplere"] - m_client["umplere"]

        if not plasari:
            st.info("Nu ai aranjat nicio cutie pe pagina „Aranjare”, deci varianta ta e goală.")
        elif diferenta > 0:
            st.success(f"{nume_algoritm} umple cu {diferenta:.1f} puncte procentuale "
                       f"mai mult decât varianta ta.")
        elif diferenta < 0:
            st.info(f"Varianta ta e mai bună cu {-diferenta:.1f} puncte procentuale.")
        else:
            st.info("Umplere egală.")

        for eroare in valideaza(camion, placements_ffd):
            st.error(eroare)

        col_client, col_algoritm = st.columns(2)
        with col_client:
            afiseaza("Varianta ta", m_client, plasari, camion)
        with col_algoritm:
            afiseaza(nume_algoritm, m_ffd, placements_ffd, camion)

# ---------- Fila 2: toți algoritmii ----------
with tab2:
    if st.button("Compară toți algoritmii", type="primary"):
        st.session_state["tabel_toti"] = ruleaza_toti(camion, cutii)

    if "tabel_toti" in st.session_state:
        tabel = pd.DataFrame(st.session_state["tabel_toti"])

        if tabel["Umplere (%)"].nunique() == 1:
            st.info("Toți algoritmii dau aceeași umplere pe acest set de cutii.")
        else:
            cel_mai_bun = tabel.loc[tabel["Umplere (%)"].idxmax(), "Algoritm"]
            st.success(f"Cea mai bună umplere: {cel_mai_bun}")

        st.dataframe(
            tabel,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Umplere (%)": st.column_config.ProgressColumn(
                    "Umplere (%)", min_value=0, max_value=100, format="%.1f"),
            },
        )
        st.bar_chart(tabel.set_index("Algoritm")["Umplere (%)"])
"""
Interfejs Streamlit do obsługi magazynu z wyceną towarów.
"""

import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, filtruj_towary

st.set_page_config(page_title="Magazyn – etap 1", page_icon="📦", layout="centered")
st.title("📦 Prosty system magazynowy (etap 1)")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

with st.form("formularz_operacji", clear_on_submit=False):
    st.subheader("Zarejestruj operację")
    nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
    col_il, col_cena = st.columns(2)
    with col_il:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col_cena:
        aktualizuj_cene = st.checkbox(
            "Ustaw / zaktualizuj cenę jedn. (PLN)", value=False
        )
        cena_jedn = st.number_input(
            "Cena jednostkowa (PLN)",
            min_value=0.0,
            step=1.0,
            value=0.0,
            format="%.2f",
        )
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    try:
        nazwa_clean = nazwa_towaru.strip()
        if operacja == "Przyjęcie":
            istnieje = (st.session_state["towary"]["nazwa"] == nazwa_clean).any()
            cena_do_przekazania = (
                float(cena_jedn)
                if (aktualizuj_cene or not istnieje)
                else None
            )
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"],
                nazwa_clean,
                int(ilosc),
                cena_jedn=cena_do_przekazania,
            )
            st.success(
                f"Przyjęto {int(ilosc)} szt. towaru „{nazwa_clean}”."
            )
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_clean, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru „{nazwa_clean}”.")
    except ValueError as err:
        st.error(str(err))

st.subheader("Aktualny stan magazynu")
col1, col2 = st.columns([2, 1])
with col1:
    fraza_szukania = st.text_input("Szukaj towaru", placeholder="Wpisz fragment nazwy...")
with col2:
    st.write("")
    tylko_niskie = st.checkbox("Tylko niski stan (≤ 5 szt.)")

df_do_wyswietlenia = filtruj_towary(
    st.session_state["towary"],
    fraza=fraza_szukania,
    tylko_niski_stan=tylko_niskie,
    prog=5,
)

st.dataframe(
    df_do_wyswietlenia,
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": "Towar",
        "liczba": st.column_config.NumberColumn("Ilość", format="%d szt."),
        "cena_jedn": st.column_config.NumberColumn("Cena jedn.", format="%.2f zł"),
        "wartosc": st.column_config.NumberColumn("Wartość", format="%.2f zł"),
    },
)

wartosc_calkowita = float(st.session_state["towary"]["wartosc"].sum())
suma_sztuk = int(st.session_state["towary"]["liczba"].sum())

m1, m2 = st.columns(2)
m1.metric("Łączna liczba sztuk", f"{suma_sztuk} szt.")
m2.metric("Łączna wartość magazynu", f"{wartosc_calkowita:,.2f} zł".replace(",", " "))

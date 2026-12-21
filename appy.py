"""
Interfejs Streamlit do obsługi magazynu w pamięci sesji.
"""

import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, filtruj_towary

st.set_page_config(page_title="Magazyn – etap 1", page_icon="📦", layout="centered")
st.title("📦 Prosty system magazynowy (etap 1)")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych (grupuje pola i wysyła je dopiero po kliknięciu przycisku)
with st.form("formularz_operacji", clear_on_submit=False):
    st.subheader("Zarejestruj operację")
    nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru „{nazwa_towaru.strip()}”.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru „{nazwa_towaru.strip()}”.")
    except ValueError as err:
        st.error(str(err))

# Dodatkowa funkcja: filtrowanie i podgląd niskich stanów
st.subheader("Aktualny stan magazynu")
col1, col2 = st.columns([2, 1])
with col1:
    fraza_szukania = st.text_input("Szukaj towaru", placeholder="Wpisz fragment nazwy...")
with col2:
    st.write("")
    tylko_niskie = st.checkbox("Tylko niski stan (≤ 5 szt.)")

df_do_wyswietlenia = filtruj_towary(
    st.session_state["towary"], fraza=fraza_szukania, tylko_niski_stan=tylko_niskie, prog=5
)

st.dataframe(df_do_wyswietlenia, use_container_width=True, hide_index=True)

# Krótkie podsumowanie liczbowe pod tabelą
st.caption(
    f"Liczba pozycji w widoku: {len(df_do_wyswietlenia)} | "
    f"Łączna liczba sztuk w całym magazynie: {int(st.session_state['towary']['liczba'].sum())}"
)

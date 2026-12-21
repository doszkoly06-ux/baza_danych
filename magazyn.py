"""
Logika magazynu (etap 1 – operacje wyłącznie w pamięci operacyjnej).
Brak zależności od Streamlit – plik można testować niezależnie.
"""

import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny zestaw przykładowych towarów dla magazynu."""
    rng = random.Random(seed)
    nazwy = [
        "Filtr oleju",
        "Klocki hamulcowe",
        "Świeca zapłonowa",
        "Pasek rozrządu",
        "Akumulator 12V",
        "Płyn chłodniczy 5L",
        "Wycieraczka 600mm",
    ]
    dane = [{"nazwa": nazwa, "liczba": rng.randint(5, 40)} for nazwa in nazwy]
    df = pd.DataFrame(dane, columns=["nazwa", "liczba"])
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Zwiększa stan towaru o n. Jeśli towar nie istnieje, dopisuje go na końcu.
    Zwraca nowy DataFrame (nie modyfikuje oryginału).
    """
    nazwa = nazwa.strip()
    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą >= 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa, "liczba": int(n)}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Zmniejsza stan towaru o n. Zgłasza ValueError, gdy towaru nie ma
    lub gdy jego stan jest mniejszy niż n. Przy stanie 0 towar zostaje w tabeli.
    Zwraca nowy DataFrame.
    """
    nazwa = nazwa.strip()
    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość wydania musi być liczbą całkowitą >= 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if not maska.any():
        raise ValueError(f"Towar „{nazwa}” nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru „{nazwa}”. Dostępne: {aktualny_stan}, żądano: {n}."
        )

    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def filtruj_towary(df: pd.DataFrame, fraza: str, tylko_niski_stan: bool = False, prog: int = 5) -> pd.DataFrame:
    """
    Dodatkowa funkcja: filtruje tabelę po fragmencie nazwy oraz opcjonalnie
    pokazuje tylko towary o niskim stanie magazynowym (<= prog).
    """
    wynik = df.copy()
    if fraza.strip():
        wynik = wynik[wynik["nazwa"].str.contains(fraza.strip(), case=False, na=False)]
    if tylko_niski_stan:
        wynik = wynik[wynik["liczba"] <= prog]
    return wynik.reset_index(drop=True)

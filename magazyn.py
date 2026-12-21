"""
Logika magazynu (etap 1 – operacje wyłącznie w pamięci operacyjnej).
Uwzględnia cenę jednostkową (cena_jedn) oraz wartość pozycji (wartosc).
"""

import random
import pandas as pd


def _dodaj_wartosc(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca kopię DataFrame z przeliczoną kolumną wartosc = liczba * cena_jedn."""
    wynik = df.copy()
    wynik["liczba"] = wynik["liczba"].astype(int)
    wynik["cena_jedn"] = wynik["cena_jedn"].astype(float)
    wynik["wartosc"] = (wynik["liczba"] * wynik["cena_jedn"]).round(2)
    return wynik


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny zestaw przykładowych towarów wraz z cenami jednostkowymi."""
    rng = random.Random(seed)
    pozycje = [
        ("Filtr oleju", 35.0),
        ("Klocki hamulcowe", 145.0),
        ("Świeca zapłonowa", 28.5),
        ("Pasek rozrządu", 190.0),
        ("Akumulator 12V", 420.0),
        ("Płyn chłodniczy 5L", 65.0),
        ("Wycieraczka 600mm", 49.9),
    ]
    dane = [
        {
            "nazwa": nazwa,
            "liczba": rng.randint(5, 40),
            "cena_jedn": cena,
        }
        for nazwa, cena in pozycje
    ]
    df = pd.DataFrame(dane, columns=["nazwa", "liczba", "cena_jedn"])
    return _dodaj_wartosc(df)


def przyjecie(
    df: pd.DataFrame,
    nazwa: str,
    n: int,
    cena_jedn: float | None = None,
) -> pd.DataFrame:
    """
    Zwiększa stan towaru o n. Jeśli towar nie istnieje, dopisuje go na końcu.
    Dla istniejącego towaru aktualizuje cenę jednostkową tylko, gdy podano cena_jedn.
    Zwraca nowy DataFrame.
    """
    nazwa = nazwa.strip()
    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą >= 1.")
    if cena_jedn is not None and cena_jedn < 0:
        raise ValueError("Cena jednostkowa nie może być ujemna.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
        if cena_jedn is not None:
            nowy_df.loc[maska, "cena_jedn"] = float(cena_jedn)
    else:
        cena_nowego = 0.0 if cena_jedn is None else float(cena_jedn)
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa, "liczba": int(n), "cena_jedn": cena_nowego}]
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return _dodaj_wartosc(nowy_df)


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
    return _dodaj_wartosc(nowy_df)


def filtruj_towary(
    df: pd.DataFrame,
    fraza: str,
    tylko_niski_stan: bool = False,
    prog: int = 5,
) -> pd.DataFrame:
    """Filtruje tabelę po fragmencie nazwy oraz opcjonalnie po niskim stanie."""
    wynik = _dodaj_wartosc(df)
    if fraza.strip():
        wynik = wynik[
            wynik["nazwa"].str.contains(fraza.strip(), case=False, na=False)
        ]
    if tylko_niski_stan:
        wynik = wynik[wynik["liczba"] <= prog]
    return wynik.reset_index(drop=True)

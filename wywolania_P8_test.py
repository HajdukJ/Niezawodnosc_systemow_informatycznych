# python wywolania_P8_test.py

import csv
import time
import random
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from zespol_C import BankSystem, ZewnetrznyProcesor, ProcesorNiedostepny

def model_goel_okumoto(t, N, b):
    return N * (1 - np.exp(-b * t))

def dopasuj_model():
    czasy = []
    with open("usterki_historyczne.csv", encoding="utf-8") as f:
        for wiersz in csv.DictReader(f):
            czasy.append(float(wiersz["czas_wykrycia_h"]))

    czasy.sort()
    t_dane = np.array(czasy)
    m_dane = np.arange(1, len(czasy) + 1)
    parametry, _ = curve_fit(model_goel_okumoto, t_dane, m_dane, p0=[50, 0.02])
    N_est, b_est = parametry
    print(f"Oszacowane N = {N_est:.1f}, b = {b_est:.4f}")
    print(f"Usterki znalezione dotychczas: {len(czasy)}")
    print(f"Szacowana liczba pozostalych: {N_est - len(czasy):.1f}")

    # wykres
    t_krzywa = np.linspace(0, t_dane[-1] * 2, 300)
    plt.figure(figsize=(9, 5))
    plt.step(t_dane, m_dane, where="post", label="Dane: skumulowana liczba usterek")
    plt.plot(t_dane, m_dane, "o", markersize=4)
    plt.plot(t_krzywa, model_goel_okumoto(t_krzywa, N_est, b_est), "r-",
             label=f"Goel-Okumoto: N={N_est:.1f}, b={b_est:.4f}")
    plt.axhline(N_est, linestyle="--", color="gray", label=f"N = {N_est:.1f}")
    plt.xlabel("Czas testowania [h]")
    plt.ylabel("Skumulowana liczba usterek")
    plt.title("Model wzrostu niezawodności Goel-Okumoto")
    plt.grid(alpha=0.3)
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig("wykres_goel_okumoto.png", dpi=150)
    print("Wykres zapisany: wykres_goel_okumoto.png\n")

# retry z rosnacym odstepem (exponential backoff)

def przelew_z_ponawianiem(bank, numer_z, numer_docelowy, kwota,
                          procesor=None, maks_prob=3):
    for proba in range(1, maks_prob + 1):
        try:
            return bank.przelew_zewnetrzny(numer_z, numer_docelowy, kwota,
                                           procesor=procesor)
        except ProcesorNiedostepny:
            if proba == maks_prob:
                raise
            odstep = 2 ** (proba - 1)          # 1 s, 2 s, 4 s, ...
            print(f"   proba {proba} nieudana, czekam {odstep} s")
            time.sleep(odstep)

# testy z kontrolowanym ZewnetrznyProcesor

def nowy_bank():
    bank = BankSystem()
    bank.utworz_konto("1234567895", "Jan Kowalski", saldo_poczatkowe=1000)
    return bank

def saldo(bank):
    return bank.konta["1234567895"].saldo

def testy_retry():
    print("===== test retry =====")

    # (a) wersja naiwna, czyli procesor zawsze zawodzi
    print("\n(a) Wersja naiwna, p_awarii = 1.0")
    bank = nowy_bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0, generator=random.Random(1))
    try:
        bank.przelew_zewnetrzny("1234567895", "0000000000", 100, procesor=proc)
    except ProcesorNiedostepny:
        print(f"   ProcesorNiedostepny od razu | wywolan procesora: {proc.licznik_wywolan}"
              f" | saldo: {saldo(bank)}")

    # (b) retry, więc ziarno 7 przy p=0.5 daje: awaria, awaria, sukces
    print("\n(b) Retry, ziarno 7, p_awarii = 0.5 (awaria, awaria, sukces)")
    bank = nowy_bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=0.5, generator=random.Random(7))
    start = time.time()
    wynik = przelew_z_ponawianiem(bank, "1234567895", "0000000000", 100,
                                  procesor=proc, maks_prob=3)
    print(f"   wynik: {wynik}")
    print(f"   wywolan procesora: {proc.licznik_wywolan} | saldo: {saldo(bank)}"
          f" | czas: {time.time() - start:.1f} s")
    assert proc.licznik_wywolan == 3 and saldo(bank) == 900

    # (c) retry - procesor zawsze zawodzi -> po maks_prob probach wyjatek
    print("\n(c) Retry, p_awarii = 1.0, maks_prob = 3")
    bank = nowy_bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0, generator=random.Random(1))
    try:
        przelew_z_ponawianiem(bank, "1234567895", "0000000000", 100,
                              procesor=proc, maks_prob=3)
    except ProcesorNiedostepny:
        print(f"   po 3 probach ProcesorNiedostepny | wywolan procesora: "
              f"{proc.licznik_wywolan} | saldo bez zmian: {saldo(bank)}")
    assert proc.licznik_wywolan == 3 and saldo(bank) == 1000

if __name__ == "__main__":
    dopasuj_model()
    testy_retry()
    print("\nWSZYSTKIE TESTY OK")
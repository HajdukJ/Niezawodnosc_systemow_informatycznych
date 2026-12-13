# Niezawodność systemów informatycznych — Zespół C

SUT: uproszczony system bankowy `BankSystem` w wariancie **Zespół C** (`zespol_C.py`).

Zespół: Michał Bernardy, Jakub Hajduk, Adrian Gargula.

Repozytorium: https://github.com/HajdukJ/Niezawodnosc_systemow_informatycznych

## Uruchomienie testów

```text
pip install pytest pytest-cov
python -m pytest wywolania_P2_test.py -v --cov=zespol_C --cov-branch
python -m pytest wywolania_P4_test.py -q
python -m pytest wywolania_P5_test.py -v -s
python wywolania.py
python wywolania_P8_test.py
```

CI: GitHub Actions, plik `.github/workflows/tests.yml` (trzy joby: P2, funkcjonalne P4, niefunkcjonalne P5).

## Dokumentacja

- sprawozdanie końcowe: `Dokumentacja_końcowa/dokument.pdf` (źródła LaTeX w `Dokumentacja_końcowa/`)
- prezentacja na zaliczenie: `Prezentacja/prezentacja.pdf`
- notatki z zajęć: `Raporty/`

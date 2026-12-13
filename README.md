# Checkers (Dame)

Proiect Realizat în cadrul cursului de Python, Facultatea de Informatică, UAIC

---

## Realizat de: Coșulean Dima 3B2

---

## Stil Internațional / Rusesc

- **Tablă 8×8:** Pătrate albe și negre, deplasare exclusiv pe diagonalele valide.
- **Capturi obligatorii:** Dacă o captură este disponibilă, jucătorul este obligat să o execute.
- **Capturi înapoi:** Piesele obișnuite se deplasează simplu doar înainte, dar pot captura atât înainte, cât și înapoi.
- **Capturi multiple (lanțuri de sărituri):** O piesă trebuie să continue să captureze în aceeași tură atât timp cât mai există capturi disponibile.
- **Rege zburător (Flying King):** O piesă promovată pe ultimul rând devine Rege și se poate deplasa și captura pe orice distanță de-a lungul diagonalelor libere, în ambele direcții.

---

## Cerințe preliminare: 

- Python 
- pip
- vezi requirements.txt

1. Creare venv: 
**Pentru Linux**: 
```
    python3 -m venv .venv
    source .venv/bin/activate.fish
    pip install -r requirements.txt
```
3. Deplasațivă in: ```cd checkers```
4. Rulati: ```python -m pytest + python main.py```

---

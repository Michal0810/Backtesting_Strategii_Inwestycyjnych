# Backtesting wybranych strategii inwestycyjnych w środowisku Python

Ten projekt to autorskie narzędzie analityczne stworzone na potrzeby pracy dyplomowej. Służy do przeprowadzania historycznych symulacji (backtestingu) wektorowego dla strategii opartych na średnich kroczących (SMA oraz EMA) na polskim rynku kapitałowym (indeks WIG20). 

Skrypt eliminuje wolne pętle iteracyjne w Pythonie na rzecz operacji na macierzach danych (`pandas`, `numpy`), co pozwala na błyskawiczne generowanie scenariuszy testowych. Projekt uwzględnia również realistyczne koszty transakcyjne (prowizje).

## Architektura rozwiązania

Głównym elementem aplikacji jest klasa `VectorizedBacktester`, która odpowiada za cały proces:
1.  **Akwizycja danych:** Pobieranie dziennych kwotowań spółek za pomocą biblioteki `yfinance`.
2.  **Przetwarzanie (Pre-processing):** Obliczanie średnich kroczących (Fast/Slow MA).
3.  **Logika decyzyjna:** Deklaratywne generowanie sygnałów kupna/sprzedaży za pomocą masek logicznych (metoda Golden Cross).
4.  **Ewaluacja:** Kalkulacja zysków oraz wskaźników ryzyka (CAGR, Sharpe Ratio, Maximum Drawdown).
5.  **Wizualizacja:** Graficzne przedstawienie krzywej kapitału za pomocą biblioteki `matplotlib`.

## Interfejs

Aplikacja działa w trybie tekstowym (CLI). Posiada prostą pętlę interaktywną, która po uruchomieniu zachęca użytkownika do wpisania symbolu giełdowego (np. `PKO`, `PKN`, `CDR`). Skrypt automatycznie dopisuje sufiks `.WA` wymagany dla warszawskiej giełdy i uruchamia dwa predefiniowane testy dla wybranej spółki (krótko- i długoterminowy).

## Wymagania i instalacja

Projekt został napisany w języku Python. Aby go uruchomić lokalnie, sklonuj repozytorium i zainstaluj wymagane pakiety znajdujące się w pliku `requirements.txt`.

### Krok 1: Instalacja zależności

Otwórz terminal w folderze projektu i wykonaj poniższą komendę:
```bash
pip install -r requirements.txt
```
### Krok 2: Uruchomienie skryptu

Wykonaj poniższą komendę:
```bash
python main.py
```
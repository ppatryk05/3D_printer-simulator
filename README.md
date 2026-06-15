# Symulator drukarki 3D

Aplikacja desktopowa wizualizująca proces drukowania 3D na podstawie pliku G-code.
Napisana w Pythonie z użyciem PyQt6 i OpenGL.

## Uruchomienie

```
python run.py
```

## Wymagania

```
pip install -r requirements.txt
```

## Co robi program

Wczytuje plik G-code, przetwarza go do listy klatek symulacji i odtwarza animację
w widoku 3D. Widać ruch głowicy, ekstruzję filamentu, temperatury dyszy i stołu
oraz ścieżki druku z podziałem na model i podpory.

Wykresy po prawej stronie pokazują temperaturę w czasie i zużycie filamentu.

## Funkcje

- wczytywanie plików G-code (G0/G1/G2/G3, G28, G27, G92, M104/M109, M140/M190, M82/M83)
- animacja ruchu głowicy w 3D z modelem korpusu drukarki
- kolorowanie ścieżek według wysokości Z
- cień ścieżki rzutowany na stół
- podpory wyróżnione niebieskim kolorem
- model termiczny PID z realistycznym przebiegiem nagrzewania
- blokada zimnej ekstruzji
- zapis i odczyt sesji do pliku JSON
- nagrywanie animacji do pliku MP4
- eksport całej sesji do MP4

## Struktura projektu

```
run.py              punkt startowy
src/
  main.py           inicjalizacja aplikacji Qt
  core/             parser G-code, kinematyka, model termiczny, typy danych
  sim/              silnik symulacji, detekcja kolizji
  render/           widok 3D (OpenGL)
  ui/               główne okno, wykresy, przyciski
  io/               zapis/odczyt sesji, eksport wideo
examples/           przykładowe pliki G-code
```

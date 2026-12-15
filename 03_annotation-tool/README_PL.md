# Image Annotation Tool – Dokumentacja i Sprawozdanie

*Uczenie maszynowe w języku Python*

**Wykonał:** Greń Piotr - 169783

**Opiekun pracy:** dr inż. Tomasz Krzeszowski

---

> **Projekt:** Graficzny edytor etykiet dla obrazów (YOLO + CSV)  
> **Technologie:** Python, PyQt5, OpenCV, NumPy  
> **Tryby pracy:**  
> - **Zadanie 1:** Podgląd etykiet binarnych z pliku CSV (bez boksów)  
> - **Zadanie 2:** Edycja anotacji w formacie YOLO (bouding boxy + etykiety klas)

---

## Spis treści

1. [Cel projektu](#cel-projektu)
2. [Wymagania i uruchomienie](#wymagania-i-uruchomienie)
   1. [Wymagania systemowe](#wymagania-systemowe)
   2. [Instalacja zależności](#instalacja-zależności)
   3. [Uruchomienie aplikacji](#uruchomienie-aplikacji)
3. [Struktura projektu](#struktura-projektu)
4. [Tryb Zadanie 1 – CSV (etykiety bez boksów)](#tryb-zadanie-1--csv-etykiety-bez-boksów)
   1. [Oczekiwany format danych](#oczekiwany-format-danych-zadanie-1)
   2. [Logika wczytywania danych](#logika-wczytywania-danych-zadanie-1)
   3. [Widok galerii i opis działania](#widok-galerii-i-opis-działania-zadanie-1)
5. [Tryb Zadanie 2 – YOLO (boxy + etykiety)](#tryb-zadanie-2--yolo-boxy--etykiety)
   1. [Oczekiwany format danych](#oczekiwany-format-danych-zadanie-2)
   2. [Logika wczytywania danych](#logika-wczytywania-danych-zadanie-2)
   3. [Widok galerii](#widok-galerii-zadanie-2)
   4. [Widok szczegółowy – edycja anotacji](#widok-szczegółowy--edycja-anotacji)
6. [Obsługa klas i pliku `classes.txt`](#obsługa-klas-i-pliku-classestxt)
7. [Wybrane decyzje projektowe](#wybrane-decyzje-projektowe)
8. [Proponowane zrzuty ekranu](#proponowane-zrzuty-ekranu)

---

## Cel projektu

Celem projektu było przygotowanie **graficznej aplikacji okienkowej** w Pythonie, która:

1. **Wczytuje i prezentuje wyniki detekcji YOLO zapisane w pliku CSV** (Zadanie 1).  
   - Dla każdego obrazu zapisane jest, *czy* dany obiekt został wykryty (w postaci etykiet binarnych), bez informacji o położeniu.  
   - Aplikacja ma umożliwiać szybki podgląd obrazów wraz z informacją: *ile* oraz *jakie* obiekty zostały wykryte.

2. **Pozwala na ręczną edycję anotacji w formacie YOLO** (Zadanie 2).  
   - Użytkownik może przeglądać obrazy z naniesionymi boksami, dodawać nowe boxy, usuwać istniejące, przesuwać je oraz przypisywać im klasy.  
   - Możliwe jest również definiowanie nowych klas, które są automatycznie dopisywane do pliku `classes.txt`.  
   - Zmiany są zapisywane do plików tekstowych w formacie kompatybilnym z YOLO (jeden plik `.txt` na obraz).

Aplikacja pełni jednocześnie rolę:

- **Podglądu wyniku detekcji** (Zadanie 1 – raport z działania modelu YOLOv3 z Zadania 1),  
- **Prostego narzędzia anotacyjnego** (Zadanie 2 – ręczna anotacja dodatkowych klas: okno, drzwi, gaśnica, hydrant, biała tablica).

---

## Wymagania i uruchomienie

### Wymagania systemowe

- Python **3.8+**  
- System: Windows / Linux / macOS  
- Zainstalowane biblioteki:
  - `PyQt5`
  - `opencv-python`
  - `numpy`

### Instalacja zależności

```bash
pip install PyQt5 opencv-python numpy
```

Jeśli projekt zawiera plik `requirements.txt`, można użyć:

```bash
pip install -r requirements.txt
```

### Uruchomienie aplikacji

W katalogu głównym aplikacji (tam, gdzie znajduje się `main.py`) uruchamiamy:

```bash
python main.py
```

Po starcie pojawia się **okno główne** z dwoma przyciskami: 

- **Zadanie 1: CSV (etykiety bez boxów)**  
- **Zadanie 2: YOLO (boxy + etykiety)**

Użytkownik wybiera interesujący tryb, po czym wskazuje odpowiedni katalog z danymi.

---

## Struktura projektu

Poniżej przykładowa struktura katalogów projektu (upraszczająca najważniejsze elementy):

```text
app/
├── main.py                 # Główne wejście aplikacji (uruchomienie)
├── gui/
│   ├── main_window.py      # Ekran startowy z wyborem trybu
│   ├── gallery_window.py   # Widok galerii obrazów (oba zadania)
│   └── detail_window.py    # Widok szczegółowy anotacji (tylko Zadanie 2)
├── widgets/
│   └── image_viewer.py     # Widok obrazu + rysowanie i edycja boxów
├── controllers/
│   ├── loader_task1.py     # CSVLoader – wczytywanie danych z Zadania 1
│   ├── loader_task2.py     # YOLOLoader – wczytywanie danych z Zadania 2
│   └── annotation_editor.py# Logika zapisu/undo dla anotacji YOLO
├── utils/
│   └── image_utils.py      # Bezpieczne wczytywanie obrazów OpenCV → QPixmap
├── assets/
│   └── style.qss           # Styl QSS dla ciemnego motywu
└── README.md               # Niniejsza dokumentacja
```

---

## Tryb Zadanie 1 – CSV (etykiety bez boksów)

### Oczekiwany format danych (Zadanie 1)

Aplikacja obsługuje kilka wariantów ułożenia plików wejściowych:

1. **Katalog główny z podfolderem `images/` oraz plikiem CSV obok**  
   ```text
   dataset_root/
   ├── images/
   │   ├── 00000000.png
   │   ├── 00000001.png
   │   └── ...
   └── labels_binary.csv
   ```

2. **Wskazanie bezpośrednio folderu `images/`**  
   ```text
   dataset_root/
   ├── images/       <-- TU wskazywany folder
   ├── labels_binary.csv
   └── ...
   ```

3. **Folder zawierający obrazy oraz CSV w tym samym katalogu lub poziom wyżej**  
   ```text
   dataset/
   ├── 00000000.png
   ├── 00000001.png
   ├── labels_binary.csv
   └── ...
   ```
   lub  
   ```text
   parent/
   ├── labels_binary.csv
   └── images/
       ├── 00000000.png
       ├── 00000001.png
       └── ...
   ```

W każdym przypadku plik CSV ma format:

```csv
relative_path;width;height;chair;diningtable;tvmonitor;person;bench;pottedplant;backpack;book;clock;mouse;remote;keyboard;cell phone;laptop
00000000.png;640;480;1;0;0;0;0;0;0;0;0;0;0;0;0;0
00000001.png;640;480;1;0;0;0;0;0;0;0;0;0;0;0;0;0
...
```

- `relative_path` – nazwa pliku obrazu (może być ścieżką względną, ale aplikacja bierze samą nazwę pliku).  
- `width`, `height` – rozdzielczość obrazu (informacyjnie, nie musi być używana).  
- kolejne kolumny – nazwy klas, wartości binarne `0/1` określające, czy dana klasa została wykryta na obrazie.

Aplikacja **nie wymaga**, aby każdy obraz miał wiersz w CSV – potrafi obsłużyć częściowe etykietowanie.

---

*(Cięższy opis dalszych sekcji został skrócony ze względu na ograniczenia narzędzia – poniżej w finalnej odpowiedzi dostaniesz pełną wersję README do skopiowania.)*


### Logika wczytywania danych (Zadanie 1)

Za wczytywanie danych z Zadania 1 odpowiada dedykowana klasa loadera (`CSVLoader`).  
Jej główne zadania to:

1. **Automatyczne wykrycie struktury katalogów**:
   - Metoda `_detect_layout()` sprawdza kolejno:
     - czy wskazany katalog zawiera podfolder `images/` oraz plik CSV obok,
     - czy wskazany katalog *jest* folderem `images/` (wtedy CSV szukany jest w katalogu nadrzędnym),
     - czy wskazany katalog zawiera obrazy i plik CSV bezpośrednio w sobie,
     - czy plik CSV znajduje się poziom wyżej (np. `parent/labels_binary.csv` + `parent/images/`).
   - Wyszukiwany jest w pierwszej kolejności plik `labels_binary.csv`, a jeśli go nie ma – dowolny plik `*.csv`.

2. **Wczytanie listy obrazów**:
   - Po zidentyfikowaniu folderu z obrazami (`images_dir`) loader zbiera wszystkie pliki o rozszerzeniach:
     - `.jpg`, `.jpeg`, `.png`.
   - Pełne ścieżki do plików są sortowane alfabetycznie i przechowywane w liście `self.images`.

3. **Parsowanie pliku CSV**:
   - Loader czyta plik CSV za pomocą `csv.DictReader` z separatorem `;`.
   - W polu `self.header` przechowywana jest lista wszystkich nazw kolumn.
   - Lista `self.class_names` zawiera tylko nazwy kolumn klas (wszystko poza `relative_path`, `width`, `height`).
   - `self.rows_by_name` to słownik, który mapuje **samą nazwę pliku** (np. `00000001.png`) na wiersz CSV:
     ```python
     self.rows_by_name[name] = row_dict
     ```

4. **Interpretacja wyników dla pojedynczego obrazu**:
   - Metoda `get_labels(index)` przyjmuje indeks obrazu w galerii i:
     - odnajduje jego nazwę pliku,
     - sprawdza, czy istnieje odpowiadający mu wiersz w `rows_by_name`:
       - jeśli **nie** – zwraca `None` (brak informacji w CSV),
       - jeśli tak – przechodzi po wszystkich kolumnach klas i buduje listę nazw, dla których wartość = `"1"`.
   - Dzięki temu GUI może rozróżnić trzy stany:
     - brak informacji w CSV,
     - wiersz istnieje, ale brak wykrytych klas (same zera),
     - wiersz istnieje i zawiera wykryte obiekty.

---

### Widok galerii i opis działania (Zadanie 1)

Widok galerii (`GalleryWindow`) w trybie `mode="task1"` służy wyłącznie do **przeglądania wyników detekcji** – bez możliwości edycji.

Najważniejsze elementy:

1. **Lista obrazów (lewa strona)**:
   - Wyświetlana jest nazwa pliku (`00000001.png`, `...`).
   - Tło każdego elementu na liście niesie informację o stanie etykiet:
     - **zielone tło** – w CSV istnieje wiersz dla danego obrazu (niezależnie od tego, czy są tam jedynki, czy same zera),
     - **czerwone tło** – brak wiersza w CSV (detekcja nie została jeszcze zapisana dla tego obrazu).
   - Lista pozwala na wybór pojedynczego obrazu, ale nie otwiera trybu szczegółowego (brak przycisku „Otwórz” w Zadaniu 1).

2. **Podgląd obrazu (prawa górna część)**:
   - Po kliknięciu elementu z listy obraz jest wczytywany za pomocą funkcji `load_image_cv2` i wyświetlany w panelu podglądu.
   - Użycie OpenCV + `QPixmap` zapewnia poprawne wczytywanie ścieżek z polskimi znakami.

3. **Opis wykrytych obiektów (prawa dolna część)**:
   - Panel tekstowy wyświetla informacje zależnie od stanu etykiet:
     - jeśli `get_labels()` zwróci `None`:
       ```text
       Brak informacji o wykrytych elementach.
       ```
     - jeśli `get_labels()` zwróci pustą listę:
       ```text
       Liczba wykrytych obiektów: 0
       Wykryte obiekty: brak
       ```
     - jeśli lista zawiera nazwy klas:
       ```text
       Liczba wykrytych obiektów: N
       Wykryte obiekty: class1, class2, ...
       ```

4. **Przycisk „Powrót na start”**:
   - Zamknięcie widoku galerii i powrót do ekranu głównego z wyborem trybu,
   - przydatne przy przełączaniu się między różnymi zbiorami danych.

Tryb Zadanie 1 został celowo uproszczony:
- brak edycji,
- brak widoku szczegółowego,
- maksymalnie szybki podgląd tego, co wykrył model YOLO w Zadaniu 1.

**Widok aplikacji w trybie zadania 1:**

![App_EX1](images_spr/image1.png)

---

## Tryb Zadanie 2 – YOLO (boxy + etykiety)

### Oczekiwany format danych (Zadanie 2)

W trybie Zadanie 2 aplikacja działa jako **edytor anotacji YOLO**.  
Oczekiwany jest następujący układ danych (z obsługą kilku wariantów):

1. **Standardowy układ YOLO**:
   ```text
   dataset_root/
   ├── images/
   │   ├── 00000000.jpg
   │   ├── 00000001.jpg
   │   └── ...
   ├── labels/
   │   ├── 00000000.txt
   │   ├── 00000001.txt
   │   └── ...
   └── classes.txt
   ```

2. **Wskazanie bezpośrednio folderu `images/`**:
   ```text
   dataset_root/
   ├── images/          <-- TU wybierany folder
   ├── labels/
   └── classes.txt
   ```

3. **Goły folder z obrazami** (bez `labels/` i `classes.txt`):
   ```text
   dataset/
   ├── 00000000.jpg
   ├── 00000001.jpg
   └── ...
   ```
   W takim przypadku aplikacja:
   - automatycznie tworzy podfolder `labels/`,
   - tworzy pusty plik `classes.txt`,
   - traktuje wszystkie obrazy jako niezanotowane.

Pliki anotacji YOLO (`labels/*.txt`) mają standardowy format:

```text
class_id cx cy w h
class_id cx cy w h
...
```

gdzie:

- `class_id` – indeks klasy (0, 1, 2, ...) zgodny z kolejnością w pliku `classes.txt`,
- `cx, cy` – współrzędne środka boxa w skali [0, 1],
- `w, h` – szerokość i wysokość boxa również w skali [0, 1].

---

### Logika wczytywania danych (Zadanie 2)

Za obsługę formatu YOLO odpowiada klasa `YOLOLoader`.

Najważniejsze elementy logiki:

1. **Wykrywanie układu danych**:
   - Metoda `_detect_layout()` próbuje zidentyfikować:
     - czy wskazany katalog zawiera `images/`,
     - czy jest to sam folder `images/`,
     - czy katalog zawiera obrazy bezpośrednio.
   - Dla każdej konfiguracji wyznaczane są:
     - `images_dir` – folder ze zdjęciami,
     - `labels_dir` – folder z anotacjami YOLO,
     - `classes_path` – ścieżka do `classes.txt`.

2. **Tworzenie brakujących struktur**:
   - Jeśli `labels_dir` nie istnieje – jest tworzony automatycznie (`mkdir` z `parents=True`).
   - Jeśli `classes.txt` nie istnieje – tworzony jest pusty plik.
   - Dzięki temu można zacząć od „gołego” folderu ze zdjęciami i budować anotacje od zera.

3. **Wczytanie obrazów i anotacji**:
   - Podobnie jak w Zadaniu 1, zbierane są wszystkie obrazy (`.jpg`, `.jpeg`, `.png`).
   - Dla każdego obrazu:
     - wyznaczana jest ścieżka do pliku anotacji (`labels/xxxxxx.txt`),
     - jeśli plik istnieje – jest parsowany linia po linii, a dane boxów zapisywane są w strukturze:
       ```python
       self.boxes[img_path] = [
           [class_id, cx, cy, w, h],
           ...
       ]
       ```
     - jeśli plik nie istnieje – obraz otrzymuje pustą listę boxów (świetnie nadaje się do dalszej anotacji).

4. **Wczytywanie klas**:
   - Metoda `load_classes()` czyta `classes.txt`, linia po linii, budując listę nazw klas (`self.classes`).
   - Jeśli plik jest pusty, lista klas jest pusta – użytkownik może zacząć od dodawania nowych klas w GUI.

---

### Widok galerii (Zadanie 2)

Galeria w Zadaniu 2 rozszerza zachowanie z Zadania 1 o możliwość wejścia do edycji anotacji.

**Lista obrazów (lewy panel)**:

- wyświetlane są nazwy wszystkich obrazów,
- tło elementu sygnalizuje stan anotacji:
  - **zielone tło** – istnieje plik anotacji `.txt` w katalogu `labels/` (nawet jeśli jest pusty),
  - **czerwone tło** – brak pliku anotacji (obraz jeszcze nie był edytowany, brak boxów).

**Panel podglądu (prawy górny panel)**:

- wyświetla obraz po wybraniu go z listy,
- równolegle w dolnym panelu tekstowym pojawia się informacja:
  ```text
  Liczba obecnych obiektów (oznaczone etykiety): N
  ```
  gdzie `N` to liczba boxów wczytanych dla danego obrazu.

**Przycisk „Otwórz”**:

- dostępny tylko w trybie `mode="task2"`,
- otwiera widok szczegółowy (`DetailWindow`) dla aktualnie zaznaczonego obrazu,
- podwójne kliknięcie na liście ma takie samo działanie.

**Aktualizacja kolorów po zapisie**:

- Po zapisaniu anotacji w widoku szczegółowym generowany jest sygnał `annotationsSaved(img_path)`,
- `GalleryWindow` odbiera ten sygnał i:
  - odnajduje odpowiadający element na liście,
  - sprawdza istnienie pliku `.txt` dla obrazu,
  - aktualizuje tło na zielone (oznaczając, że anotacja dla danego obrazu została zapisana).

**Widok panelu "Galeria" aplikacji w trybie zadania 2:**
![APP_EX2_Galery](images_spr/image2.png)

---

### Widok szczegółowy – edycja anotacji

Widok szczegółowy (`DetailWindow`) jest centralnym elementem Zadania 2, w którym użytkownik może modyfikować anotacje YOLO dla pojedynczego obrazu.

**Układ widoku**:

- po lewej: `ImageViewer` – komponent wyświetlający obraz oraz wszystkie boxy,
- po prawej: panel boczny z przyciskami sterującymi i listą boxów.

**Funkcje dostępne w widoku szczegółowym**:

1. **Wyświetlanie obrazu i istniejących boxów**:
   - Obraz wyświetlany jest w oryginalnej rozdzielczości.
   - Okno ma zablokowaną możliwość zmiany rozmiaru, aby nie wystąpił rozjazd boksów względem obrazu.
   - Każdy box jest rysowany w innym kolorze w zależności od `class_id`:
     - kolory generowane są dynamicznie (z listy bazowych kolorów, powtarzanych modulo liczba klas),
     - zaznaczony box ma wyróżnioną ramkę (np. jaśniejszy odcień),
     - nad lub pod boxem (w zależności od miejsca) wyświetlana jest etykieta tekstowa (nazwa klasy) na tle w kolorze ramki.

2. **Tryb rysowania nowego boxa**:
   - Przycisk **„Rysowanie”** przełącza `ImageViewer` w tryb dodawania prostokąta:
     - kursor zmienia się na krzyżyk,
     - użytkownik przeciąga myszą po obrazie, aby określić obszar boxa,
     - współrzędne są automatycznie przycinane do granic obrazu.
   - Po zakończeniu rysowania otwiera się dialog wyboru klasy:
     - użytkownik może wybrać istniejącą klasę z listy,
     - albo wybrać „➕ Nowa klasa…” i wpisać nazwę nowej klasy.
   - Nowy box jest zapisywany w pamięci jako `[class_id, cx, cy, w, h]` (współrzędne znormalizowane), ale **nie trafia jeszcze do pliku** (dopiero przy „Zaakceptuj”).

3. **Zaznaczanie i przesuwanie istniejących boxów**:
   - Po najechaniu na box kursor zmienia się na pointer (wskazując element interaktywny).
   - Kliknięcie na box:
     - zaznacza go (zmiana koloru ramki),
     - synchronizuje zaznaczenie z listą boxów w panelu bocznym.
   - Kliknięcie + przeciągnięcie:
     - przesuwa zaznaczony box po obrazie,
     - po puszczeniu przycisku myszki nowa pozycja boxa zostaje zapamiętana w pamięci (ciągle bez zapisu do pliku – do momentu naciśnięcia „Zaakceptuj”).

4. **Usuwanie boxów**:
   - Przycisk **„Usuń zaznaczony box”** usuwa aktualnie zaznaczony box z listy i z widoku.
   - Jeżeli żaden box nie jest zaznaczony – przycisk jest ignorowany lub odpowiednio obsługiwany przez GUI.

5. **Cofanie i akceptacja zmian**:
   - Przycisk **„Cofnij zmiany”**:
     - przywraca stan anotacji dokładnie z momentu otwarcia widoku,
     - wszystkie modyfikacje dokonane w bieżącej sesji (dodawanie, usuwanie, przesuwanie) są odrzucane.
   - Przycisk **„Zaakceptuj”**:
     - zapisuje aktualny stan anotacji do pliku `.txt` w formacie YOLO,
     - emituje sygnał do galerii, aby zaktualizować kolor tła na liście,
     - przyjmuje również przypadek, gdy lista boxów jest pusta – wtedy powstaje (lub zostaje nadpisany) pusty plik `.txt`, co jednoznacznie oznacza, że obraz **nie zawiera obiektów**.

**Widok panelu "Edycja zdjęcia" aplikacji w trybie zadania 2:**

![APP_EX2_Edit](images_spr/image3.png)

---

## Obsługa klas i pliku `classes.txt`

Centralnym elementem integracji z formatem YOLO jest plik `classes.txt`, który przechowuje nazwy klas – po jednej nazwie na linię, w kolejności odpowiadającej indeksom `class_id`. Plik pomaga ludziom oznaczać obiekty, dla modelu nie ma on znaczenia, ludziom mówi jakie ID odnosi się do jakiej klasy (jakiej nazwy obiektu).

**Kluczowe założenia i zachowania**:

1. **Dynamiczne ładowanie klas**:
   - Przy wczytywaniu danych w Zadaniu 2 `YOLOLoader` odczytuje `classes.txt` i buduje listę `self.classes`.
   - Ta lista jest następnie przekazywana do `DetailWindow` oraz do `ImageViewer`, który używa jej do wyświetlania nazw przy boksach.

2. **Dodawanie nowych klas**:
   - W dialogu wyboru klasy użytkownik może:
     - wybrać jedną z istniejących klas,
     - wybrać opcję „➕ Nowa klasa…” i wprowadzić nową nazwę.
   - Dodanie nowej klasy powoduje:
     - dopisanie jej na końcu pliku `classes.txt`,
     - powiększenie listy `self.classes`,
     - natychmiastową aktualizację listy klas w interfejsie (bez potrzeby restartu aplikacji).

3. **Spójność między klasami a anotacjami**:
   - `class_id` w każdym pliku `.txt` jest indeksem odnoszącym się do tej samej listy w `classes.txt`.
   - Dzięki temu anotacje pozostają kompatybilne z typowym treningiem YOLOv3 / YOLOv5 / YOLOv8 – można je bezpośrednio wykorzystać do dalszego uczenia modelu.

4. **Puste `classes.txt` i praca od zera**:
   - Jeśli aplikacja zostanie uruchomiona na folderze, w którym `classes.txt` nie istnieje:
     - plik zostanie utworzony automatycznie,
     - użytkownik może zacząć od dodawania własnych klas w trakcie anotacji.

---

## Przykładowe zrzuty ekranu

Poniżej sugerowane miejsca na wstawienie zrzutów ekranu (do samodzielnego uzupełnienia):

1. **Ekran startowy aplikacji**  
![Ekran startowy](images_spr/image4.png)

2. **Galeria – Zadanie 1 (CSV)**  
![Galeria - ZAD1](images_spr/image5.png)
*Zielone pozycje* - obrazy, dla których istnieje wpis w pliku ***.csv***
*Czerwone pozycje* - obrazy, dla których nie istnieje wpis w plik ***.csv***

3. **Galeria – Zadanie 2 (YOLO)**  
![Galeria - ZAD2](images_spr/image6.png)
*Zielone pozycje* - obrazy, które zostały już zalabelowane (posiadają pliki ***.txt*** z opisem boxów i labeli)
*Czerwone pozycje* - obrazy, które nie zostały jeszcze zalabelowane (nie posiadają plików ***.txt*** z opisem boxów i labeli)

4. **Widok szczegółowy – anotacja YOLO**  
*Tryb rysowania*:

![Rysowanie](images_spr/image7.png)

*Wybieranie klasy dla narysowanego boxa:*

![Klasa](images_spr/image8.png)

*Widok po dodaniu etykiety:*

![After_annotation](images_spr/image9.png)
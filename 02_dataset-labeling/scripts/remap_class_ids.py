import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# LISTA ŚCIEŻEK DO KATALOGÓW Z ETYKIETAMI
labels_dirs = [
    #os.path.join(BASE_DIR, "data", "PiCamera_test1", "F105", "labels"),
    #os.path.join(BASE_DIR, "data", "PiCamera_test2", "F105", "labels"),
    os.path.join(BASE_DIR, "data", "PiCamera_test3", "F105", "labels"),
    #os.path.join(BASE_DIR, "data", "PiCamera_train", "F105", "labels"),
    #os.path.join(BASE_DIR, "data", "XTION_train", "F107", "labels"),
    #os.path.join(BASE_DIR, "data", "XTION_test1", "F107"),
    #os.path.join(BASE_DIR, "data", "XTION_test2", "F107", "labels"),
    #os.path.join(BASE_DIR, "data", "XTION_test3", "F107", "labels"),
]

# Mapowanie: stare_id -> nowe_id
CLASS_MAPPING = {
    0: 0,  # -> drzwi      (0)
    2: 1,  # -> tablica    (1)
    3: 2,  # -> okno       (2)
    1: 3,  # -> gaśnica    (3)
    4: 4   # -> hydrant    (4)
}

# 0) drzwi, 1) tablica, 2) okno, 3) gasnica, 4) hydrant.

total_processed_files = 0
total_modified_files = 0

for labels_dir in labels_dirs:
    print(f"\nPrzetwarzam katalog: {labels_dir}")
    
    if not os.path.exists(labels_dir):
        print(f"  ERROR: Katalog nie istnieje - pomijam")
        continue
    
    if not os.path.isdir(labels_dir):
        print(f"  ERROR: To nie jest katalog - pomijam")
        continue
    
    processed_count = 0
    modified_count = 0
    
    for filename in os.listdir(labels_dir):
        if not filename.lower().endswith('.txt'):
            continue
        
        filepath = os.path.join(labels_dir, filename)
        if not os.path.isfile(filepath):
            continue
        
        processed_count += 1
        lines_modified = False
        new_lines = []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    new_lines.append(line)
                    continue
                
                parts = line.split()
                if len(parts) != 5:
                    print(f"  Ostrzeżenie: Nieprawidłowy format w {filename}, linia {line_num}")
                    new_lines.append(line)
                    continue
                
                try:
                    old_class_id = int(parts[0])
                    if old_class_id in CLASS_MAPPING:
                        new_class_id = CLASS_MAPPING[old_class_id]
                        parts[0] = str(new_class_id)
                        new_lines.append(' '.join(parts))
                        lines_modified = True
                    else:
                        print(f"  Nieznana klasa {old_class_id} w {filename}, linia {line_num}")
                        new_lines.append(line)
                except ValueError:
                    print(f"  Błąd konwersji class_id w {filename}, linia {line_num}")
                    new_lines.append(line)
        
        if lines_modified:
            temp_path = filepath + '.tmp'
            with open(temp_path, 'w', encoding='utf-8') as f:
                for new_line in new_lines:
                    f.write(new_line + '\n')
            
            os.replace(temp_path, filepath)
            modified_count += 1
            print(f"  Zmodyfikowano: {filename}")
    
    print(f"  W tym katalogu: przetworzono {processed_count}, zmodyfikowano {modified_count} plików")
    
    total_processed_files += processed_count
    total_modified_files += modified_count

print(f"\nPODSUMOWANIE")
print(f"Przetworzono katalogów: {len(labels_dirs)}")
print(f"Łącznie przetworzono plików: {total_processed_files}")
print(f"Łącznie zmodyfikowano plików: {total_modified_files}")
print("Gotowe!")
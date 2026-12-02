from pathlib import Path
from lexis import LexicalAnalyzer


L_A = LexicalAnalyzer()
path = Path("examples")
for file_path in path.glob('*.txt'):
    with file_path.open('r', encoding='utf-8') as f:
        s = f.read()
        L_A.get_string(s)
        L_A.scan()
        print("---------------------------------------------------------")
        print(f"Исходный текст файла {f.name}:")
        print()
        print(s)
        print()
        print("Лексемы:")
        print(L_A.result)
        print(L_A.error)
        print(f"TI: {L_A.TI}")
        print(f"TN: {L_A.TN}")
        print()
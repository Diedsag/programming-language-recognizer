from pathlib import Path
from lexis import LexicalAnalyzer
from syntax import SyntaxAnalyzer


S_A = SyntaxAnalyzer()
f = open("input.txt")
s = f.read()
print(S_A.parse(s))
"""
path = Path("examples")
for file_path in path.glob('*.txt'):
    with file_path.open('r', encoding='utf-8') as f:
        print("---------------------------------------------------------")
        print(f.name)
        s = f.read()
        print(S_A.parse(s))
        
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
          print()"""
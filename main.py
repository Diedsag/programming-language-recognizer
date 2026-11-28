from lexis import LexicalAnalyzer

s = open("input.txt").read()

L_A = LexicalAnalyzer()
L_A.get_string(s)
L_A.scan()
print(L_A.result)
print(L_A.state)
print()
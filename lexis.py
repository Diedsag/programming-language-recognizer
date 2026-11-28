import re
import string

LETTERS = string.ascii_letters
TW = ['if', 'else', 'for', 'to', 'step', 'next', 'while', 'readln', 'writeln', 'begin', 'end', 'integer', 'real', 'boolean', 'true', 'false', 'NE', 'EQ', 'LT', 'LE', 'GT', 'GE', 'plus', 'min', 'or', 'mult', 'div', 'and']
TL = ['{', '}', ';', ',', ':', ':=', '(', ')', '~']
TN = []
TI = []


def index_typed(lst, x):
    t = type(x)
    for i, y in enumerate(lst):
        if type(y) is t and y == x:
            return i
    return -1


class LexicalAnalyzer:
    def __init__(self):
        self.state = ""
        self.error = False
        self.string = ""
        self.char = ""
        self.buffer = ""
        self.num = -1
        self.counter = 0
        self.result = []

        TI.clear()
        TN.clear()

    def get_string(self, line):
        self.state = "start"
        self.error = False
        self.string = line
        self.char = ""
        self.buffer = ""
        self.counter = 0
        self.result = []

        TI.clear()
        TN.clear()

    def gc(self):
        if self.counter < len(self.string):
            self.char = self.string[self.counter]
            self.counter += 1
        elif self.state == "finish":
            self.state = "exit"
        else:
            self.error = True

    def nill(self):
        self.buffer = ""

    def add(self):
        self.buffer += self.char

    def letter(self):
        return self.char in LETTERS

    def digit(self):
        return self.char in "0123456789"

    def translate(self, base):
        self.num = int(self.buffer, base)

    def real(self):
        self.num = float(self.buffer)

    def look(self, arg):
        if arg == "TW":
            if self.buffer in TW:
                return TW.index(self.buffer)
            return -1
        if arg == "TL":
            if self.char in TL:
                return TL.index(self.char)
            return -1
        return -1

    def put(self, arg):
        if arg == "TI":
            if self.buffer in TI:
                return TI.index(self.buffer)
            TI.append(self.buffer)
            return len(TI) - 1
        if arg == "TN":
            ind = index_typed(TN, self.num)
            if ind != -1:
                return TN.index(self.num)
            TN.append(self.num)
            return len(TN) - 1
        return -1

    def out(self, n1, n2):
        self.result.append((n1, n2))

    def scan(self):
        self.gc()
        while self.state != "exit" and not self.error:
            match self.state:
                case "start":
                    if self.char in ' \n\t\r':
                        self.gc()
                    elif self.char == "{":
                        self.out(2, 1)
                        self.state = "H"
                        self.gc()
                    elif self.char == "/":
                        self.gc()
                        self.state = "CS1"
                    else:
                        self.error = True
                case "finish":
                    if self.char in ' \n\t\r':
                        self.gc()
                    elif self.char == "/":
                        self.gc()
                        self.state = "CF1"
                    elif self.char == "{":
                        self.out(2, 1)
                        self.state = "H"
                        self.gc()
                    else:
                        self.error = True
                case "H":
                    if self.char in ' \n\t\r':
                        self.gc()
                    elif self.char in TL:
                        self.state = "DELIM"
                    elif self.letter():
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "I"
                    elif self.char == "/":
                        self.gc()
                        self.state = "C1"
                    elif self.digit() or self.char == ".":
                        self.state = "N"
                    else:
                        self.error = True

                case "I":
                    if self.letter() or self.digit():
                        self.add()
                        self.gc()
                    else:
                        z = self.look("TW")
                        if z == -1:
                            z = self.put("TI")
                            self.out(4, z + 1)
                            self.state = "H"
                        else:
                            self.out(1, z + 1)
                            self.state = "H"

                case "C1":
                    if self.char == "*":
                        self.gc()
                        self.state = "C2"
                    else:
                        self.error = True

                case "C2":
                    if self.char == "*":
                        self.gc()
                        self.state = "C3"
                    else:
                        self.gc()

                case "C3":
                    if self.char == "/":
                        self.gc()
                        self.state = "H"
                    else:
                        self.gc()
                        self.state = "C2"

                case "CF1":
                    if self.char == "*":
                        self.gc()
                        self.state = "CF2"
                    else:
                        self.error = True

                case "CF2":
                    if self.char == "*":
                        self.gc()
                        self.state = "CF3"
                    else:
                        self.gc()

                case "CF3":
                    if self.char == "/":

                        self.state = "finish"
                        self.gc()
                    else:
                        self.gc()
                        self.state = "CF2"

                case "CS1":
                    if self.char == "*":
                        self.gc()
                        self.state = "CS2"
                    else:
                        self.error = True

                case "CS2":
                    if self.char == "*":
                        self.gc()
                        self.state = "CS3"
                    else:
                        self.gc()

                case "CS3":
                    if self.char == "/":

                        self.state = "start"
                        self.gc()
                    else:
                        self.gc()
                        self.state = "CS2"

                case "DELIM":
                    z = self.look("TL")
                    if self.char == "{":
                        self.error = True
                    elif self.char == "}":
                        self.out(2, z + 1)
                        self.state = "finish"
                        self.gc()
                    else:
                        self.gc()
                        if z == 4:
                            if self.char == "=":
                                self.out(2, z + 2)
                                self.gc()
                            else:
                                self.out(2, z + 1)
                        elif z != -1:
                            self.out(2, z + 1)
                        else:
                            self.error = True
                        self.state = "H"

                case "N":
                    found = (None, 1)
                    real_patterns = [
                        re.compile(r'(\d+)([Ee][+-]?)(\d+)'),
                        re.compile(r'(\d+)?\.(\d+)(([Ee][+-]?)(\d+))?'),
                    ]
                    for real_pattern in real_patterns:
                        m = real_pattern.match(self.string, self.counter - 1)
                        if m and (found[0] is None or len(found[0].group()) < len(m.group())):
                            found = (m, 1)
                    bases = [16, 10, 8, 2]
                    int_patterns = [
                        re.compile(r'([0-9A-Fa-f]+)([Hh])'),
                        re.compile(r'(\d+)([Dd]?)'),
                        re.compile(r'([0-7]+)([Oo])'),
                        re.compile(r'([01]+)([Bb])'),
                    ]
                    for base, pattern in zip(bases, int_patterns):
                        m = pattern.match(self.string, self.counter - 1)
                        print(f"base={base:2} pat={pattern.pattern!r:35} "
                              f"match={m.group() if m else None!r}")
                        if m and (found[0] is None or len(found[0].group()) < len(m.group())):
                            found = (m, base)
                    if found[0] is None:
                        self.error = True
                    else:
                        m = found[0]
                        print(m, found[1])
                        if found[1] == 1:
                            self.buffer = m.group()
                            self.real()
                        else:
                            self.buffer = m.group(1)
                            self.translate(found[1])
                        self.counter = m.end()
                        self.gc()
                        z = self.put("TN")
                        self.out(3, z + 1)
                        if self.char in "/ \t\r\n" or self.char in TL:
                            self.state = "H"
                        else:
                            self.error = True


        if self.error:
            self.result = []
            TN.clear()
            TI.clear()
            self.state = "error"
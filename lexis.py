import string

LETTERS = string.ascii_letters
TW = ["read", "write"]
TI = []
TN = []


class LexicalAnalyzer:
    def __init__(self):
        self.state = ""
        self.string = ""
        self.char = ""
        self.buffer = ""
        self.num = -1
        self.counter = 0
        self.result = []

    def get_string(self, line):
        self.state = "H"
        self.string = line
        self.char = ""
        self.buffer = ""
        self.counter = 0

    def gc(self):
        self.char = self.string[self.counter]
        self.counter += 1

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

    def look(self, arg):
        if arg == "TW":
            if self.buffer in TW:
                return TW.index(self.buffer)
            return -1
        return ""

    def put(self, arg):
        if arg == "TI":
            TI.append(self.buffer)
            return len(TI) - 1
        if arg == "TN":
            TN.append(self.num)
            return len(TN) - 1
        return -1

    def out(self, n1, n2):
        self.result.append((n1, n2))

    def scan(self):
        self.gc()
        while self.state != "exit" and self.state != "error":
            match self.state:
                case "H":
                    if self.char in ' \n\t':
                        self.gc()
                    elif self.char == "}":
                        self.state = "exit"
                    elif self.letter():
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "I"
                    elif self.char == "/":
                        self.gc()
                        self.state = "C1"
                    elif self.char in "01":
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "N2"
                    elif self.char in "234567":
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "N8"
                    elif self.char in "89":
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "N10"
                    elif self.char == ".":
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "P1"

                case "I":
                    if self.letter() or self.digit():
                        self.add()
                        self.gc()
                    else:
                        z = self.look("TW")
                        if z == -1:
                            z = self.put("TI")
                            self.out(4, z)
                            self.state = "H"
                        else:
                            self.out(1, z)
                            self.state = "H"

                case "C1":
                    if self.char == "*":
                        self.gc()
                        self.state = "C2"
                    else:
                        self.out(2, 16)
                        self.state = "H"

                case "C2":
                    if self.char == "*":
                        self.gc()
                        self.state = "C3"
                    elif self.char == "}":
                        self.state = "error"
                    else:
                        self.gc()

                case "C3":
                    if self.char == "/":
                        self.gc()
                        self.state = "H"
                    else:
                        self.gc()
                        self.state = "C2"

                case "N2":
                    if self.char in "01":
                        self.add()
                        self.gc()
                    elif self.char in "234567":
                        self.state = "N8"
                    elif self.char in "89":
                        self.state = "N10"
                    elif self.char in "AaCcFf":
                        self.state = "N16"
                    elif self.char in "Ee":
                        self.add()
                        self.gc()
                        self.state = "E11"
                    elif self.char in "Dd":
                        self.add()
                        self.gc()
                        self.state = "D"
                    elif self.char in "Oo":
                        self.add()
                        self.gc()
                        self.state = "O"
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    elif self.char == ".":
                        self.add()
                        self.gc()
                        self.state = "P1"
                    elif self.char in "Bb":
                        self.add()
                        self.gc()
                        self.state = "B"
                    elif self.letter():
                        self.state = "error"
                    else:
                        self.state = "N10"

                case "N8":
                    if self.char in "01234567":
                        self.add()
                        self.gc()
                    elif self.char in "89":
                        self.state = "N10"
                    elif self.char in "AaBbCcFf":
                        self.state = "N16"
                    elif self.char in "Ee":
                        self.add()
                        self.gc()
                        self.state = "E11"
                    elif self.char in "Dd":
                        self.add()
                        self.gc()
                        self.state = "D"
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    elif self.char == ".":
                        self.add()
                        self.gc()
                        self.state = "P1"
                    elif self.char in "Oo":
                        self.add()
                        self.gc()
                        self.state = "O"
                    elif self.letter():
                        self.state = "error"
                    else:
                        self.state = "N10"

                case "N10":
                    if self.digit():
                        self.add()
                        self.gc()
                    elif self.char in "AaBbCcFf":
                        self.state = "N16"
                    elif self.char in "Ee":
                        self.add()
                        self.gc()
                        self.state = "E11"
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    elif self.char == ".":
                        self.add()
                        self.gc()
                        self.state = "P1"
                    elif self.char in "Dd":
                        self.add()
                        self.gc()
                        self.state = "D"
                    elif self.letter():
                        self.state = "error"
                    else:
                        z = self.put("TN")
                        self.out(3, z)
                        self.state = "H"
                case "N16":
                    if self.digit() or self.char in "AaBbCcDdEeFf":
                        self.add()
                        self.gc()
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    else:
                        self.state = "error"

                case "B":
                    if self.digit() or self.char in "AaBbCcDdEeFf":
                        self.add()
                        self.gc()
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    elif self.letter():
                        self.state = "error"
                    else:
                        self.translate(2)
                        z = self.put("TN")
                        self.out(3, z)
                        self.state = "H"

                case "O":
                    if self.letter() or self.digit():
                        self.state = "error"
                    else:
                        self.translate(8)
                        z = self.put("TN")
                        self.out(3, z)
                        self.state = "H"

                case "D":
                    if self.digit() or self.char in "AaBbCcDdEeFf":
                        self.add()
                        self.gc()
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
                    elif self.letter():
                        self.state = "error"
                    else:
                        z = self.put("TN")
                        self.out(3, z)
                        self.state = "H"

                case "HX":
                    if self.letter() or self.digit():
                        self.state = "error"
                    else:
                        self.translate(16)
                        z = self.put("TN")
                        self.out(3, z)
                        self.state = "H"

                case "E11":
                    if self.digit():
                        self.add()
                        self.gc()
                        self.state = "E12"
                    elif self.char in "+-":
                        self.add()
                        self.gc()
                        self.state = "ZN"
                    elif self.char in "Hh":
                        self.add()
                        self.gc()
                        self.state = "HX"
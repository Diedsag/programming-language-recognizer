import string

LETTERS = string.ascii_letters
TW = ['if', 'else', 'for', 'to', 'step', 'next', 'while', 'readln', 'writeln', 'begin', 'end', 'integer', 'real', 'boolean', 'true', 'false', 'NE', 'EQ', 'LT', 'LE', 'GT', 'GE', 'plus', 'min', 'or', 'mult', 'div', 'and']
TL = ['{', '}', ';', ',', ':', ':=', '(', ')', '~']
TI = []
TN = []


class LexicalAnalyzer:
    def __init__(self):
        self.state = ""
        self.error = False
        self.string = ""
        self.char = ""
        self.buffer = ""
        self.num = -1
        self.counter = 0
        self.opened = 0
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
        self.opened = 0
        self.result = []

        TI.clear()
        TN.clear()

    def gc(self):
        if self.counter < len(self.string):
            self.char = self.string[self.counter]
            self.counter += 1
        elif self.state == "empty":
            self.state = "exit"
        elif self.state == "start":
            self.error = 1
        else:
            self.error = 1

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
        if arg == "TL":
            if self.char in TL:
                return TL.index(self.char)
            return -1
        return ""

    def put(self, arg):
        if arg == "TI":
            if self.buffer in TI:
                return TI.index(self.buffer)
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
        while self.state != "exit" and not self.error:
            print(self.counter, self.char, self.state)
            match self.state:
                case "start":
                    if self.char in ' \n\t\r':
                        self.gc()
                    elif self.char == "{":
                        self.opened += 1
                        self.out(2, 1)
                        self.state = "H"
                        self.gc()
                    else:
                        self.error = 1
                case "empty":
                    if self.char == "{":
                        self.opened += 1
                        self.out(2, 1)
                        self.state = "H"
                        self.gc()
                    elif self.char in ' \n\t\r':
                        self.gc()
                    else:
                        self.error = 1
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
                    elif self.digit() or self.char in "AaBbCcDdEeFf.":
                        self.nill()
                        self.add()
                        self.gc()
                        self.state = "N"
                    else:
                        self.error = 1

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

                case "DELIM":
                    z = self.look("TL")

                    if self.char == "{":
                        self.out(2, z + 1)
                        self.opened += 1
                    elif self.char == "}":
                        if self.opened == 0:
                            self.error = 1
                        else:
                            self.out(2, z + 1)
                            self.opened -= 1
                            if self.opened == 0:
                                self.state = "empty"
                                self.gc()
                            else:
                                self.state = "H"
                    else:
                        self.gc()
                        if z == 4:
                            print(z, self.char)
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
                    self.error = True
        if self.error:
            self.result = []
            self.state = "error"
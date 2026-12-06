from lexis import LexicalAnalyzer, TW, TL

class SyntaxAnalyzer:
    def __init__(self):
        self.L_A = LexicalAnalyzer()
        self.lexemes = []
        self.counter = 0
        self.lex = (-1, -1)
        self.error = ""

    def parse(self, text):
        self.error = ""
        self.L_A.get_string(text)
        self.L_A.scan()
        if self.L_A.error:
            self.err_proc("Lexic error")
            return False
        self.lexemes = self.L_A.result
        print(self.lexemes)
        self.counter = 0
        self.program()
        return not self.error

    def gl(self):
        if self.counter < len(self.lexemes):
            print(self.lex)
            self.lex = self.lexemes[self.counter]
            print(self.lex)
            self.counter += 1
        else:
            self.err_proc("Lexemes ended")

    def EQ(self, check_lex):
        if check_lex in TW:
            return (1, TW.index(check_lex) + 1) == self.lex
        if check_lex in TL:
            return (2, TL.index(check_lex) + 1) == self.lex
        if check_lex in self.L_A.TN:
            return (3, self.L_A.TN.index(check_lex) + 1) == self.lex
        if check_lex in self.L_A.TI:
            return (4, self.L_A.TI.index(check_lex) + 1) == self.lex
        return False

    def ID(self):
        return self.lex[0] == 4 and 0 < self.lex[1] <= len(self.L_A.TI)

    def NUM(self):
        return self.lex[0] == 3 and 0 < self.lex[1] <= len(self.L_A.TN)

    def err_proc(self, error):
        print(f"Err: {error}")
        self.error = f"Error: {error}"

    def program(self):
        self.gl()
        if self.EQ("{"):
            self.gl()
            self.body()
            print(f"1: {self.lex}")
            while self.EQ(";"):
                self.gl()
                if self.counter == len(self.lexemes):
                    break
                self.body()
            print(f"Вышли с {self.lex} под номером {self.counter}")
            if not self.EQ("}"):
                self.err_proc(3)
        else:
            self.err_proc(2)

    def body(self):
        if self.ID():
            self.ID_CHECK()
        elif self.EQ("if") or self.EQ("begin") or self.EQ("while") \
                or self.EQ("for") or self.EQ("readln") or self.EQ("writeln"):
            self.OPER()
        else:
            self.err_proc("! or empty")

    def ID_CHECK(self):
        self.gl()

        if self.EQ(":="):
            self.gl()
            self.EXPR()

        elif self.EQ(":") or self.EQ(","):
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("!")
                self.gl()

            if not self.EQ(":"):
                self.err_proc("!")
            self.gl()

            if not (self.EQ("integer") or self.EQ("real") or self.EQ("boolean")):
                self.err_proc("!")
            self.gl()
        else:
            self.err_proc("!")

    def REL(self):
        if self.EQ("NE") or self.EQ("EQ") or self.EQ("LT") or self.EQ("LE") or self.EQ("GT") or self.EQ("GE"):
            self.gl()
            return True
        return False

    def ADD(self):
        if self.EQ("plus") or self.EQ("min") or self.EQ("or"):
            self.gl()
            return True
        return False

    def MULT(self):
        if self.EQ("mult") or self.EQ("div") or self.EQ("and"):
            self.gl()
            return True
        return False

    def OPER(self):
        if self.ID():
            self.ASSIGN()
        elif self.EQ("begin"):
            self.gl()
            self.COMP()
        elif self.EQ("if"):
            self.gl()
            self.COND()
        elif self.EQ("for"):
            self.gl()
            self.FOR()
        elif self.EQ("while"):
            self.gl()
            self.WHILE()
        elif self.EQ("readln"):
            self.gl()
            self.INP()
        elif self.EQ("writeln"):
            self.gl()
            self.OUT()
        else:
            self.err_proc("!")

    def COMP(self):
        self.OPER()
        while self.EQ(";"):
            self.gl()
            self.OPER()
        if not self.EQ("end"):
            self.err_proc("!")
        self.gl()

    def COND(self):
        if self.EQ("("):
            self.gl()
            self.EXPR()
            if self.EQ(")"):
                self.gl()
                self.OPER()
                if self.EQ("else"):
                    self.gl()
                    self.OPER()
            else:
                self.err_proc("!")
        else:
            self.err_proc("!")

    def FOR(self):
        print("Дошли до for")
        self.ASSIGN()
        print(f"После assign: {self.lex}")
        if self.EQ("to"):
            self.gl()
            self.EXPR()
            if self.EQ("step"):
                self.gl()
                self.EXPR()
            self.OPER()
            if self.EQ("next"):
                self.gl()
            else:
                self.err_proc("!")
        else:
            self.err_proc("!")

    def WHILE(self):
        if self.EQ("("):
            self.gl()
            self.EXPR()
            if self.EQ(")"):
                self.gl()
                self.OPER()
            else:
                self.err_proc("!")
        else:
            self.err_proc("!")

    def INP(self):
        if self.ID():
            self.gl()
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("!")
                self.gl()
        else:
            self.err_proc("!")

    def OUT(self):
        self.EXPR()
        while self.EQ(","):
            self.gl()
            self.EXPR()

    def ASSIGN(self):
        if self.ID():
            self.gl()
            if self.EQ(":="):
                self.gl()
                self.EXPR()
            else:
                self.err_proc("!")
        else:
            self.err_proc("!")

    def EXPR(self):
        self.OPERAND()

        while self.REL():
            self.OPERAND()

    def OPERAND(self):
        self.TERM()
        while self.ADD():
            self.TERM()

    def TERM(self):
        self.FACT()
        while self.MULT():
            self.FACT()

    def FACT(self):
        if self.ID() or self.NUM() or self.EQ("true") or self.EQ("false"):
            print("Нашли множитель")
            self.gl()
        elif self.EQ("~"):
            self.gl()
            self.FACT()
        elif self.EQ("("):
            self.gl()
            self.EXPR()
            if not self.EQ(")"):
                self.err_proc("!")
            self.gl()
        else:
            self.err_proc("!")

# syntax.py
from lexis import LexicalAnalyzer, TW, TL


class SyntaxException(Exception):
    pass


class SyntaxAnalyzer:
    def __init__(self):
        self.L_A = LexicalAnalyzer()
        self.lexemes = []
        self.counter = 0
        self.lex = (-1, -1)

    def parse(self, text):
        self.L_A.get_string(text)
        self.L_A.scan()
        if self.L_A.error:
            print("Lexic error")
            return False
        self.lexemes = self.L_A.result
        self.counter = 0
        try:
            self.program()
        except SyntaxException:
            return False
        return True

    def gl(self):
        if self.counter < len(self.lexemes):
            self.lex = self.lexemes[self.counter]
            self.counter += 1
        else:
            self.err_proc("Unexpected end of input")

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
        raise SyntaxException(error)

    def program(self):
        self.gl()
        if self.EQ("{"):
            self.gl()
            self.body()
            if not self.EQ(";"):
                self.err_proc("Program: expected ';'")
            self.gl()
            while not self.EQ("}"):
                self.body()
                if not self.EQ(";"):
                    self.err_proc("Program: expected ';'")
                self.gl()
            if self.counter < len(self.lexemes):
                self.err_proc("Program: unexpected tokens after '}'")
        else:
            self.err_proc("Program: expected '{'")

    def body(self):
        if self.ID():
            self.ID_CHECK()
        elif self.EQ("if") or self.EQ("begin") or self.EQ("while") \
                or self.EQ("for") or self.EQ("readln") or self.EQ("writeln"):
            self.OPER()
        else:
            self.err_proc("Body: expected operator or description")

    def ID_CHECK(self):
        self.gl()

        if self.EQ(":="):
            self.gl()
            self.EXPR()

        elif self.EQ(":") or self.EQ(","):
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("Description: expected identifier after ','")
                self.gl()

            if not self.EQ(":"):
                self.err_proc("Description: expected ':'")
            self.gl()

            if not (self.EQ("integer") or self.EQ("real") or self.EQ("boolean")):
                self.err_proc("Description: expected type (integer, real, boolean)")
            self.gl()
        else:
            self.err_proc("ID_CHECK: expected ':=' or ':'")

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
            self.err_proc("Operator: unexpected token")

    def COMP(self):
        self.OPER()
        while self.EQ(";"):
            self.gl()
            self.OPER()
        if not self.EQ("end"):
            self.err_proc("Compound: expected 'end'")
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
                self.err_proc("Conditional: expected ')'")
        else:
            self.err_proc("Conditional: expected '('")

    def FOR(self):
        self.ASSIGN()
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
                self.err_proc("For: expected 'next'")
        else:
            self.err_proc("For: expected 'to'")

    def WHILE(self):
        if self.EQ("("):
            self.gl()
            self.EXPR()
            if self.EQ(")"):
                self.gl()
                self.OPER()
            else:
                self.err_proc("While: expected ')'")
        else:
            self.err_proc("While: expected '('")

    def INP(self):
        if self.ID():
            self.gl()
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("Input: expected identifier after ','")
                self.gl()
        else:
            self.err_proc("Input: expected identifier")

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
                self.err_proc("Assign: expected ':='")
        else:
            self.err_proc("Assign: expected identifier")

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
            self.gl()
        elif self.EQ("~"):
            self.gl()
            self.FACT()
        elif self.EQ("("):
            self.gl()
            self.EXPR()
            if not self.EQ(")"):
                self.err_proc("Factor: expected ')'")
            self.gl()
        else:
            self.err_proc("Factor: expected identifier, number, boolean, '~' or '('")
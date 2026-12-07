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
        self.TI = []
        self.types = []

    def parse(self, text):
        self.L_A.get_string(text)
        self.L_A.scan()
        if self.L_A.error:
            print("Lexic error")
            return False
        self.lexemes = self.L_A.result
        self.TI = [(x, "") for x in self.L_A.TI]
        self.types = []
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
        variables = [self.lex]
        self.gl()

        if self.EQ(":="):
            type1 = self.check_descr(variables.pop())
            self.gl()
            self.EXPR()
            if type1 != self.check_oper():
                self.err_proc("")
        elif self.EQ(":") or self.EQ(","):
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("Description: expected identifier after ','")
                if self.lex in variables:
                    self.err_proc("Semantic: duplicate declaration")
                variables.append(self.lex)
                self.gl()
            if not self.EQ(":"):
                self.err_proc("Description: expected ':'")
            self.gl()

            if self.EQ("integer"):
                self.set_type(variables, "integer")
                self.gl()
            elif self.EQ("real"):
                self.set_type(variables, "real")
                self.gl()
            elif self.EQ("boolean"):
                self.set_type(variables, "boolean")
                self.gl()
            else:
                self.err_proc("Description: expected type (integer, real, boolean)")

        else:
            self.err_proc("ID_CHECK: expected ':=' or ':'")

    def REL(self):
        coms = ["NE", "EQ", "LT", "LE", "GT", "GE"]
        found = [com for com in coms if self.EQ(com)]
        if found:
            self.types.append(found[0])
            self.gl()
            return True
        return False

    def ADD(self):
        coms = ["plus", "min", "or"]
        found = [com for com in coms if self.EQ(com)]
        if found:
            self.types.append(found[0])
            self.gl()
            return True
        return False

    def MULT(self):
        coms = ["mult", "div", "and"]
        found = [com for com in coms if self.EQ(com)]
        if found:
            self.types.append(found[0])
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
            if self.check_oper() != "boolean":
                self.err_proc("")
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
            if self.check_oper() != "integer":
                self.err_proc("")
            if self.EQ("step"):
                self.gl()
                self.EXPR()
                if self.check_oper() != "integer":
                    self.err_proc("")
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
            if self.check_oper() != "boolean":
                self.err_proc("")
            if self.EQ(")"):
                self.gl()
                self.OPER()
            else:
                self.err_proc("While: expected ')'")
        else:
            self.err_proc("While: expected '('")

    def INP(self):
        if self.ID():
            self.check_descr(self.lex)
            self.gl()
            while self.EQ(","):
                self.gl()
                if not self.ID():
                    self.err_proc("Input: expected identifier after ','")
                self.check_descr(self.lex)
                self.gl()
        else:
            self.err_proc("Input: expected identifier")

    def OUT(self):
        self.EXPR()
        self.check_oper()
        while self.EQ(","):
            self.gl()
            self.EXPR()
            self.check_oper()

    def ASSIGN(self):
        if self.ID():
            type1 = self.check_descr(self.lex)
            self.gl()
            if self.EQ(":="):
                self.gl()
                self.EXPR()
                if type1 != self.check_oper():
                    self.err_proc("")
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
        if self.ID():
            self.types.append(self.check_descr(self.lex))
            self.gl()
        elif self.NUM():
            self.types.append("integer" if type(self.L_A.TN[self.lex[1] - 1]) == int else "real")
            self.gl()
        elif self.EQ("true") or self.EQ("false"):
            self.types.append("boolean")
            self.gl()
        elif self.EQ("~"):
            self.gl()
            self.FACT()
            if self.types[-1] != "boolean":
                self.err_proc("")
        elif self.EQ("("):
            self.gl()
            buffer = self.types
            self.types = []
            self.EXPR()
            self.types = buffer + [self.check_oper()]
            if not self.EQ(")"):
                self.err_proc("Factor: expected ')'")
            self.gl()
        else:
            self.err_proc("Factor: expected identifier, number, boolean, '~' or '('")

    def set_type(self, variables, type):
        for var in variables:
            if self.TI[var[1] - 1][1]:
                self.err_proc("Semantic: duplicate declaration")
            self.TI[var[1] - 1] = (self.TI[var[1] - 1][0], type)
        print(self.TI)

    def check_descr(self, id):
        if not self.TI[id[1] - 1][1]:
            self.err_proc("Semantic: identifier not declared")
        return self.TI[id[1] - 1][1]

    def check_oper(self):
        print(self.types)
        mult = ["mult", "div", "and"]
        mult_indices = [self.types.index(com) for com in mult if com in self.types]
        while mult_indices:
            ind = mult_indices.pop()
            if self.types[ind - 1] == self.types[ind + 1] and (
                    (self.types[ind] != "and") == (self.types[ind - 1] != "boolean")):
                pass
            else:
                self.err_proc("")
            new_type = self.types[ind + 1]
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, new_type)
            mult_indices = [self.types.index(com) for com in mult if com in self.types]
        print(f"after mult: {self.types}")
        add = ["plus", "min", "or"]
        add_indices = [self.types.index(com) for com in add if com in self.types]
        while add_indices:
            ind = add_indices.pop()
            if self.types[ind - 1] == self.types[ind + 1] and (
                    (self.types[ind] != "or") == (self.types[ind - 1] != "boolean")):
                pass
            else:
                self.err_proc("")
            new_type = self.types[ind + 1]
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, new_type)
            add_indices = [self.types.index(com) for com in add if com in self.types]
        print(f"after add: {self.types}")
        rel = ["NE", "EQ", "LT", "LE", "GT", "GE"]
        rel_indices = [self.types.index(com) for com in rel if com in self.types]
        while rel_indices:
            ind = rel_indices.pop()
            if self.types[ind - 1] != self.types[ind + 1] or self.types[ind - 1] != "integer":
                self.err_proc("")
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, "boolean")
            rel_indices = [self.types.index(com) for com in rel if com in self.types]
        print(f"after rel: {self.types}")
        if len(self.types) != 1:
            self.err_proc("")
        return self.types.pop()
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
        self.error_message = ""

    def parse(self, text):
        self.error_message = ""

        self.L_A.get_string(text)
        self.L_A.scan()

        if self.L_A.error:
            self.error_message = "Lexical error: invalid source"
            return False

        self.lexemes = self.L_A.result
        self.TI = [(x, "") for x in self.L_A.TI]
        self.types = []
        self.counter = 0

        try:
            self.program()
        except SyntaxException as e:
            if not self.error_message:
                self.error_message = str(e)
            return False

        return True

    def gl(self):
        if self.counter < len(self.lexemes):
            self.lex = self.lexemes[self.counter]
            self.counter += 1
        else:
            self.err_proc("Syntax: unexpected end of input")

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
        self.error_message = error
        raise SyntaxException(error)

    def program(self):
        self.gl()

        if self.EQ("{"):
            self.gl()
            self.body()

            if not self.EQ(";"):
                self.err_proc("Syntax: expected ';' after program element")

            self.gl()

            while not self.EQ("}"):
                self.body()

                if not self.EQ(";"):
                    self.err_proc("Syntax: expected ';' after program element")

                self.gl()

            if self.counter < len(self.lexemes):
                self.err_proc("Syntax: unexpected tokens after '}'")
        else:
            self.err_proc("Syntax: expected '{' at program start")

    def body(self):
        if self.ID():
            self.ID_CHECK()
        elif self.EQ("if") or self.EQ("begin") or self.EQ("while") \
                or self.EQ("for") or self.EQ("readln") or self.EQ("writeln"):
            self.OPER()
        else:
            self.err_proc("Syntax: expected operator or description")

    def ID_CHECK(self):
        variables = [self.lex]
        self.gl()

        if self.EQ(":="):
            type1 = self.check_descr(variables.pop())
            self.gl()
            self.EXPR()

            if type1 != self.check_oper():
                self.err_proc("Semantic: assignment type mismatch")

        elif self.EQ(":") or self.EQ(","):
            while self.EQ(","):
                self.gl()

                if not self.ID():
                    self.err_proc("Syntax: expected identifier after ',' in description")

                if self.lex in variables:
                    self.err_proc("Semantic: duplicate identifier in one declaration")

                variables.append(self.lex)
                self.gl()

            if not self.EQ(":"):
                self.err_proc("Syntax: expected ':' in description")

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
                self.err_proc("Syntax: expected type integer, real or boolean")

        else:
            self.err_proc("Syntax: expected ':=' or ':' after identifier")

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
            self.err_proc("Syntax: expected operator")

    def COMP(self):
        self.OPER()

        while self.EQ(";"):
            self.gl()
            self.OPER()

        if not self.EQ("end"):
            self.err_proc("Syntax: expected 'end' in compound operator")

        self.gl()

    def COND(self):
        if self.EQ("("):
            self.gl()
            self.EXPR()

            if self.check_oper() != "boolean":
                self.err_proc("Semantic: if condition must be boolean")

            if self.EQ(")"):
                self.gl()
                self.OPER()

                if self.EQ("else"):
                    self.gl()
                    self.OPER()
            else:
                self.err_proc("Syntax: expected ')' after if condition")
        else:
            self.err_proc("Syntax: expected '(' after 'if'")

    def FOR(self):
        if not self.ID():
            self.err_proc("Syntax: expected identifier after 'for'")

        if self.check_descr(self.lex) != "integer":
            self.err_proc("Semantic: for counter must be integer")

        self.ASSIGN()

        if self.EQ("to"):
            self.gl()
            self.EXPR()

            if self.check_oper() != "integer":
                self.err_proc("Semantic: for 'to' expression must be integer")

            if self.EQ("step"):
                self.gl()
                self.EXPR()

                if self.check_oper() != "integer":
                    self.err_proc("Semantic: for 'step' expression must be integer")

            self.OPER()

            if self.EQ("next"):
                self.gl()
            else:
                self.err_proc("Syntax: expected 'next' in for operator")
        else:
            self.err_proc("Syntax: expected 'to' in for operator")

    def WHILE(self):
        if self.EQ("("):
            self.gl()
            self.EXPR()

            if self.check_oper() != "boolean":
                self.err_proc("Semantic: while condition must be boolean")

            if self.EQ(")"):
                self.gl()
                self.OPER()
            else:
                self.err_proc("Syntax: expected ')' after while condition")
        else:
            self.err_proc("Syntax: expected '(' after 'while'")

    def INP(self):
        if self.ID():
            self.check_descr(self.lex)
            self.gl()

            while self.EQ(","):
                self.gl()

                if not self.ID():
                    self.err_proc("Syntax: expected identifier after ',' in readln")

                self.check_descr(self.lex)
                self.gl()
        else:
            self.err_proc("Syntax: expected identifier after 'readln'")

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
                    self.err_proc("Semantic: assignment type mismatch")
            else:
                self.err_proc("Syntax: expected ':=' in assignment")
        else:
            self.err_proc("Syntax: expected identifier in assignment")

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
            self.types.append(
                "integer" if type(self.L_A.TN[self.lex[1] - 1]) == int else "real"
            )
            self.gl()
        elif self.EQ("true") or self.EQ("false"):
            self.types.append("boolean")
            self.gl()
        elif self.EQ("~"):
            self.gl()
            self.FACT()

            if self.types[-1] != "boolean":
                self.err_proc("Semantic: '~' requires boolean operand")
        elif self.EQ("("):
            self.gl()

            buffer = self.types
            self.types = []

            self.EXPR()

            self.types = buffer + [self.check_oper()]

            if not self.EQ(")"):
                self.err_proc("Syntax: expected ')' in parenthesized expression")

            self.gl()
        else:
            self.err_proc(
                "Syntax: expected identifier, number, boolean, '~' or '(' in factor"
            )

    def set_type(self, variables, type):
        for var in variables:
            if self.TI[var[1] - 1][1]:
                self.err_proc("Semantic: duplicate declaration")

            self.TI[var[1] - 1] = (self.TI[var[1] - 1][0], type)

    def check_descr(self, id):
        if not self.TI[id[1] - 1][1]:
            self.err_proc("Semantic: identifier not declared")

        return self.TI[id[1] - 1][1]

    def check_oper(self):
        mult = ["mult", "div", "and"]
        mult_indices = [self.types.index(com) for com in mult if com in self.types]

        while mult_indices:
            ind = mult_indices.pop()

            if self.types[ind - 1] == self.types[ind + 1] and (
                    (self.types[ind] != "and") == (self.types[ind - 1] != "boolean")
            ):
                pass
            else:
                self.err_proc(
                    "Semantic: invalid operand types for multiplication group operation"
                )

            new_type = self.types[ind + 1]

            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, new_type)

            mult_indices = [self.types.index(com) for com in mult if com in self.types]

        add = ["plus", "min", "or"]
        add_indices = [self.types.index(com) for com in add if com in self.types]

        while add_indices:
            ind = add_indices.pop()

            if self.types[ind - 1] == self.types[ind + 1] and (
                    (self.types[ind] != "or") == (self.types[ind - 1] != "boolean")
            ):
                pass
            else:
                self.err_proc(
                    "Semantic: invalid operand types for addition group operation"
                )

            new_type = self.types[ind + 1]

            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, new_type)

            add_indices = [self.types.index(com) for com in add if com in self.types]

        rel = ["NE", "EQ", "LT", "LE", "GT", "GE"]
        rel_indices = [self.types.index(com) for com in rel if com in self.types]

        while rel_indices:
            ind = rel_indices.pop()

            if self.types[ind - 1] != self.types[ind + 1] or self.types[ind - 1] != "integer":
                self.err_proc("Semantic: relation operands must be integer")

            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.pop(ind - 1)
            self.types.insert(ind - 1, "boolean")

            rel_indices = [self.types.index(com) for com in rel if com in self.types]

        if len(self.types) != 1:
            self.err_proc("Semantic: cannot determine expression type")

        return self.types.pop()
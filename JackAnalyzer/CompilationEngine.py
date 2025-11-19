class CompilationEngine:
    def __init__(self, tokenizer, output_file):
        self.tokenizer = tokenizer
        self.output = open(output_file, 'w', encoding='utf-8')
        self.indent_level = 0

    def _write(self, text):
        self.output.write("  " * self.indent_level + text + "\n")

    def _write_token(self, token_type, value):
        self._write(f"<{token_type}> {value} </{token_type}>")

    def _process(self, expected_values):
        if not self.tokenizer.hasMoreTokens():
            raise SyntaxError(f"Expected {expected_values} but no more tokens")

        token_type, value = self.tokenizer.get_current_token()

        # Si expected_values es None, acepta cualquier token
        if expected_values is None:
            self._write_token(token_type, value)
            self.tokenizer.advance()
            return

        if isinstance(expected_values, list):
            if value not in expected_values:
                raise SyntaxError(f"Expected one of {expected_values} but got {value}")
        elif value != expected_values:
            raise SyntaxError(f"Expected {expected_values} but got {value}")

        self._write_token(token_type, value)
        self.tokenizer.advance()

    def _process_identifier(self):
        if self.tokenizer.tokenType() != self.tokenizer.IDENTIFIER:
            token_type, value = self.tokenizer.get_current_token()
            raise SyntaxError(f"Expected identifier but got {value}")
        self._process(None)

    def _process_type(self):
        if (self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
            self.tokenizer.keyword() in ['int', 'char', 'boolean']):
            self._process(None)
        elif self.tokenizer.tokenType() == self.tokenizer.IDENTIFIER:
            self._process(None)
        else:
            token_type, value = self.tokenizer.get_current_token()
            raise SyntaxError(f"Expected type but got {value}")

    def compileClass(self):
        self._write("<class>")
        self.indent_level += 1

        self._process('class')
        self._process_identifier()  # Nombre de la clase
        self._process('{')

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
               self.tokenizer.keyword() in ['static', 'field']):
            self.compileClassVarDec()

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
               self.tokenizer.keyword() in ['constructor', 'function', 'method']):
            self.compileSubroutine()

        self._process('}')

        self.indent_level -= 1
        self._write("</class>")
        self.output.close()

    def compileClassVarDec(self):
        self._write("<classVarDec>")
        self.indent_level += 1
        self._process(['static', 'field'])
        self._process_type()  # Tipo
        self._process_identifier()  # Nombre de variable

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
               self.tokenizer.symbol() == ','):
            self._process(',')
            self._process_identifier()  # Nombre de variable adicional

        self._process(';')
        self.indent_level -= 1
        self._write("</classVarDec>")

    def compileSubroutine(self):
        self._write("<subroutineDec>")
        self.indent_level += 1
        self._process(['constructor', 'function', 'method'])

        if (self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
            self.tokenizer.keyword() == 'void'):
            self._process('void')
        else:
            self._process_type()  # Tipo de retorno

        self._process_identifier()  # Nombre del subroutine
        self._process('(')
        self.compileParameterList()
        self._process(')')
        self.compileSubroutineBody()
        self.indent_level -= 1
        self._write("</subroutineDec>")

    def compileParameterList(self):
        self._write("<parameterList>")
        self.indent_level += 1

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() in [self.tokenizer.KEYWORD, self.tokenizer.IDENTIFIER]):

            self._process_type()  # Tipo de parámetro
            self._process_identifier()  # Nombre de parámetro

            while (self.tokenizer.hasMoreTokens() and
                   self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
                   self.tokenizer.symbol() == ','):
                self._process(',')
                self._process_type()  # Tipo de parámetro
                self._process_identifier()  # Nombre de parámetro

        self.indent_level -= 1
        self._write("</parameterList>")

    def compileSubroutineBody(self):
        self._write("<subroutineBody>")
        self.indent_level += 1
        self._process('{')

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
               self.tokenizer.keyword() == 'var'):
            self.compileVarDec()

        self.compileStatements()
        self._process('}')
        self.indent_level -= 1
        self._write("</subroutineBody>")

    def compileVarDec(self):
        self._write("<varDec>")
        self.indent_level += 1
        self._process('var')
        self._process_type()  # Tipo
        self._process_identifier()  # Nombre de variable

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
               self.tokenizer.symbol() == ','):
            self._process(',')
            self._process_identifier()  # Nombre de variable adicional

        self._process(';')
        self.indent_level -= 1
        self._write("</varDec>")

    def compileStatements(self):
        self._write("<statements>")
        self.indent_level += 1

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.KEYWORD):

            statement_type = self.tokenizer.keyword()

            if statement_type == 'let':
                self.compileLet()
            elif statement_type == 'if':
                self.compileIf()
            elif statement_type == 'while':
                self.compileWhile()
            elif statement_type == 'do':
                self.compileDo()
            elif statement_type == 'return':
                self.compileReturn()
            else:
                break

        self.indent_level -= 1
        self._write("</statements>")

    def compileLet(self):
        self._write("<letStatement>")
        self.indent_level += 1
        self._process('let')
        self._process_identifier()  # Nombre de variable

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
            self.tokenizer.symbol() == '['):
            self._process('[')
            self.compileExpression()
            self._process(']')

        self._process('=')
        self.compileExpression()
        self._process(';')
        self.indent_level -= 1
        self._write("</letStatement>")

    def compileIf(self):
        self._write("<ifStatement>")
        self.indent_level += 1
        self._process('if')
        self._process('(')
        self.compileExpression()
        self._process(')')
        self._process('{')
        self.compileStatements()
        self._process('}')

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() == self.tokenizer.KEYWORD and
            self.tokenizer.keyword() == 'else'):
            self._process('else')
            self._process('{')
            self.compileStatements()
            self._process('}')

        self.indent_level -= 1
        self._write("</ifStatement>")

    def compileWhile(self):
        self._write("<whileStatement>")
        self.indent_level += 1
        self._process('while')
        self._process('(')
        self.compileExpression()
        self._process(')')
        self._process('{')
        self.compileStatements()
        self._process('}')
        self.indent_level -= 1
        self._write("</whileStatement>")

    def compileDo(self):
        self._write("<doStatement>")
        self.indent_level += 1
        self._process('do')
        self._process_identifier()  # Nombre de subrutina o clase

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() == self.tokenizer.SYMBOL):

            if self.tokenizer.symbol() == '(':
                self._process('(')
                self.compileExpressionList()
                self._process(')')
            elif self.tokenizer.symbol() == '.':
                self._process('.')
                self._process_identifier()  # Nombre de subrutina
                self._process('(')
                self.compileExpressionList()
                self._process(')')

        self._process(';')
        self.indent_level -= 1
        self._write("</doStatement>")

    def compileReturn(self):
        self._write("<returnStatement>")
        self.indent_level += 1
        self._process('return')

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() != self.tokenizer.SYMBOL and
            self.tokenizer.symbol() != ';'):
            self.compileExpression()

        self._process(';')
        self.indent_level -= 1
        self._write("</returnStatement>")

    def compileExpression(self):
        self._write("<expression>")
        self.indent_level += 1
        self.compileTerm()

        while (self.tokenizer.hasMoreTokens() and
               self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
               self.tokenizer.symbol() in ['+', '-', '*', '/', '&', '|', '<', '>', '=']):
            self._process(None)
            self.compileTerm()

        self.indent_level -= 1
        self._write("</expression>")

    def compileTerm(self):
        self._write("<term>")
        self.indent_level += 1

        token_type = self.tokenizer.tokenType()

        if token_type == self.tokenizer.INT_CONST:
            self._process(None)
        elif token_type == self.tokenizer.STRING_CONST:
            self._process(None)
        elif token_type == self.tokenizer.KEYWORD:
            self._process(['true', 'false', 'null', 'this'])
        elif token_type == self.tokenizer.SYMBOL and self.tokenizer.symbol() == '(':
            self._process('(')
            self.compileExpression()
            self._process(')')
        elif token_type == self.tokenizer.SYMBOL and self.tokenizer.symbol() in ['-', '~']:
            self._process(None)
            self.compileTerm()
        elif token_type == self.tokenizer.IDENTIFIER:
            self._process_identifier()

            if (self.tokenizer.hasMoreTokens() and
                self.tokenizer.tokenType() == self.tokenizer.SYMBOL):

                next_symbol = self.tokenizer.symbol()

                if next_symbol == '[':
                    self._process('[')
                    self.compileExpression()
                    self._process(']')
                elif next_symbol == '(':
                    self._process('(')
                    self.compileExpressionList()
                    self._process(')')
                elif next_symbol == '.':
                    self._process('.')
                    self._process_identifier()
                    self._process('(')
                    self.compileExpressionList()
                    self._process(')')

        self.indent_level -= 1
        self._write("</term>")

    def compileExpressionList(self):
        self._write("<expressionList>")
        self.indent_level += 1

        if (self.tokenizer.hasMoreTokens() and
            self.tokenizer.tokenType() != self.tokenizer.SYMBOL and
            self.tokenizer.symbol() != ')'):

            self.compileExpression()

            while (self.tokenizer.hasMoreTokens() and
                   self.tokenizer.tokenType() == self.tokenizer.SYMBOL and
                   self.tokenizer.symbol() == ','):
                self._process(',')
                self.compileExpression()

        self.indent_level -= 1
        self._write("</expressionList>")
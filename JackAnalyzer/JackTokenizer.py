import re

class JackTokenizer:
    KEYWORD = "keyword"
    SYMBOL = "symbol"
    IDENTIFIER = "identifier"
    INT_CONST = "integerConstant"
    STRING_CONST = "stringConstant"
    
    KEYWORDS = {
        'class', 'constructor', 'function', 'method', 'field', 'static',
        'var', 'int', 'char', 'boolean', 'void', 'true', 'false',
        'null', 'this', 'let', 'do', 'if', 'else', 'while', 'return'
    }
    
    SYMBOLS = {'{', '}', '(', ')', '[', ']', '.', ',', ';', '+', '-', 
               '*', '/', '&', '|', '<', '>', '=', '~'}
    
    SYMBOL_MAP = {'<': '&lt;', '>': '&gt;', '"': '&quot;', '&': '&amp;'}
    
    def __init__(self, input_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            self.lines = f.readlines()
        
        self.tokens = []
        self.current_token_index = -1
        self._tokenize()
    
    def _tokenize(self):
        in_comment = False
        in_string = False
        current_string = ""
        
        for line in self.lines:
            line = line.strip()
            if not line or line.startswith('//'):
                continue
                
            i = 0
            while i < len(line):
                char = line[i]
                
                # Skip comments
                if not in_comment and char == '/' and i + 1 < len(line) and line[i+1] == '*':
                    in_comment = True
                    i += 2
                    continue
                elif in_comment and char == '*' and i + 1 < len(line) and line[i+1] == '/':
                    in_comment = False
                    i += 2
                    continue
                elif in_comment:
                    i += 1
                    continue
                elif char == '/' and i + 1 < len(line) and line[i+1] == '/':
                    break
                
                # Handle string constants
                if char == '"' and not in_string:
                    in_string = True
                    current_string = ""
                    i += 1
                    continue
                elif char == '"' and in_string:
                    self.tokens.append((self.STRING_CONST, current_string))
                    in_string = False
                    i += 1
                    continue
                elif in_string:
                    current_string += char
                    i += 1
                    continue
                
                # Handle symbols
                if char in self.SYMBOLS:
                    self.tokens.append((self.SYMBOL, char))
                    i += 1
                    continue
                
                # Handle whitespace
                if char.isspace():
                    i += 1
                    continue
                
                # Handle identifiers and keywords
                if char.isalpha() or char == '_':
                    token = char
                    i += 1
                    while i < len(line) and (line[i].isalnum() or line[i] == '_'):
                        token += line[i]
                        i += 1
                    
                    if token in self.KEYWORDS:
                        self.tokens.append((self.KEYWORD, token))
                    else:
                        self.tokens.append((self.IDENTIFIER, token))
                    continue
                
                # Handle integer constants
                if char.isdigit():
                    token = char
                    i += 1
                    while i < len(line) and line[i].isdigit():
                        token += line[i]
                        i += 1
                    self.tokens.append((self.INT_CONST, token))
                    continue
                
                i += 1
        
        self.current_token_index = 0
    
    def hasMoreTokens(self):
        return self.current_token_index < len(self.tokens)
    
    def advance(self):
        if self.hasMoreTokens():
            self.current_token_index += 1
    
    def tokenType(self):
        if not self.hasMoreTokens():
            return None
        return self.tokens[self.current_token_index][0]
    
    def keyword(self):
        if self.tokenType() == self.KEYWORD:
            return self.tokens[self.current_token_index][1]
        return None
    
    def symbol(self):
        if self.tokenType() == self.SYMBOL:
            symbol = self.tokens[self.current_token_index][1]
            return self.SYMBOL_MAP.get(symbol, symbol)
        return None
    
    def identifier(self):
        if self.tokenType() == self.IDENTIFIER:
            return self.tokens[self.current_token_index][1]
        return None
    
    def intVal(self):
        if self.tokenType() == self.INT_CONST:
            return int(self.tokens[self.current_token_index][1])
        return None
    
    def stringVal(self):
        if self.tokenType() == self.STRING_CONST:
            return self.tokens[self.current_token_index][1]
        return None
    
    def get_current_token(self):
        if not self.hasMoreTokens():
            return None
        token_type, value = self.tokens[self.current_token_index]
        
        if token_type == self.SYMBOL:
            value = self.SYMBOL_MAP.get(value, value)
        
        return token_type, value
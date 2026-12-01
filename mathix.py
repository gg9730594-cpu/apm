import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import re
import math
import random
import sympy as sp
import matplotlib.pyplot as plt

SEMANTIC_TYPES = {
    's': 'Area',
    'v': 'Volume',
    'p': 'Perimeter',
    'r': 'Radius',
    'd': 'Diameter',
}


class MathixValue:
    def __init__(self, value, unit_type='Number'):
        self.value = value
        self.unit_type = unit_type

    def to_number(self):
        if isinstance(self.value, str):
            try:
                return float(self.value) if '.' in self.value else int(self.value)
            except ValueError:
                raise TypeError(f"Строку '{self.value}' нельзя использовать в математике")
        return self.value

    def __repr__(self):
        if self.unit_type not in ('Number', 'String', 'Int', 'Float'):
            return f"{self.value} ({self.unit_type})"
        return str(self.value)


TOKEN_SPEC = list((
    ('COMMENT',  r'//.*'),
    ('NUMBER',   r'\d+(\.\d+)?'),
    ('STRING',   r'"[^"]*"'),
    ('ID',       r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('OP',       r'[+\-*/^]'),
    ('ASSIGN',   r'='),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('LBRACKET', r'\['),
    ('RBRACKET', r'\]'),
    ('COLON',    r':'),
    ('DOT',      r'\.'),
    ('COMMA',    r','),
    ('SEMI',     r';'),
    ('SKIP',     r'[ \t]+'),
))


def tokenize(code):
    tokens = list()
    indent_stack = list((0,))
    regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

    for line_num, raw_line in enumerate(code.splitlines(), 1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith('//'):
            continue

        indent = len(raw_line) - len(raw_line.lstrip(' \t'))
        if indent > indent_stack[-1]:
            indent_stack.append(indent)
            tokens.append(('INDENT', indent))
        else:
            while indent < indent_stack[-1]:
                indent_stack.pop()
                tokens.append(('DEDENT', indent))
            if indent != indent_stack[-1]:
                raise IndentationError(f"Ошибка отступа на строке {line_num}")

        for match in re.finditer(regex, raw_line):
            kind = match.lastgroup
            val = match.group()
            if kind in ('SKIP', 'COMMENT'):
                continue
            if kind == 'NUMBER':
                val = float(val) if '.' in val else int(val)
            elif kind == 'STRING':
                val = val[1:-1]
            tokens.append((kind, val))

    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(('DEDENT', 0))

    tokens.append(('EOF', None))
    return tokens


class MathixInterpreter:
    def __init__(self):
        self.tokens = list()
        self.pos = 0
        self.global_vars = {}
        self.functions = {}
        self.imported_modules = set()

    def execute(self, code):
        self.tokens = tokenize(code)
        self.pos = 0
        while self.peek_type() != 'EOF':
            self.parse_statement(local_scope=None)

    def load_mathix_module(self, mod_name):
        if mod_name in self.imported_modules:
            return
        mod_dir = Path.home() / ".mathix" / "modules" / mod_name
        manifest = mod_dir / "module.xml"
        if not manifest.exists():
            raise ImportError(f"Модуль '{mod_name}' не установлен. Установите через mpm.py")
        root = ET.parse(manifest).getroot()
        entry_file = root.findtext("entry") or "main.mtx"
        entry_path = mod_dir / entry_file
        if not entry_path.exists():
            raise FileNotFoundError(f"Файл '{entry_file}' не найден в модуле '{mod_name}'")

        self.imported_modules.add(mod_name)
        mod_code = entry_path.read_text(encoding="utf-8")
        saved_tokens, saved_pos = self.tokens, self.pos
        try:
            self.execute(mod_code)
        finally:
            self.tokens, self.pos = saved_tokens, saved_pos

    def peek(self, offset=0):
        if self.pos + offset < len(self.tokens):
            return self.tokens[self.pos + offset]
        return ('EOF', None)

    def peek_type(self, offset=0):
        tok_type, _ = self.peek(offset)
        return tok_type

    def peek_val(self, offset=0):
        _, tok_val = self.peek(offset)
        return tok_val

    def consume(self, expected_type=None, expected_val=None):
        tok_type, tok_val = self.peek()
        if expected_type and tok_type != expected_type:
            raise SyntaxError(f"Ожидался {expected_type}, получен {tok_type} ({tok_val})")
        if expected_val and tok_val != expected_val:
            raise SyntaxError(f"Ожидалось '{expected_val}', получено '{tok_val}'")
        self.pos += 1
        return tok_val

    def get_var(self, name, local_scope):
        if local_scope is not None and name in local_scope:
            return local_scope[name]
        if name in self.global_vars:
            return self.global_vars[name]
        raise NameError(f"Error: variable '{name}' is not defined")

    def set_var(self, name, val_obj, local_scope):
        if local_scope is not None:
            local_scope[name] = val_obj
        else:
            self.global_vars[name] = val_obj

    def parse_statement(self, local_scope=None):
        tok_type, tok_val = self.peek()

        # 0. Импорт модулей: import.module("name");
        if tok_type == 'ID' and tok_val == 'import':
            self.consume('ID', 'import')
            self.consume('DOT')
            self.consume('ID', 'module')
            self.consume('LPAREN')
            mod_name = self.consume('STRING')
            self.consume('RPAREN')
            self.consume('SEMI')
            self.load_mathix_module(mod_name)
            return

        # 1. Пакетная декларация: {var(x) = 10, var(y) = 25};
        if tok_type == 'LBRACE':
            self.consume('LBRACE')
            while self.peek_type() != 'RBRACE':
                self.parse_declaration(local_scope)
                if self.peek_type() == 'COMMA':
                    self.consume('COMMA')
                else:
                    break
            self.consume('RBRACE')
            self.consume('SEMI')

        # 2. Одиночная декларация: var(x) = ..., string(s) = ..., int(n) = ..., float(f) = ...
        elif tok_type == 'ID' and tok_val in ('var', 'string', 'int', 'float'):
            self.parse_declaration(local_scope)
            self.consume('SEMI')

        # 3. Типизированный словарь: dict.int("ages") = {"Alice": 20, "Bob": 25};
        elif tok_type == 'ID' and tok_val == 'dict':
            self.consume('ID', 'dict')
            self.consume('DOT')
            dict_type = self.consume('ID').lower()
            if dict_type not in ('int', 'float', 'string', 'var'):
                raise SyntaxError(f"Неизвестный тип словаря dict.{dict_type}")

            self.consume('LPAREN')
            dict_name = self.consume('STRING')
            self.consume('RPAREN')
            self.consume('ASSIGN')
            self.consume('LBRACE')

            result_dict = {}
            while self.peek_type() != 'RBRACE':
                k_type = self.peek_type()
                if k_type in ('STRING', 'NUMBER'):
                    key = self.consume(k_type)
                else:
                    raise SyntaxError(f"Ключ словаря должен быть строкой или числом, получено {k_type}")

                self.consume('COLON')
                raw_val = self.parse_value(local_scope)
                val = raw_val.value if isinstance(raw_val, MathixValue) else raw_val

                try:
                    if dict_type == 'int':
                        result_dict[key] = int(float(val))
                    elif dict_type == 'float':
                        result_dict[key] = float(val)
                    elif dict_type == 'string':
                        result_dict[key] = str(val)
                    else:
                        result_dict[key] = val
                except ValueError:
                    raise TypeError(f"Значение '{val}' не подходит для dict.{dict_type}")

                if self.peek_type() == 'COMMA':
                    self.consume('COMMA')
                else:
                    break

            self.consume('RBRACE')
            self.consume('SEMI')
            self.set_var(dict_name, MathixValue(result_dict, f'Dict<{dict_type}>'), local_scope)

        # 4. Объявление функции: function calc(a, b):
        elif tok_type == 'ID' and tok_val == 'function':
            self.consume('ID', 'function')
            func_name = self.consume('ID')
            self.consume('LPAREN')
            params = list()
            while self.peek_type() != 'RPAREN':
                params.append(self.consume('ID'))
                if self.peek_type() == 'COMMA':
                    self.consume('COMMA')
            self.consume('RPAREN')
            self.consume('COLON')
            self.consume('INDENT')

            body_tokens = self.collect_block_tokens()
            self.functions[func_name] = (params, body_tokens)

        # 5. Цикл: repeat <n> times:
        elif tok_type == 'ID' and tok_val == 'repeat':
            self.consume('ID', 'repeat')
            count = int(self.parse_math_expr(local_scope))
            self.consume('ID', 'times')
            self.consume('COLON')
            self.consume('INDENT')

            body_tokens = self.collect_block_tokens()
            for _ in range(max(0, count)):
                self.run_sub_tokens(body_tokens, local_scope)

        # 6. Преобразование типов: turn hello into int;
        elif tok_type == 'ID' and tok_val == 'turn':
            self.consume('ID', 'turn')
            var_name = self.consume('ID')
            self.consume('ID', 'into')
            target_type = self.consume('ID').lower()
            self.consume('SEMI')

            current_obj = self.get_var(var_name, local_scope)
            val = current_obj.value
            try:
                if target_type == 'int':
                    new_obj = MathixValue(int(float(val)), 'Int')
                elif target_type == 'float':
                    new_obj = MathixValue(float(val), 'Float')
                elif target_type == 'string':
                    new_obj = MathixValue(str(val), 'String')
                elif target_type == 'area':
                    new_obj = MathixValue(float(val), 'Area')
                elif target_type == 'volume':
                    new_obj = MathixValue(float(val), 'Volume')
                else:
                    raise TypeError(f"Неизвестный тип '{target_type}'")
            except ValueError:
                raise ValueError(f"Невозможно превратить '{val}' в {target_type}")

            self.set_var(var_name, new_obj, local_scope)

        # 7. Графики функций: graph.func(y = x^2) in (-5, 5);
        elif tok_type == 'ID' and tok_val == 'graph':
            self.consume('ID', 'graph')
            self.consume('DOT')
            method = self.consume('ID')
            self.consume('LPAREN')

            if method == 'func':
                dep_var = self.consume('ID')
                self.consume('ASSIGN')

                expr_start = self.pos
                paren_depth = 1
                while paren_depth > 0 and self.peek_type() != 'EOF':
                    t_type = self.peek_type()
                    if t_type == 'LPAREN':
                        paren_depth += 1
                    elif t_type == 'RPAREN':
                        paren_depth -= 1
                    if paren_depth > 0:
                        self.pos += 1
                self.consume('RPAREN')

                x_min, x_max = -10.0, 10.0
                if self.peek() == ('ID', 'in'):
                    self.consume('ID', 'in')
                    self.consume('LPAREN')
                    x_min = float(self.parse_math_expr(local_scope))
                    self.consume('COMMA')
                    x_max = float(self.parse_math_expr(local_scope))
                    self.consume('RPAREN')

                self.consume('SEMI')
                self.plot_function(dep_var, expr_start, x_min, x_max, local_scope)
            else:
                raise SyntaxError(f"Неизвестный метод graph.{method}")

        # 8. Вывод: output.text(...), output.var(...), output.dict("..."), output.irrational.<const>(a, b)
        elif tok_type == 'ID' and tok_val == 'output':
            self.consume('ID', 'output')
            self.consume('DOT')
            method = self.consume('ID')

            if method == 'irrational':
                self.consume('DOT')
                const_name = self.consume('ID').lower()
                self.consume('LPAREN')
                start = int(self.parse_math_expr(local_scope))
                self.consume('COMMA')
                end = int(self.parse_math_expr(local_scope))
                self.consume('RPAREN')
                self.consume('SEMI')
                self.print_irrational(const_name, start, end)
                return

            self.consume('LPAREN')
            if method == 'text':
                print(self.consume('STRING'))
            elif method == 'var':
                var_name = self.consume('ID')
                print(self.get_var(var_name, local_scope))
            elif method == 'dict':
                dict_name = self.consume('STRING')
                dict_obj = self.get_var(dict_name, local_scope)
                if not isinstance(dict_obj.value, dict):
                    raise TypeError(f"Error: '{dict_name}' is not a dict")
                items = ", ".join(
                    f'"{k}": {v}' if isinstance(k, str) else f'{k}: {v}'
                    for k, v in dict_obj.value.items()
                )
                print(f"{{{items}}} ({dict_obj.unit_type})")
            else:
                raise SyntaxError(f"Неизвестный метод output.{method}")

            self.consume('RPAREN')
            self.consume('SEMI')

        # 9. Присваивание объявленной переменной или вызов функции
        elif tok_type == 'ID':
            next_type = self.peek_type(1)
            if next_type == 'ASSIGN':
                var_name = self.consume('ID')
                self.get_var(var_name, local_scope)
                self.consume('ASSIGN')
                raw_val = self.parse_value(local_scope)
                self.consume('SEMI')
                val = raw_val.value if isinstance(raw_val, MathixValue) else raw_val
                unit = SEMANTIC_TYPES.get(var_name.lower(), 'Number')
                self.set_var(var_name, MathixValue(val, unit), local_scope)

            elif tok_val in self.functions and next_type == 'LPAREN':
                func_name = self.consume('ID')
                self.consume('LPAREN')
                args = list()
                while self.peek_type() != 'RPAREN':
                    arg_val = self.parse_value(local_scope)
                    args.append(arg_val if isinstance(arg_val, MathixValue) else MathixValue(arg_val))
                    if self.peek_type() == 'COMMA':
                        self.consume('COMMA')
                self.consume('RPAREN')
                self.consume('SEMI')
                self.call_function(func_name, args)

            else:
                res = self.parse_value(local_scope)
                self.consume('SEMI')
                return res
        else:
            raise SyntaxError(f"Неожиданная инструкция: {tok_type} ({tok_val})")

    def collect_block_tokens(self):
        block_tokens = list()
        depth = 1
        while depth > 0 and self.peek_type() != 'EOF':
            tok = self.peek()
            tok_type, _ = tok
            if tok_type == 'INDENT':
                depth += 1
            elif tok_type == 'DEDENT':
                depth -= 1
            if depth > 0:
                block_tokens.append(tok)
            self.pos += 1
        block_tokens.append(('EOF', None))
        return block_tokens

    def run_sub_tokens(self, sub_tokens, scope):
        saved_tokens, saved_pos = self.tokens, self.pos
        self.tokens, self.pos = sub_tokens, 0
        try:
            while self.peek_type() != 'EOF':
                self.parse_statement(scope)
        finally:
            self.tokens, self.pos = saved_tokens, saved_pos

    def parse_declaration(self, local_scope):
        decl_type = self.consume('ID')
        self.consume('LPAREN')
        var_name = self.consume('ID')
        self.consume('RPAREN')
        self.consume('ASSIGN')
        raw_val = self.parse_value(local_scope)

        val = raw_val.value if isinstance(raw_val, MathixValue) else raw_val
        if decl_type == 'string':
            obj = MathixValue(str(val), 'String')
        elif decl_type == 'int':
            obj = MathixValue(int(float(val)), 'Int')
        elif decl_type == 'float':
            obj = MathixValue(float(val), 'Float')
        else:
            unit = SEMANTIC_TYPES.get(var_name.lower(), 'Number')
            final_unit = unit if unit != 'Number' else (raw_val.unit_type if isinstance(raw_val, MathixValue) else 'Number')
            obj = MathixValue(val, final_unit)

        self.set_var(var_name, obj, local_scope)

    def call_function(self, func_name, args):
        params, body_tokens = self.functions[func_name]
        if len(params) != len(args):
            raise TypeError(f"Функция '{func_name}' ожидает {len(params)} аргументов, передано {len(args)}")
        func_scope = dict(zip(params, args))
        self.run_sub_tokens(body_tokens, func_scope)

    def parse_value(self, local_scope):
        tok_type, tok_val = self.peek()

        if tok_type == 'STRING':
            return self.consume('STRING')

        if tok_type == 'NUMBER':
            return self.parse_math_expr(local_scope)

        if tok_type == 'ID':
            if tok_val == 'expression':
                self.consume('ID', 'expression')
                self.consume('LPAREN')
                res = self.parse_math_expr(local_scope)
                self.consume('RPAREN')
                return res

            elif tok_val == 'find':
                self.consume('ID', 'find')
                self.consume('DOT')
                target = self.consume('ID')

                if target == 'primes':
                    if self.peek() == ('ID', 'in'):
                        self.consume('ID', 'in')
                    self.consume('LPAREN')
                    start = int(self.parse_math_expr(local_scope))
                    self.consume('COMMA')
                    end = int(self.parse_math_expr(local_scope))
                    self.consume('RPAREN')
                    return self.find_primes(start, end)

                elif target == 'random':
                    if self.peek() == ('ID', 'in'):
                        self.consume('ID', 'in')
                    self.consume('LPAREN')
                    start = int(self.parse_math_expr(local_scope))
                    self.consume('COMMA')
                    end = int(self.parse_math_expr(local_scope))
                    self.consume('RPAREN')
                    return random.randint(start, end)

                if self.peek() == ('ID', 'if'):
                    self.consume('ID', 'if')
                    given_var = self.consume('ID').lower()
                    self.consume('ASSIGN')
                    given_val = self.parse_math_expr(local_scope)
                    return self.solve_formula(target, given_var, given_val)

                # find.x(2*x + 6 = 0); или find.y("y^2 - 9 = 0");
                if self.peek_type() == 'LPAREN':
                    self.consume('LPAREN')
                    if self.peek_type() == 'STRING':
                        eq_str = self.consume('STRING')
                        self.consume('RPAREN')
                    else:
                        eq_parts = list()
                        paren_depth = 1
                        while paren_depth > 0 and self.peek_type() != 'EOF':
                            t_type, t_val = self.peek()
                            if t_type == 'LPAREN':
                                paren_depth += 1
                                eq_parts.append('(')
                            elif t_type == 'RPAREN':
                                paren_depth -= 1
                                if paren_depth > 0:
                                    eq_parts.append(')')
                            else:
                                eq_parts.append(str(t_val))
                            self.pos += 1
                        eq_str = "".join(eq_parts)

                    roots = self.run_algebra('solve', eq_str, target)
                    if isinstance(roots, list) and len(roots) == 1:
                        return next(iter(roots))
                    return roots

                raise SyntaxError(f"Неизвестный метод find.{target}")

            elif tok_val == 'sequence':
                self.consume('ID', 'sequence')
                self.consume('DOT')
                seq_type = self.consume('ID').lower()
                self.consume('LPAREN')
                args = list()
                while self.peek_type() != 'RPAREN':
                    args.append(self.parse_math_expr(local_scope))
                    if self.peek_type() == 'COMMA':
                        self.consume('COMMA')
                    else:
                        break
                self.consume('RPAREN')
                return self.generate_sequence(seq_type, args)

            elif tok_val == 'algebra':
                self.consume('ID', 'algebra')
                self.consume('DOT')
                method = self.consume('ID').lower()
                self.consume('LPAREN')
                formula_str = self.consume('STRING')
                self.consume('RPAREN')

                target_var = 'x'
                if self.peek() == ('ID', 'for'):
                    self.consume('ID', 'for')
                    target_var = self.consume('ID')

                return self.run_algebra(method, formula_str, target_var)

            return self.parse_math_expr(local_scope)

        raise SyntaxError(f"Неожиданное значение: {tok_type} ({tok_val})")

    def parse_math_expr(self, local_scope):
        left = self.parse_term(local_scope)
        while self.peek_type() == 'OP' and self.peek_val() in ('+', '-'):
            op = self.consume('OP')
            right = self.parse_term(local_scope)
            left = left + right if op == '+' else left - right
        return left

    def parse_term(self, local_scope):
        left = self.parse_power(local_scope)
        while self.peek_type() == 'OP' and self.peek_val() in ('*', '/'):
            op = self.consume('OP')
            right = self.parse_power(local_scope)
            left = left * right if op == '*' else left / right
        return left

    def parse_power(self, local_scope):
        left = self.parse_factor(local_scope)
        while self.peek_type() == 'OP' and self.peek_val() == '^':
            self.consume('OP')
            right = self.parse_factor(local_scope)
            left = left ** right
        return left

    def parse_factor(self, local_scope):
        tok_type, tok_val = self.peek()
        if tok_type == 'NUMBER':
            return self.consume('NUMBER')
        elif tok_type == 'OP' and tok_val == '-':
            self.consume('OP', '-')
            return -self.parse_factor(local_scope)
        elif tok_type == 'ID':
            var_name = self.consume('ID')

            math_funcs = {
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'sqrt': math.sqrt,
                'abs': abs,
                'log': math.log,
            }
            if var_name in math_funcs and self.peek_type() == 'LPAREN':
                self.consume('LPAREN')
                arg = self.parse_math_expr(local_scope)
                self.consume('RPAREN')
                return math_funcs[var_name](arg)

            var_obj = self.get_var(var_name, local_scope)
            if self.peek_type() == 'LBRACKET':
                self.consume('LBRACKET')
                key_type = self.peek_type()
                key = self.consume(key_type)
                self.consume('RBRACKET')
                if not isinstance(var_obj.value, dict):
                    raise TypeError(f"'{var_name}' не является словарем")
                if key not in var_obj.value:
                    raise KeyError(f"Ключ '{key}' не найден в словаре '{var_name}'")
                item = var_obj.value[key]
                return float(item) if isinstance(item, str) and '.' in item else (int(item) if isinstance(item, str) else item)
            return var_obj.to_number()
        elif tok_type == 'LPAREN':
            self.consume('LPAREN')
            val = self.parse_math_expr(local_scope)
            self.consume('RPAREN')
            return val
        raise SyntaxError(f"Ошибка в выражении около '{tok_val}'")

    def find_primes(self, start, end):
        return list(
            n for n in range(max(2, start), end + 1)
            if all(n % i != 0 for i in range(2, int(n ** 0.5) + 1))
        )

    def solve_formula(self, target, given_var, val):
        if target in ('area', 'square_area'):
            if given_var == 'p':
                return MathixValue(round((val / 4) ** 2, 4), 'Area')
            elif given_var == 'a':
                return MathixValue(round(val ** 2, 4), 'Area')
            elif given_var == 'r':
                return MathixValue(round(math.pi * (val ** 2), 4), 'Area')
            elif given_var == 'd':
                return MathixValue(round(math.pi * ((val / 2) ** 2), 4), 'Area')
        elif target == 'volume':
            if given_var == 'a':
                return MathixValue(round(val ** 3, 4), 'Volume')
            elif given_var == 'r':
                return MathixValue(round((4 / 3) * math.pi * (val ** 3), 4), 'Volume')
        raise ValueError(f"Неизвестная формула для '{target}' при '{given_var}'")

    def generate_sequence(self, seq_type, args):
        if seq_type == 'fibonacci':
            count = int(next(iter(args))) if args else 10
            if count <= 0:
                return list()
            if count == 1:
                return list((0,))
            seq = list((0, 1))
            while len(seq) < count:
                seq.append(seq[-1] + seq[-2])
            return seq
        elif seq_type == 'arithmetic':
            if len(args) != 3:
                raise TypeError("sequence.arithmetic ожидает 3 аргумента: (начало, шаг, количество)")
            start, step, raw_count = args
            return list(start + i * step for i in range(max(0, int(raw_count))))
        elif seq_type == 'geometric':
            if len(args) != 3:
                raise TypeError("sequence.geometric ожидает 3 аргумента: (начало, знаменатель, количество)")
            start, ratio, raw_count = args
            return list(start * (ratio ** i) for i in range(max(0, int(raw_count))))
        elif seq_type == 'squares':
            count = int(next(iter(args))) if args else 10
            return list(i ** 2 for i in range(1, max(0, count) + 1))
        raise SyntaxError(f"Неизвестный тип последовательности sequence.{seq_type}")

    def run_algebra(self, method, formula_str, target_var):
        sym = sp.Symbol(target_var)
        clean_formula = formula_str.replace('^', '**')
        try:
            if method == 'solve':
                if '=' in clean_formula:
                    left_str, right_str = clean_formula.split('=', 1)
                    eq = sp.Eq(sp.sympify(left_str), sp.sympify(right_str))
                else:
                    eq = sp.sympify(clean_formula)
                solutions = sp.solve(eq, sym)
                return list(int(s) if s.is_integer else (float(s) if s.is_real else str(s)) for s in solutions)

            expr = sp.sympify(clean_formula)
            if method == 'simplify':
                return str(sp.simplify(expr)).replace('**', '^')
            elif method == 'expand':
                return str(sp.expand(expr)).replace('**', '^')
            elif method == 'factor':
                return str(sp.factor(expr)).replace('**', '^')
            elif method == 'derivative':
                return str(sp.diff(expr, sym)).replace('**', '^')
            elif method == 'integral':
                return str(sp.integrate(expr, sym)).replace('**', '^')
            else:
                raise SyntaxError(f"Неизвестный метод algebra.{method}")
        except Exception as e:
            raise ValueError(f"Ошибка символьной алгебры: {e}")

    def plot_function(self, dep_var, expr_start, x_min, x_max, local_scope):
        steps = 400
        step = (x_max - x_min) / steps
        x_vals = list(x_min + i * step for i in range(steps + 1))
        y_vals = list()
        valid_x = list()

        plot_scope = dict(local_scope) if local_scope else {}
        saved_pos = self.pos

        for x in x_vals:
            plot_scope['x'] = MathixValue(x, 'Number')
            self.pos = expr_start
            try:
                y = self.parse_math_expr(plot_scope)
                y_vals.append(y)
                valid_x.append(x)
            except (ZeroDivisionError, ValueError):
                continue

        self.pos = saved_pos

        plt.figure(figsize=(8, 5))
        plt.plot(valid_x, y_vals, linewidth=2, color='#2563eb')
        plt.axhline(0, color='black', linewidth=1)
        plt.axvline(0, color='black', linewidth=1)
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.xlabel('x')
        plt.ylabel(dep_var)
        plt.title(f"Mathix Graph: {dep_var}(x) on [{x_min}, {x_max}]")
        plt.show()

    def print_irrational(self, const_name, start, end):
        if start < 1 or end < start:
            raise ValueError("Диапазон (a, b) должен удовлетворять условию 1 <= a <= b")

        constants = {
            'pi': sp.pi,
            'e': sp.E,
            'eulers': sp.E,
            'phi': sp.GoldenRatio,
            'fi': sp.GoldenRatio,
            'gamma': sp.EulerGamma,
            'euler_gamma': sp.EulerGamma,
            'sqrt2': sp.sqrt(2),
            'sqrt3': sp.sqrt(3),
            'sqrt5': sp.sqrt(5),
            'ln2': sp.log(2),
            'ln10': sp.log(10),
            'catalan': sp.Catalan,
        }
        if const_name not in constants:
            raise SyntaxError(f"Неизвестная иррациональная константа output.irrational.{const_name}")

        precision = end + 5
        num_str = str(sp.N(constants[const_name], precision))

        if start == 1:
            digits_seen = 0
            result = list()
            for ch in num_str:
                result.append(ch)
                if ch.isdigit():
                    digits_seen += 1
                    if digits_seen == end:
                        break
            print("".join(result))
        else:
            only_digits = num_str.replace('.', '')
            print(only_digits[start - 1:end])


def start_repl():
    print("==========================================================")
    print("  Mathix Programming Language v2.1")
    print("  Введите код Mathix. Для выхода напишите: exit;")
    print("==========================================================")

    interpreter = MathixInterpreter()
    buffer = list()

    while True:
        try:
            prompt = "...  " if buffer else "mtx> "
            line = input(prompt)

            if line.strip().lower() in ('exit', 'exit;', 'quit', 'quit;'):
                print("Выход из Mathix.")
                break

            if buffer:
                if line.strip() == "":
                    code = "\n".join(buffer)
                    buffer = list()
                    interpreter.execute(code)
                else:
                    buffer.append(line)
            else:
                if not line.strip():
                    continue
                if line.rstrip().endswith(':'):
                    buffer.append(line)
                else:
                    interpreter.execute(line)

        except Exception as e:
            buffer = list()
            print(f"[Ошибка] {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        args_iter = iter(sys.argv)
        next(args_iter)
        filename = next(args_iter)
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                source_code = f.read()
            interpreter = MathixInterpreter()
            interpreter.execute(source_code)
        except FileNotFoundError:
            print(f"Файл '{filename}' не найден.")
        except Exception as e:
            print(f"[Ошибка выполнения] {e}")
    else:
        start_repl()

from pathlib import Path

path = Path("/Users/markstoliar/Downloads/AAPL/appl.py")
code = path.read_text(encoding="utf-8")

if "import xml.etree.ElementTree as ET" not in code:
    code = code.replace(
        "import sys\n",
        "import sys\nimport xml.etree.ElementTree as ET\nfrom pathlib import Path\n",
        1
    )

if "self.imported_modules" not in code:
    code = code.replace(
        "self.functions = {}\n",
        "self.functions = {}\n        self.imported_modules = set()\n",
        1
    )

import_handler = '''        # 0. Импорт модулей: import.module("name");
        if tok_type == 'ID' and tok_val == 'import':
            self.consume('ID', 'import')
            self.consume('DOT')
            self.consume('ID', 'module')
            self.consume('LPAREN')
            mod_name = self.consume('STRING')
            self.consume('RPAREN')
            self.consume('SEMI')
            self.load_aapl_module(mod_name)
            return

        # 1. Пакетная декларация:'''

if "load_aapl_module" not in code:
    code = code.replace("        # 1. Пакетная декларация:", import_handler, 1)

loader_method = '''    def load_aapl_module(self, mod_name):
        if mod_name in self.imported_modules:
            return
        mod_dir = Path.home() / ".aapl" / "modules" / mod_name
        manifest = mod_dir / "module.xml"
        if not manifest.exists():
            raise ImportError(f"Модуль '{mod_name}' не установлен. Установите через apm.py")
        root = ET.parse(manifest).getroot()
        entry_file = root.findtext("entry") or "main.aapl"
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

    def peek(self, offset=0):'''

if "def load_aapl_module" not in code:
    code = code.replace("    def peek(self, offset=0):", loader_method, 1)

path.write_text(code, encoding="utf-8")
print("OK: import.module added!")

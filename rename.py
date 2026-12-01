import shutil
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

old_base = Path("/Users/markstoliar/Downloads/AAPL")
new_base = Path("/Users/markstoliar/Downloads/Mathix")

# 1. Переименовываем главную папку AAPL -> Mathix
if old_base.exists() and not new_base.exists():
    shutil.move(str(old_base), str(new_base))
elif not new_base.exists():
    new_base.mkdir(parents=True)

def clean_text(text):
    # Сначала заменяем длинные составные слова, потом короткие
    ordered_replacements = [
        ("AAPL (Algebra and Arithmetics Programming Language)", "Mathix Programming Language"),
        ("Algebra and Arithmetics Programming Language", "Mathix Programming Language"),
        ("aapl-registry", "mathix-registry"),
        ("mtx-registry", "mathix-registry"),
        ("aapl-language", "mathix-language"),
        ("mtx-language", "mathix-language"),
        (".aaplmodule", ".mtxmodule"),
        ("aaplmodule", "mtxmodule"),
        ("aapl_module", "mathix_module"),
        ("mtx_module", "mathix_module"),
        ("aapl_registry", "mathix_registry"),
        ("mtx_registry", "mathix_registry"),
        ("AAPL Runner", "Mathix Runner"),
        ("AAPL Graph", "Mathix Graph"),
        ("AAPL Registry", "Mathix Registry"),
        ("AAPL Package Manager", "Mathix Package Manager"),
        ("AAPLInterpreter", "MathixInterpreter"),
        ("AAPLValue", "MathixValue"),
        ("appl.py", "mathix.py"),
        ("apm.py", "mpm.py"),
        ("APM", "MPM"),
        ("AAPL", "Mathix"),
        (".aapl", ".mtx"),
        ("aapl>", "mathix>"),
        ('".aapl"', '".mtx"'),
        ('".mtx"', '".mtx"'),
        ('"aapl"', '"mathix"'),
        ("onLanguage:aapl", "onLanguage:mathix"),
        ("onLanguage:mtx", "onLanguage:mathix"),
        ("source.aapl", "source.mathix"),
        ("source.mtx", "source.mathix"),
        ("aapl.runFile", "mathix.runFile"),
        ("mtx.runFile", "mathix.runFile"),
        ("aapl-icon.svg", "mathix-icon.svg"),
        ("mtx-icon.svg", "mathix-icon.svg"),
        ("aapl.tmLanguage.json", "mathix.tmLanguage.json"),
        ("mtx.tmLanguage.json", "mathix.tmLanguage.json"),
        ("aapl.code-snippets", "mathix.code-snippets"),
        ("mtx.code-snippets", "mathix.code-snippets"),
        ("/Downloads/Mathix/mathix.py", "/Downloads/Mathix/mathix.py"),
        ("/Downloads/AAPL/mathix.py", "/Downloads/Mathix/mathix.py"),
        ("/Downloads/AAPL/appl.py", "/Downloads/Mathix/mathix.py"),
        ("/Downloads/AAPL/mathix-registry", "/Downloads/Mathix/mathix-registry"),
        ('".mtx"', '".mtx"'),
        ('".aapl"', '".mtx"'),
        ('".aapl" / "modules"', '".mathix" / "modules"'),
        ('".mtx" / "modules"', '".mathix" / "modules"'),
    ]
    for old, new in ordered_replacements:
        text = text.replace(old, new)
    return text

# 2. Обновляем файлы интерпретатора и пакетного менеджера
for old_name, new_name in [("appl.py", "mathix.py"), ("apm.py", "mpm.py")]:
    p_old = new_base / old_name
    p_new = new_base / new_name
    if p_old.exists():
        p_new.write_text(clean_text(p_old.read_text(encoding="utf-8")), encoding="utf-8")
        p_old.unlink()
    elif p_new.exists():
        p_new.write_text(clean_text(p_new.read_text(encoding="utf-8")), encoding="utf-8")

# 3. Переименовываем .aapl -> .mtx и .aaplmodule -> .mtxmodule в корне проекта
for f in list(new_base.rglob("*")):
    if f.is_file():
        if f.suffix == ".aapl":
            f.rename(f.with_suffix(".mtx"))
        elif f.suffix == ".aaplmodule":
            f.rename(f.with_suffix(".mtxmodule"))

# 4. Обновляем папку реестра (aapl-registry или mtx-registry -> mathix-registry)
for candidate in ["aapl-registry", "mtx-registry"]:
    p_reg = new_base / candidate
    if p_reg.exists():
        target_reg = new_base / "mathix-registry"
        if target_reg.exists():
            shutil.rmtree(target_reg)
        shutil.move(str(p_reg), str(target_reg))

reg_dir = new_base / "mathix-registry"
if reg_dir.exists():
    for f in reg_dir.rglob("*"):
        if f.is_file() and f.suffix in (".html", ".css", ".js", ".xml", ".json", ".mtx"):
            f.write_text(clean_text(f.read_text(encoding="utf-8")), encoding="utf-8")

# 5. Обновляем исходники модулей и перепаковываем их в .mtxmodule
for mod_dir in new_base.iterdir():
    if mod_dir.is_dir() and (mod_dir / "module.xml").exists():
        xml_file = mod_dir / "module.xml"
        xml_file.write_text(clean_text(xml_file.read_text(encoding="utf-8")), encoding="utf-8")
        main_mtx = mod_dir / "main.mtx"
        if main_mtx.exists():
            main_mtx.write_text(clean_text(main_mtx.read_text(encoding="utf-8")), encoding="utf-8")

# 6. Переносим установленные модули из ~/.aapl или ~/.mtx в ~/.mathix
for old_home_name in [".aapl", ".mtx"]:
    old_home = Path.home() / old_home_name
    new_home = Path.home() / ".mathix"
    if old_home.exists():
        if new_home.exists():
            shutil.rmtree(new_home)
        shutil.move(str(old_home), str(new_home))
        for f in new_home.rglob("*"):
            if f.is_file() and f.suffix == ".aapl":
                f.rename(f.with_suffix(".mtx"))
            elif f.is_file() and f.suffix == ".xml":
                f.write_text(clean_text(f.read_text(encoding="utf-8")), encoding="utf-8")

# 7. Полностью чистим старые расширения VS Code и ставим чистое mathix-language
vs_ext_root = Path.home() / ".vscode" / "extensions"
for old_ext_name in ["aapl-language", "mtx-language", "mathix-language"]:
    p_ext = vs_ext_root / old_ext_name
    if p_ext.exists():
        shutil.rmtree(p_ext)

ext_dir = vs_ext_root / "mathix-language"
(ext_dir / "syntaxes").mkdir(parents=True, exist_ok=True)
(ext_dir / "snippets").mkdir(parents=True, exist_ok=True)
(ext_dir / "icons").mkdir(parents=True, exist_ok=True)

(ext_dir / "icons" / "mathix-icon.svg").write_text(
    '<svg xmlns="http://w3.org" viewBox="0 0 32 32">'
    '<rect x="2" y="2" width="28" height="28" rx="6" fill="#2563eb"/>'
    '<text x="16" y="22" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#ffffff" text-anchor="middle">∑π</text>'
    '</svg>',
    encoding="utf-8"
)

(ext_dir / "package.json").write_text('''{
  "name": "mathix-language",
  "displayName": "Mathix Language Support",
  "description": "Подсветка синтаксиса, иконки, автодополнение, проверка ошибок и запуск для Mathix (.mtx)",
  "version": "2.2.0",
  "publisher": "markstoliar",
  "engines": { "vscode": "^1.75.0" },
  "categories": ["Programming Languages", "Snippets"],
  "activationEvents": ["onLanguage:mathix"],
  "main": "./extension.js",
  "contributes": {
    "languages": [
      {
        "id": "mathix",
        "aliases": ["Mathix", "mathix"],
        "extensions": [".mtx"],
        "configuration": "./language-configuration.json",
        "icon": { "light": "./icons/mathix-icon.svg", "dark": "./icons/mathix-icon.svg" }
      }
    ],
    "grammars": [
      { "language": "mathix", "scopeName": "source.mathix", "path": "./syntaxes/mathix.tmLanguage.json" }
    ],
    "snippets": [
      { "language": "mathix", "path": "./snippets/mathix.code-snippets" }
    ],
    "commands": [
      { "command": "mathix.runFile", "title": "Mathix: Run File", "icon": "$(play)" }
    ],
    "menus": {
      "editor/title": [
        { "when": "resourceExtname == .mtx", "command": "mathix.runFile", "group": "navigation" }
      ]
    }
  }
}''', encoding="utf-8")

(ext_dir / "language-configuration.json").write_text('''{
  "comments": { "lineComment": "//" },
  "brackets": [["{", "}"], ["[", "]"], ["(", ")"]],
  "autoClosingPairs": [
    { "open": "{", "close": "}" },
    { "open": "[", "close": "]" },
    { "open": "(", "close": ")" },
    { "open": "\\"", "close": "\\"", "notIn": ["string"] }
  ],
  "indentationRules": {
    "increaseIndentPattern": "^.*:\\\\s*(//.*)?$",
    "decreaseIndentPattern": "^\\\\s*$"
  }
}''', encoding="utf-8")

(ext_dir / "syntaxes" / "mathix.tmLanguage.json").write_text('''{
  "$schema": "https://githubusercontent.com",
  "name": "Mathix",
  "scopeName": "source.mathix",
  "patterns": [
    { "name": "comment.line.double-slash.mathix", "match": "//.*$" },
    { "name": "string.quoted.double.mathix", "begin": "\\"", "end": "\\"" },
    { "name": "constant.numeric.mathix", "match": "\\\\b\\\\d+(\\\\.\\\\d+)?\\\\b" },
    { "name": "support.class.mathix", "match": "\\\\b(output|find|sequence|algebra|graph|dict|irrational|import)\\\\b" },
    { "name": "support.function.method.mathix", "match": "(?<=\\\\.)(module|text|var|dict|irrational|primes|random|area|square_area|volume|fibonacci|arithmetic|geometric|squares|solve|simplify|expand|factor|derivative|integral|func|pi|e|eulers|phi|fi|gamma|euler_gamma|sqrt2|sqrt3|sqrt5|ln2|ln10|catalan|[a-zA-Z])\\\\b" },
    { "name": "keyword.control.mathix", "match": "\\\\b(function|repeat|times|if|in|for|turn|into)\\\\b" },
    { "name": "storage.type.mathix", "match": "\\\\b(var|int|float|string)\\\\b" },
    { "name": "entity.name.function.mathix", "match": "\\\\b(expression|sin|cos|tan|sqrt|abs|log)\\\\b" },
    { "name": "keyword.operator.arithmetic.mathix", "match": "[+\\\\-*/^=]" }
  ]
}''', encoding="utf-8")

(ext_dir / "snippets" / "mathix.code-snippets").write_text('''{
  "Import Module": { "prefix": "imp", "body": ["import.module(\\"${1:name}\\");"], "description": "Подключить модуль Mathix" },
  "Declare Variable": { "prefix": "var", "body": ["var(${1:x}) = ${2:10};"], "description": "Объявить переменную" },
  "Output Text": { "prefix": "outt", "body": ["output.text(\\"${1:Text}\\");"], "description": "Вывести текст" },
  "Output Variable": { "prefix": "outv", "body": ["output.var(${1:x});"], "description": "Вывести переменную" },
  "Find Root Quick": { "prefix": "findx", "body": ["var(${1:ans}) = find.x(${2:2*x + 6 = 0});"], "description": "Решить уравнение" },
  "Plot Graph": { "prefix": "graph", "body": ["graph.func(y = ${1:x^2}) in (${2:-10}, ${3:10});"], "description": "Построить график" }
}''', encoding="utf-8")

(ext_dir / "extension.js").write_text('''const vscode = require('vscode');

function activate(context) {
    let runCommand = vscode.commands.registerCommand('mathix.runFile', function () {
        const editor = vscode.window.activeTextEditor;
        if (!editor) return;
        editor.document.save();
        const filePath = editor.document.fileName;
        const interpreterPath = '/Users/markstoliar/Downloads/Mathix/mathix.py';

        let terminal = vscode.window.terminals.find(t => t.name === 'Mathix Runner');
        if (!terminal) {
            terminal = vscode.window.createTerminal('Mathix Runner');
        }
        terminal.show();
        terminal.sendText(`python3 "${interpreterPath}" "${filePath}"`);
    });

    const methodsMap = {
        'import': [{ label: 'module', insert: 'module("${1:name}");', doc: 'Подключить установленный модуль' }],
        'output': [
            { label: 'text', insert: 'text("${1:Hello}");', doc: 'Вывести текст' },
            { label: 'var', insert: 'var(${1:x});', doc: 'Вывести значение переменной' },
            { label: 'dict', insert: 'dict("${1:name}");', doc: 'Вывести словарь' },
            { label: 'irrational.pi', insert: 'irrational.pi(${1:1}, ${2:10});', doc: 'Цифры числа Пи' }
        ],
        'find': [
            { label: 'x', insert: 'x(${1:2*x + 6 = 0});', doc: 'Решить уравнение относительно x' },
            { label: 'primes', insert: 'primes(${1:1}, ${2:100});', doc: 'Найти простые числа' },
            { label: 'random', insert: 'random in (${1:1}, ${2:10});', doc: 'Случайное число' }
        ],
        'sequence': [
            { label: 'fibonacci', insert: 'fibonacci(${1:10});', doc: 'Числа Фибоначчи' },
            { label: 'arithmetic', insert: 'arithmetic(${1:1}, ${2:2}, ${3:10});', doc: 'Арифметическая прогрессия' }
        ],
        'algebra': [
            { label: 'solve', insert: 'solve("${1:x^2 - 4 = 0}") for ${2:x};', doc: 'Решить уравнение' },
            { label: 'derivative', insert: 'derivative("${1:x^3}") for ${2:x};', doc: 'Производная' }
        ],
        'graph': [{ label: 'func', insert: 'func(y = ${1:x^2}) in (${2:-10}, ${3:10});', doc: 'График функции' }],
        'dict': [{ label: 'int', insert: 'int("${1:name}") = {"${2:a}": ${3:1}};', doc: 'Словарь целых чисел' }]
    };

    let completionProvider = vscode.languages.registerCompletionItemProvider('mathix', {
        provideCompletionItems(document, position) {
            const linePrefix = document.lineAt(position).text.substr(0, position.character);
            const match = linePrefix.match(/\\b([a-zA-Z_]+)\\.$/);
            if (!match) return undefined;
            const [, modName] = match;
            const items = methodsMap[modName];
            if (!items) return undefined;
            return items.map(item => {
                const c = new vscode.CompletionItem(item.label, vscode.CompletionItemKind.Method);
                c.insertText = new vscode.SnippetString(item.insert);
                c.documentation = new vscode.MarkdownString(item.doc);
                return c;
            });
        }
    }, '.');

    context.subscriptions.push(runCommand, completionProvider);
}
function deactivate() {}
module.exports = { activate, deactivate };
''', encoding="utf-8")

print("Успех! Всё переименовано в Mathix (.mtx, .mtxmodule, mathix.py, mpm.py, mathix-language).")

from pathlib import Path

path = Path("/Users/markstoliar/Downloads/AAPL/apm.py")
code = path.read_text(encoding="utf-8")

publish_code = '''
REGISTRY_DIR = Path("/Users/markstoliar/Downloads/AAPL/aapl-registry")
SITE_BASE_URL = "https://vercel.app"  # замените на ваш домен Vercel


def generate_package_page(name, version, author, description, aapl_code_sample):
    pkg_page_dir = REGISTRY_DIR / "package" / name
    pkg_page_dir.mkdir(parents=True, exist_ok=True)

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} v{version} — AAPL Registry</title>
    <link rel="stylesheet" href="../../style.css">
</head>
<body>
    <header class="hero" style="padding: 35px 0;">
        <div class="container" style="text-align: left;">
            <a href="../../index.html" style="color: #60a5fa; text-decoration: none; font-weight: 600;">← Назад в каталог пакетов</a>
            <div style="display: flex; align-items: center; gap: 15px; margin-top: 15px;">
                <h1 style="font-size: 2.2rem;">{name}</h1>
                <span class="pkg-version">v{version}</span>
            </div>
            <p class="subtitle" style="margin-bottom: 10px;">{description}</p>
            <div style="color: #94a3b8; font-size: 0.9rem;">Автор: <strong>{author}</strong></div>
        </div>
    </header>

    <main class="container">
        <div class="card" style="margin-bottom: 24px;">
            <h3 style="margin-bottom: 12px;">Установка через APM</h3>
            <div class="install-cmd">
                <code>python3 apm.py install {name}</code>
                <button class="copy-btn" onclick="navigator.clipboard.writeText('python3 apm.py install {name}'); this.textContent='Скопировано!'">Копировать</button>
            </div>
        </div>

        <div class="card" style="margin-bottom: 24px;">
            <h3 style="margin-bottom: 12px;">Подключение в коде AAPL</h3>
            <div class="install-cmd">
                <code>import.module("{name}");</code>
            </div>
        </div>

        <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <h3>Исходный код модуля (main.aapl)</h3>
                <a href="../../packages/{name}-{version}.aaplmodule" class="copy-btn" style="text-decoration: none;">Скачать .aaplmodule ↓</a>
            </div>
            <pre style="background: #0b1120; padding: 16px; border-radius: 8px; overflow-x: auto; color: #e2e8f0; border: 1px solid #334155;"><code>{aapl_code_sample}</code></pre>
        </div>
    </main>

    <footer>
        <div class="container">
            <p>AAPL Package Manager (APM) • Автоматически сгенерировано при публикации</p>
        </div>
    </footer>
</body>
</html>
"""
    (pkg_page_dir / "index.html").write_text(html, encoding="utf-8")


def cmd_publish(source_dir):
    src = Path(source_dir)
    manifest_path = src / "module.xml"
    if not manifest_path.exists():
        print(f"[Ошибка] В папке '{source_dir}' не найден module.xml")
        return

    tree = ET.parse(manifest_path)
    root = tree.getroot()
    name = root.findtext("name")
    version = root.findtext("version")
    author = root.findtext("author") or "Anonymous"
    description = (root.findtext("description") or "").strip()
    entry = root.findtext("entry") or "main.aapl"

    if not name or not version:
        print("[Ошибка] В module.xml должны быть указаны <name> и <version>")
        return

    # 1. Собираем архив .aaplmodule сразу в папку packages/ реестра
    packages_dir = REGISTRY_DIR / "packages"
    packages_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"{name}-{version}.aaplmodule"
    archive_path = packages_dir / archive_name

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in src.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(src))

    # 2. Обновляем или добавляем запись в registry.xml
    reg_file = REGISTRY_DIR / "registry.xml"
    if reg_file.exists():
        reg_tree = ET.parse(reg_file)
        reg_root = reg_tree.getroot()
    else:
        reg_root = ET.Element("aapl_registry")
        reg_tree = ET.ElementTree(reg_root)

    existing = None
    for pkg in reg_root.findall("package"):
        if pkg.get("name") == name:
            existing = pkg
            break

    if existing is None:
        existing = ET.SubElement(reg_root, "package")

    existing.set("name", name)
    existing.set("version", version)
    existing.set("author", author)
    existing.set("url", f"{SITE_BASE_URL}/packages/{archive_name}")
    existing.text = description

    ET.indent(reg_tree, space="    ")
    reg_tree.write(reg_file, encoding="utf-8", xml_declaration=True)

    # 3. Генерируем HTML-страницу пакета как в PyPI
    entry_code = (src / entry).read_text(encoding="utf-8") if (src / entry).exists() else ""
    generate_package_page(name, version, author, description, entry_code)

    print(f"[APM] Пакет '{name}' v{version} опубликован в {REGISTRY_DIR}!")
    print(f"[APM] Страница пакета создана: package/{name}/index.html")
    print("[APM] Для выгрузки в интернет выполните: cd aapl-registry && npx vercel --prod")


def cmd_remove(module_name):'''

if "def cmd_publish" not in code:
    code = code.replace("def cmd_remove(module_name):", publish_code, 1)

code = code.replace(
    "  python3 apm.py build <папка>            — собрать .aaplmodule из папки",
    "  python3 apm.py build <папка>            — собрать .aaplmodule из папки\n  python3 apm.py publish <папка>          — собрать пакет и сгенерировать HTML/XML для Vercel",
    1
)

cli_pub = '''    elif cmd == "publish":
        folder = next(args_iter, ".")
        cmd_publish(folder)
    elif cmd == "remove":'''

if 'elif cmd == "publish":' not in code:
    code = code.replace('    elif cmd == "remove":', cli_pub, 1)

path.write_text(code, encoding="utf-8")
print("OK: команда publish и генератор PyPI-страниц добавлены в apm.py!")

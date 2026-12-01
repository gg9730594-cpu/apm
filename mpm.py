import sys
import os
import shutil
import zipfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

MODULES_DIR = Path.home() / ".mathix" / "modules"
REGISTRY_DIR = Path("/Users/markstoliar/Downloads/Mathix/mathix-registry")
# Замените на ваш реальный домен после деплоя на Vercel
SITE_BASE_URL = "https://vercel.app"
DEFAULT_REGISTRY_URL = f"{SITE_BASE_URL}/registry.xml"


def ensure_modules_dir():
    MODULES_DIR.mkdir(parents=True, exist_ok=True)


def cmd_init(module_name):
    folder = Path(module_name)
    if folder.exists():
        print(f"[Ошибка] Папка '{module_name}' уже существует.")
        return

    folder.mkdir(parents=True)
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<mathix_module>
    <name>{module_name}</name>
    <version>1.0.0</version>
    <author>Mark Stoliar</author>
    <description>Модуль {module_name} для языка Mathix</description>
    <entry>main.mtx</entry>
</mathix_module>
"""
    mtx_content = f"""// Модуль {module_name}
function {module_name}_hello():
    output.text("Модуль {module_name} успешно подключен!");
"""
    (folder / "module.xml").write_text(xml_content, encoding="utf-8")
    (folder / "main.mtx").write_text(mtx_content, encoding="utf-8")
    print(f"[MPM] Создана заготовка модуля в папке './{module_name}/'")


def cmd_build(source_dir):
    src = Path(source_dir)
    manifest_path = src / "module.xml"

    if not manifest_path.exists():
        print(f"[Ошибка] В папке '{source_dir}' не найден файл module.xml")
        return

    try:
        tree = ET.parse(manifest_path)
        root = tree.getroot()
        if root.tag != "mathix_module":
            raise ValueError("Корневой тег XML должен быть <mathix_module>")

        name = root.findtext("name")
        version = root.findtext("version")
        entry = root.findtext("entry") or "main.mtx"

        if not name or not version:
            raise ValueError("В module.xml обязательны теги <name> и <version>")

        entry_path = src / entry
        if not entry_path.exists():
            raise FileNotFoundError(f"Точка входа '{entry}' не найдена в папке модуля")

    except Exception as e:
        print(f"[Ошибка валидации XML] {e}")
        return

    output_filename = f"{name}-{version}.mtxmodule"
    with zipfile.ZipFile(output_filename, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in src.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(src))

    print(f"[MPM] Пакет успешно собран: {output_filename}")


def generate_package_page(name, version, author, description, mtx_code_sample):
    pkg_page_dir = REGISTRY_DIR / "package" / name
    pkg_page_dir.mkdir(parents=True, exist_ok=True)

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} v{version} — Mathix Registry</title>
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
            <h3 style="margin-bottom: 12px;">Установка через MPM</h3>
            <div class="install-cmd">
                <code>python3 mpm.py install {name}</code>
                <button class="copy-btn" onclick="navigator.clipboard.writeText('python3 mpm.py install {name}'); this.textContent='Скопировано!'">Копировать</button>
            </div>
        </div>

        <div class="card" style="margin-bottom: 24px;">
            <h3 style="margin-bottom: 12px;">Подключение в коде Mathix</h3>
            <div class="install-cmd">
                <code>import.module("{name}");</code>
            </div>
        </div>

        <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <h3>Исходный код модуля (main.mtx)</h3>
                <a href="../../packages/{name}-{version}.mtxmodule" class="copy-btn" style="text-decoration: none;">Скачать .mtxmodule ↓</a>
            </div>
            <pre style="background: #0b1120; padding: 16px; border-radius: 8px; overflow-x: auto; color: #e2e8f0; border: 1px solid #334155;"><code>{mtx_code_sample}</code></pre>
        </div>
    </main>

    <footer>
        <div class="container">
            <p>Mathix Package Manager (MPM) • Автоматически сгенерировано при публикации</p>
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
    entry = root.findtext("entry") or "main.mtx"

    if not name or not version:
        print("[Ошибка] В module.xml должны быть указаны <name> и <version>")
        return

    packages_dir = REGISTRY_DIR / "packages"
    packages_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"{name}-{version}.mtxmodule"
    archive_path = packages_dir / archive_name

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in src.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(src))

    reg_file = REGISTRY_DIR / "registry.xml"
    if reg_file.exists():
        reg_tree = ET.parse(reg_file)
        reg_root = reg_tree.getroot()
    else:
        reg_root = ET.Element("mathix_registry")
        reg_tree = ET.ElementTree(reg_root)

    existing = next((p for p in reg_root.findall("package") if p.get("name") == name), None)
    if existing is None:
        existing = ET.SubElement(reg_root, "package")

    existing.set("name", name)
    existing.set("version", version)
    existing.set("author", author)
    existing.set("url", f"{SITE_BASE_URL}/packages/{archive_name}")
    existing.text = description

    ET.indent(reg_tree, space="    ")
    reg_tree.write(reg_file, encoding="utf-8", xml_declaration=True)

    entry_code = (src / entry).read_text(encoding="utf-8") if (src / entry).exists() else ""
    generate_package_page(name, version, author, description, entry_code)

    print(f"[MPM] Пакет '{name}' v{version} опубликован в {REGISTRY_DIR}!")
    print(f"[MPM] Страница пакета создана: package/{name}/index.html")


def install_from_archive(archive_path):
    ensure_modules_dir()
    try:
        with zipfile.ZipFile(archive_path, "r") as zf:
            if "module.xml" not in zf.namelist():
                raise ValueError("Некорректный .mtxmodule: внутри отсутствует module.xml")

            xml_bytes = zf.read("module.xml")
            root = ET.fromstring(xml_bytes)
            name = root.findtext("name")
            version = root.findtext("version")
            author = root.findtext("author") or "Unknown"

            if not name:
                raise ValueError("В module.xml отсутствует тег <name>")

            target_dir = MODULES_DIR / name
            target_dir.mkdir(parents=True, exist_ok=True)
            zf.extractall(target_dir)

            print(f"[MPM] Установлен модуль '{name}' v{version} (автор: {author}) -> {target_dir}")
    except Exception as e:
        print(f"[Ошибка установки] {e}")


def cmd_install(target, registry_url=DEFAULT_REGISTRY_URL):
    if target.endswith(".mtxmodule") and Path(target).exists():
        install_from_archive(target)
        return

    print(f"[MPM] Поиск '{target}' в реестре {registry_url}...")
    try:
        with urllib.request.urlopen(registry_url, timeout=10) as resp:
            registry_xml = resp.read()

        root = ET.fromstring(registry_xml)
        pkg_node = None
        for pkg in root.findall("package"):
            if pkg.get("name") == target:
                pkg_node = pkg
                break

        if pkg_node is None:
            print(f"[MPM] Пакет '{target}' не найден на сервере.")
            return

        download_url = pkg_node.get("url")
        version = pkg_node.get("version") or "latest"
        if not download_url:
            print(f"[Ошибка] У пакета '{target}' в registry.xml не указан атрибут url.")
            return

        temp_file = Path(f"/tmp/{target}-{version}.mtxmodule")
        print(f"[MPM] Скачивание {download_url}...")
        urllib.request.urlretrieve(download_url, temp_file)

        install_from_archive(temp_file)
        if temp_file.exists():
            temp_file.unlink()

    except Exception as e:
        print(f"[Ошибка сети или XML] {e}")


def cmd_search(query="", registry_url=DEFAULT_REGISTRY_URL):
    print(f"[MPM] Загрузка каталога пакетов с {registry_url}...")
    try:
        with urllib.request.urlopen(registry_url, timeout=10) as resp:
            registry_xml = resp.read()

        root = ET.fromstring(registry_xml)
        packages = root.findall("package")
        found = False

        print("\nДоступные пакеты в реестре Mathix:")
        print("-" * 55)
        for pkg in packages:
            name = pkg.get("name") or ""
            version = pkg.get("version") or "1.0.0"
            desc = (pkg.text or "").strip()

            if not query or query.lower() in name.lower() or query.lower() in desc.lower():
                found = True
                print(f"  {name} (v{version})")
                if desc:
                    print(f"    {desc}")
        if not found:
            print("  (ничего не найдено)")
        print("-" * 55)
    except Exception as e:
        print(f"[Ошибка подключения к серверу] {e}")


def cmd_list():
    ensure_modules_dir()
    found = False
    print("Установленные модули Mathix:")
    for mod_dir in sorted(MODULES_DIR.iterdir()):
        manifest = mod_dir / "module.xml"
        if mod_dir.is_dir() and manifest.exists():
            found = True
            root = ET.parse(manifest).getroot()
            name = root.findtext("name")
            version = root.findtext("version")
            desc = (root.findtext("description") or "").strip()
            print(f"  - {name} (v{version}): {desc}")
    if not found:
        print("  (пока нет установленных модулей)")


def cmd_remove(module_name):
    target_dir = MODULES_DIR / module_name
    if target_dir.exists():
        shutil.rmtree(target_dir)
        print(f"[MPM] Модуль '{module_name}' удален.")
    else:
        print(f"[MPM] Модуль '{module_name}' не найден.")


def print_help():
    print("MPM — Mathix Package Manager (XML-based)")
    print("Использование:")
    print("  python3 mpm.py init <имя>               — создать заготовку нового модуля")
    print("  python3 mpm.py build <папка>            — собрать .mtxmodule из папки")
    print("  python3 mpm.py publish <папка>          — собрать пакет и сгенерировать HTML/XML для Vercel")
    print("  python3 mpm.py install <имя | файл>     — установить модуль с сервера или из файла")
    print("  python3 mpm.py install <имя> --reg <url>— установить с указанного сервера XML")
    print("  python3 mpm.py search [запрос]          — поиск пакетов на сервере Vercel")
    print("  python3 mpm.py list                     — список установленных модулей")
    print("  python3 mpm.py remove <имя>             — удалить модуль")


if __name__ == "__main__":
    args = list(sys.argv)
    args_iter = iter(args)
    next(args_iter)

    cmd = next(args_iter, None)
    if cmd == "init":
        name = next(args_iter, None)
        if name:
            cmd_init(name)
        else:
            print("Укажите имя модуля: python3 mpm.py init my_mod")
    elif cmd == "build":
        folder = next(args_iter, ".")
        cmd_build(folder)
    elif cmd == "publish":
        folder = next(args_iter, ".")
        cmd_publish(folder)
    elif cmd == "install":
        target = next(args_iter, None)
        flag = next(args_iter, None)
        reg_url = next(args_iter, DEFAULT_REGISTRY_URL) if flag == "--reg" else DEFAULT_REGISTRY_URL
        if target:
            cmd_install(target, reg_url)
        else:
            print("Укажите имя пакета или путь к .mtxmodule")
    elif cmd == "search":
        query = next(args_iter, "")
        cmd_search(query)
    elif cmd == "list":
        cmd_list()
    elif cmd == "remove":
        name = next(args_iter, None)
        if name:
            cmd_remove(name)
        else:
            print("Укажите имя модуля для удаления")
    else:
        print_help()

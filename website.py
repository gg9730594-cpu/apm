from pathlib import Path

site_dir = Path("/Users/markstoliar/Downloads/Mathix/mathix-website")
site_dir.mkdir(parents=True, exist_ok=True)

index_html = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mathix — Язык программирования для математики и алгебры</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <nav class="navbar">
        <div class="container nav-inner">
            <div class="logo">∑π <span>Mathix</span></div>
            <div class="nav-links">
                <a href="#features">Возможности</a>
                <a href="#playground">Песочница</a>
                <a href="#install">Установка</a>
                <a href="https://vercel.app" target="_blank">Пакеты (APM) ↗</a>
                <a href="https://github.com" target="_blank">GitHub ↗</a>
            </div>
        </div>
    </nav>

    <header class="hero">
        <div class="container">
            <div class="badge">Версия 2.2 • Open Source</div>
            <h1>Математика на уровне синтаксиса</h1>
            <p class="subtitle">
                <strong>Mathix (.mtx)</strong> — декларативный язык программирования для решения уравнений, 
                символьной алгебры, геометрии, последовательностей и построения графиков в одну строчку.
            </p>
            <div class="hero-actions">
                <a href="#playground" class="btn-primary">Попробовать в браузере ▶</a>
                <a href="https://vercel.app" target="_blank" class="btn-secondary">Каталог пакетов APM</a>
            </div>
        </div>
    </header>

    <main class="container">
        <!-- ПРИМЕРЫ ВОЗМОЖНОСТЕЙ -->
        <section id="features" class="section">
            <h2>Почему Mathix?</h2>
            <div class="features-grid">
                <div class="feature-card">
                    <h3>⚡ Уравнения без лишнего кода</h3>
                    <p>Пишите уравнения так, как в тетради — язык сам найдёт корни.</p>
                    <pre><code>var(roots) = find.x(x^2 - 5*x + 6 = 0);
output.var(roots); // [2, 3]</code></pre>
                </div>

                <div class="feature-card">
                    <h3>∫ Символьная алгебра</h3>
                    <p>Производные, интегралы и упрощение формул на базе SymPy.</p>
                    <pre><code>var(d) = algebra.derivative("x^3 + 2*x") for x;
output.var(d); // 3*x^2 + 2</code></pre>
                </div>

                <div class="feature-card">
                    <h3>📈 Графики в одну строку</h3>
                    <p>Мгновенная визуализация функций с автоматической обработкой разрывов.</p>
                    <pre><code>graph.func(y = sin(x)) in (-6.28, 6.28);</code></pre>
                </div>

                <div class="feature-card">
                    <h3>📦 Пакетный менеджер APM</h3>
                    <p>Устанавливайте готовые модули из облачного реестра одной командой.</p>
                    <pre><code>// В терминале: python3 apm.py install hypotenuse
import.module("hypotenuse");</code></pre>
                </div>
            </div>
        </section>

        <!-- ОНЛАЙН-ПЕСОЧНИЦА -->
        <section id="playground" class="section">
            <div class="section-header">
                <h2>Интерактивная песочница</h2>
                <button id="runBtn" class="btn-primary" style="padding: 8px 18px; border: none; cursor: pointer;">Запустить ▶</button>
            </div>
            <div class="playground-grid">
                <div class="box">
                    <div class="box-header">script.mtx</div>
                    <textarea id="editor" spellcheck="false">// Попробуйте изменить код и нажать "Запустить ▶"
output.text("Привет из Mathix!");

var(res) = expression(12 * 5 + 2^4);
output.var(res);

var(fib) = sequence.fibonacci(8);
output.var(fib);

var(s) = find.area if p = 20;
output.var(s);

output.irrational.pi(1, 12);</textarea>
                </div>
                <div class="box">
                    <div class="box-header">Консоль вывода</div>
                    <pre id="consoleOut">Нажмите «Запустить ▶» для выполнения кода...</pre>
                </div>
            </div>
        </section>

        <!-- БЫСТРАЯ УСТАНОВКА -->
        <section id="install" class="section">
            <h2>Быстрая установка (macOS / Linux)</h2>
            <p style="color: #94a3b8; margin-bottom: 16px;">
                Клонируйте репозиторий и запустите скрипт установки — он настроит интерпретатор <code>mathix</code>, пакетный менеджер <code>apm</code> и расширение для VS Code:
            </p>
            <div class="cmd-bar">
                <code id="installCmd">git clone https://github.com && cd apm && bash install.sh</code>
                <button id="copyBtn" class="btn-primary" style="padding: 6px 14px; border: none; cursor: pointer;">Копировать</button>
            </div>
        </section>
    </main>

    <footer>
        <div class="container">
            <p>Mathix Programming Language & APM Registry • Создано Mark Stoliar</p>
        </div>
    </footer>

    <script src="playground.js"></script>
</body>
</html>
'''
(site_dir / "index.html").write_text(index_html, encoding="utf-8")

style_css = '''
:root {
    --bg: #0b1120;
    --surface: #1e293b;
    --border: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --accent: #3b82f6;
    --accent-hover: #2563eb;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; }
.container { max-width: 1020px; margin: 0 auto; padding: 0 20px; }

.navbar { border-bottom: 1px solid var(--border); background: rgba(11, 17, 32, 0.9); position: sticky; top: 0; backdrop-filter: blur(8px); }
.nav-inner { display: flex; justify-content: space-between; align-items: center; height: 64px; }
.logo { font-size: 1.5rem; font-weight: 800; }
.logo span { color: var(--accent); }
.nav-links { display: flex; gap: 20px; }
.nav-links a { color: var(--muted); text-decoration: none; font-size: 0.95rem; font-weight: 500; transition: 0.2s; }
.nav-links a:hover { color: #fff; }

.hero { text-align: center; padding: 80px 0 60px; background: radial-gradient(circle at top, #1e293b 0%, var(--bg) 70%); }
.badge { display: inline-block; background: rgba(59,130,246,0.15); color: #60a5fa; padding: 4px 14px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; margin-bottom: 18px; }
.hero h1 { font-size: 3rem; font-weight: 800; letter-spacing: -1px; margin-bottom: 16px; }
.subtitle { max-width: 680px; margin: 0 auto 32px; color: var(--muted); font-size: 1.15rem; }
.hero-actions { display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }
.btn-primary, .btn-secondary { padding: 12px 24px; border-radius: 8px; font-weight: 600; text-decoration: none; font-size: 1rem; transition: 0.2s; }
.btn-primary { background: var(--accent); color: #fff; }
.btn-primary:hover { background: var(--accent-hover); }
.btn-secondary { background: var(--surface); color: var(--text); border: 1px solid var(--border); }
.btn-secondary:hover { border-color: var(--accent); }

.section { padding: 50px 0 20px; }
.section h2 { font-size: 1.8rem; margin-bottom: 24px; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }

.features-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(440px, 1fr)); gap: 20px; }
.feature-card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 22px; }
.feature-card h3 { margin-bottom: 8px; font-size: 1.15rem; }
.feature-card p { color: var(--muted); font-size: 0.95rem; margin-bottom: 14px; }
.feature-card pre { background: var(--bg); padding: 12px; border-radius: 8px; border: 1px solid var(--border); overflow-x: auto; font-size: 0.85rem; color: #93c5fd; }

.playground-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 768px) { .playground-grid { grid-template-columns: 1fr; } }
.box { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }
.box-header { padding: 8px 14px; font-size: 0.85rem; color: var(--muted); border-bottom: 1px solid var(--border); }
#editor { width: 100%; height: 270px; background: #090e1a; color: #e2e8f0; border: none; padding: 14px; font-family: monospace; font-size: 0.9rem; resize: vertical; outline: none; }
#consoleOut { height: 270px; background: #090e1a; padding: 14px; font-family: monospace; font-size: 0.9rem; color: #34d399; overflow-y: auto; white-space: pre-wrap; }

.cmd-bar { display: flex; justify-content: space-between; align-items: center; background: var(--surface); border: 1px solid var(--border); padding: 14px 18px; border-radius: 10px; font-family: monospace; font-size: 0.9rem; gap: 12px; flex-wrap: wrap; }
footer { border-top: 1px solid var(--border); padding: 30px 0; margin-top: 60px; text-align: center; color: var(--muted); font-size: 0.9rem; }
'''
(site_dir / "style.css").write_text(style_css, encoding="utf-8")

playground_js = '''
function runMathix(code) {
    const vars = {};
    const out = new Array();
    for (let raw of code.split('\\n')) {
        const line = raw.split('//')[0].trim();
        if (!line) continue;

        if (line.startsWith('output.text(')) {
            const m = line.match(/output\\.text\\("([^"]*)"\\)/);
            if (m) out.push(m[1]);
        } else if (line.startsWith('output.var(')) {
            const m = line.match(/output\\.var\\(([a-zA-Z0-9_]+)\\)/);
            if (m) out.push(m[1] in vars ? String(vars[m[1]]) : `[Ошибка] Variable '${m[1]}' is not defined`);
        } else if (line.startsWith('output.irrational.pi(')) {
            const m = line.match(/\\((\\d+)\\s*,\\s*(\\d+)\\)/);
            if (m) {
                const pi = "3.141592653589793238462643383279";
                const a = parseInt(m[1]), b = parseInt(m[2]);
                out.push(a === 1 ? pi.slice(0, b + 1) : pi.replace('.', '').slice(a - 1, b));
            }
        } else if (line.startsWith('var(')) {
            const m = line.match(/^var\\(([a-zA-Z0-9_]+)\\)\\s*=\\s*(.+);$/);
            if (m) {
                const name = m[1], rhs = m[2].trim();
                if (rhs.startsWith('expression(')) {
                    let expr = rhs.slice(11, -1).replace(/\\^/g, '**');
                    for (const k in vars) expr = expr.replace(new RegExp(`\\\\b${k}\\\\b`, 'g'), vars[k]);
                    try { vars[name] = Function('"use strict";return (' + expr + ')')(); } catch { vars[name] = 'NaN'; }
                } else if (rhs.startsWith('sequence.fibonacci(')) {
                    const nMatch = rhs.match(/\\((\\d+)\\)/);
                    const n = parseInt(nMatch ? nMatch[1] : '10');
                    const seq = [0, 1];
                    while (seq.length < n) seq.push(seq[seq.length - 1] + seq[seq.length - 2]);
                    vars[name] = '[' + seq.slice(0, n).join(', ') + ']';
                } else if (rhs.startsWith('find.area if p =')) {
                    const p = parseFloat(rhs.split('=')[1]);
                    vars[name] = `${Math.pow(p / 4, 2)} (Area)`;
                } else {
                    vars[name] = rhs.replace(/"/g, '');
                }
            }
        }
    }
    return out.length ? out.join('\\n') : '(Выполнено без вывода)';
}

document.getElementById('runBtn').addEventListener('click', () => {
    document.getElementById('consoleOut').textContent = runMathix(document.getElementById('editor').value);
});

document.getElementById('copyBtn').addEventListener('click', function () {
    const text = document.getElementById('installCmd').textContent;
    navigator.clipboard.writeText(text);
    this.textContent = 'Скопировано!';
    setTimeout(() => this.textContent = 'Копировать', 1500);
});
'''
(site_dir / "playground.js").write_text(playground_js, encoding="utf-8")

print("Отдельный сайт Mathix создан в /Users/markstoliar/Downloads/Mathix/mathix-website!")

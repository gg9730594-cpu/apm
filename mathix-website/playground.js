
function runMathix(code) {
    const vars = {};
    const out = new Array();
    for (let raw of code.split('\n')) {
        const line = raw.split('//')[0].trim();
        if (!line) continue;

        if (line.startsWith('output.text(')) {
            const m = line.match(/output\.text\("([^"]*)"\)/);
            if (m) out.push(m[1]);
        } else if (line.startsWith('output.var(')) {
            const m = line.match(/output\.var\(([a-zA-Z0-9_]+)\)/);
            if (m) out.push(m[1] in vars ? String(vars[m[1]]) : `[Ошибка] Variable '${m[1]}' is not defined`);
        } else if (line.startsWith('output.irrational.pi(')) {
            const m = line.match(/\((\d+)\s*,\s*(\d+)\)/);
            if (m) {
                const pi = "3.141592653589793238462643383279";
                const a = parseInt(m[1]), b = parseInt(m[2]);
                out.push(a === 1 ? pi.slice(0, b + 1) : pi.replace('.', '').slice(a - 1, b));
            }
        } else if (line.startsWith('var(')) {
            const m = line.match(/^var\(([a-zA-Z0-9_]+)\)\s*=\s*(.+);$/);
            if (m) {
                const name = m[1], rhs = m[2].trim();
                if (rhs.startsWith('expression(')) {
                    let expr = rhs.slice(11, -1).replace(/\^/g, '**');
                    for (const k in vars) expr = expr.replace(new RegExp(`\\b${k}\\b`, 'g'), vars[k]);
                    try { vars[name] = Function('"use strict";return (' + expr + ')')(); } catch { vars[name] = 'NaN'; }
                } else if (rhs.startsWith('sequence.fibonacci(')) {
                    const nMatch = rhs.match(/\((\d+)\)/);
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
    return out.length ? out.join('\n') : '(Выполнено без вывода)';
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

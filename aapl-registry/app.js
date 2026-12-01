let allPackages = new Array();

async function loadRegistry() {
    const grid = document.getElementById('packagesGrid');
    const countLabel = document.getElementById('pkgCount');
    try {
        const response = await fetch('registry.xml');
        if (!response.ok) throw new Error('Не удалось загрузить registry.xml');
        const xmlDoc = new DOMParser().parseFromString(await response.text(), 'application/xml');
        allPackages = Array.from(xmlDoc.querySelectorAll('package')).map(node => ({
            name: node.getAttribute('name') || 'unknown',
            version: node.getAttribute('version') || '1.0.0',
            author: node.getAttribute('author') || 'Unknown',
            description: (node.textContent || '').trim() || 'Описание отсутствует'
        }));
        renderPackages(allPackages);
    } catch (err) {
        countLabel.textContent = 'Ошибка загрузки реестра';
        grid.innerHTML = `<p style="color:#f87171;">${err.message}</p>`;
    }
}

function renderPackages(packages) {
    const grid = document.getElementById('packagesGrid');
    document.getElementById('pkgCount').textContent = `Опубликовано пакетов: ${packages.length}`;
    if (!packages.length) {
        grid.innerHTML = '<p style="color:#94a3b8;">Пакеты не найдены.</p>';
        return;
    }
    grid.innerHTML = packages.map(pkg => `
        <div class="card">
            <div>
                <div class="card-header">
                    <a href="package/${pkg.name}/index.html" class="pkg-name" style="text-decoration:none;">${pkg.name} →</a>
                    <span class="pkg-version">v${pkg.version}</span>
                </div>
                <p style="font-size:0.8rem;color:#64748b;margin-bottom:8px;">Автор: ${pkg.author}</p>
                <p class="pkg-desc">${pkg.description}</p>
            </div>
            <div class="install-cmd">
                <code>python3 apm.py install ${pkg.name}</code>
                <button class="copy-btn" onclick="navigator.clipboard.writeText('python3 apm.py install ${pkg.name}');this.textContent='Скопировано!'">Копировать</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('searchInput').addEventListener('input', (e) => {
    const q = e.target.value.toLowerCase().trim();
    renderPackages(allPackages.filter(p => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q)));
});

loadRegistry();

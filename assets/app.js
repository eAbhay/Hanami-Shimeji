const state = { packs: [] };

const els = {
  packs: document.querySelector('#packs'),
  empty: document.querySelector('#empty'),
  error: document.querySelector('#error'),
  count: document.querySelector('#result-count'),
  search: document.querySelector('#search'),
  capability: document.querySelector('#capability'),
  sort: document.querySelector('#sort'),
  statPacks: document.querySelector('#stat-packs'),
  dialog: document.querySelector('#pack-dialog'),
  dialogContent: document.querySelector('#dialog-content'),
  dialogClose: document.querySelector('#dialog-close'),
};

const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
}[char]));

const formatBytes = (bytes) => {
  if (!Number.isFinite(bytes)) return 'Unknown size';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
};

const capabilityChips = (pack) => {
  const chips = [];
  if (pack.frames?.length === 46) chips.push('Full 46');
  if (pack.capabilities?.climb) chips.push('Climbs');
  if (pack.capabilities?.ceiling) chips.push('Ceiling');
  if (pack.capabilities?.sit) chips.push('Sits');
  if (pack.capabilities?.sleep) chips.push('Sleeps');
  return chips.length ? chips : ['Walks'];
};

const packSearchText = (pack) => [
  pack.name, pack.description, pack.author?.name, pack.character?.name,
  pack.character?.source, pack.character?.rightsHolder, ...(pack.tags ?? []),
].join(' ').toLowerCase();

function visiblePacks() {
  const query = els.search.value.trim().toLowerCase();
  const capability = els.capability.value;
  const packs = state.packs.filter((pack) => {
    if (query && !packSearchText(pack).includes(query)) return false;
    if (capability === 'full') return pack.frames?.length === 46;
    if (capability !== 'all') return Boolean(pack.capabilities?.[capability]);
    return true;
  });

  return packs.sort((a, b) => {
    if (els.sort.value === 'name') return a.name.localeCompare(b.name);
    if (els.sort.value === 'author') return (a.author?.name ?? '').localeCompare(b.author?.name ?? '');
    return String(b.publishedAt).localeCompare(String(a.publishedAt));
  });
}

function render() {
  const packs = visiblePacks();
  els.statPacks.textContent = String(state.packs.length);
  els.count.textContent = state.packs.length === 0
    ? 'The catalogue is ready for its first reviewed pack.'
    : `${packs.length} of ${state.packs.length} pack${state.packs.length === 1 ? '' : 's'}`;
  els.empty.hidden = packs.length !== 0;
  els.packs.innerHTML = packs.map((pack) => `
    <article class="pack-card">
      <div class="pack-preview">
        <img src="${escapeHtml(pack.preview?.animation || pack.preview?.image)}" alt="${escapeHtml(pack.name)} preview" loading="lazy">
      </div>
      <div class="pack-body">
        <div class="pack-meta">
          <span>${escapeHtml(pack.character?.source || 'Original')}</span>
          <span>v${escapeHtml(pack.version)}</span>
        </div>
        <h3>${escapeHtml(pack.name)}</h3>
        <p>${escapeHtml(pack.description)}</p>
        <p><strong>by ${escapeHtml(pack.author?.name)}</strong> · ${formatBytes(pack.download?.sizeBytes)} · ${pack.frameSize?.width}×${pack.frameSize?.height}</p>
        <div class="chips">
          ${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}
          ${(pack.tags ?? []).slice(0, 3).map((tag) => `<span class="chip neutral">${escapeHtml(tag)}</span>`).join('')}
        </div>
        <div class="pack-actions">
          <button class="button" type="button" data-details="${escapeHtml(pack.slug)}">Details</button>
          <a class="button primary" href="${escapeHtml(pack.download?.url)}" download>Download</a>
        </div>
      </div>
    </article>
  `).join('');

  els.packs.querySelectorAll('[data-details]').forEach((button) => {
    button.addEventListener('click', () => openPack(button.dataset.details));
  });
}

function openPack(slug) {
  const pack = state.packs.find((item) => item.slug === slug);
  if (!pack) return;
  history.replaceState(null, '', `#pack=${encodeURIComponent(slug)}`);
  els.dialogContent.innerHTML = `
    <div class="dialog-layout">
      <div class="dialog-preview">
        <img src="${escapeHtml(pack.preview?.animation || pack.preview?.image)}" alt="${escapeHtml(pack.name)} preview">
      </div>
      <div class="dialog-body">
        <p class="eyebrow">${escapeHtml(pack.character?.source || 'Original character')}</p>
        <h2 id="dialog-title">${escapeHtml(pack.name)}</h2>
        <p>${escapeHtml(pack.description)}</p>
        <div class="chips">${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}</div>
        <dl class="detail-list">
          <div><dt>Author</dt><dd>${escapeHtml(pack.author?.name)}</dd></div>
          <div><dt>Character</dt><dd>${escapeHtml(pack.character?.name)}</dd></div>
          <div><dt>Rights holder</dt><dd>${escapeHtml(pack.character?.rightsHolder)}</dd></div>
          <div><dt>Licence</dt><dd>${escapeHtml(pack.licence?.name)} (${escapeHtml(pack.licence?.basis)})</dd></div>
          <div><dt>Attribution</dt><dd>${escapeHtml(pack.attribution)}</dd></div>
          <div><dt>Frames</dt><dd>${pack.frames?.length} frames · ${pack.frameSize?.width}×${pack.frameSize?.height}</dd></div>
          <div><dt>Download</dt><dd>${formatBytes(pack.download?.sizeBytes)} · SHA-256 ${escapeHtml(pack.download?.sha256)}</dd></div>
        </dl>
        <a class="button primary" href="${escapeHtml(pack.download?.url)}" download>Download pack</a>
      </div>
    </div>
  `;
  if (!els.dialog.open) els.dialog.showModal();
}

async function loadCatalogue() {
  try {
    const response = await fetch('data/catalog.json', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Catalogue request failed: ${response.status}`);
    const catalog = await response.json();
    state.packs = Array.isArray(catalog.packs) ? catalog.packs : [];
    render();
    const slug = new URLSearchParams(location.hash.slice(1)).get('pack');
    if (slug) openPack(slug);
  } catch (error) {
    console.error(error);
    els.error.hidden = false;
    els.empty.hidden = true;
    els.count.textContent = '';
  }
}

for (const element of [els.search, els.capability, els.sort]) {
  element.addEventListener('input', render);
  element.addEventListener('change', render);
}
els.dialogClose.addEventListener('click', () => els.dialog.close());
els.dialog.addEventListener('close', () => history.replaceState(null, '', '#catalogue'));
els.dialog.addEventListener('click', (event) => {
  const rect = els.dialog.getBoundingClientRect();
  const inside = event.clientX >= rect.left && event.clientX <= rect.right
    && event.clientY >= rect.top && event.clientY <= rect.bottom;
  if (!inside) els.dialog.close();
});

loadCatalogue();

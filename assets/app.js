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
};

const { escapeHtml, formatBytes, capabilityChips, packUrl, fetchCatalog } = window.HS;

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
        <h3><a class="pack-link" href="${escapeHtml(packUrl(pack.slug))}">${escapeHtml(pack.name)}</a></h3>
        <p>${escapeHtml(pack.description)}</p>
        <p><strong>by ${escapeHtml(pack.author?.name)}</strong> · ${formatBytes(pack.download?.sizeBytes)} · ${pack.frameSize?.width}×${pack.frameSize?.height}</p>
        <div class="chips">
          ${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}
          ${(pack.tags ?? []).slice(0, 3).map((tag) => `<span class="chip neutral">${escapeHtml(tag)}</span>`).join('')}
        </div>
        <div class="pack-actions">
          <a class="button" href="${escapeHtml(packUrl(pack.slug))}">Details</a>
          <a class="button primary" href="${escapeHtml(pack.download?.url)}" download>Download</a>
        </div>
      </div>
    </article>
  `).join('');
}

async function loadCatalogue() {
  // Old shared links looked like index.html#pack=<slug>; send them to the pack's own page.
  const legacy = new URLSearchParams(location.hash.slice(1)).get('pack');
  if (legacy) { location.replace(packUrl(legacy)); return; }
  try {
    state.packs = await fetchCatalog();
    render();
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
loadCatalogue();

const { escapeHtml, formatBytes, capabilityChips, packUrl, fetchCatalog } = window.HS;

const root = document.querySelector('#pack');

const notFound = (message) => {
  document.title = 'Pack not found — Hanami Shimeji';
  root.innerHTML = `
    <div class="empty">
      <div class="empty-mark" aria-hidden="true">🌸</div>
      <h2>${escapeHtml(message)}</h2>
      <p><a class="button primary" href="index.html#catalogue">Back to the catalogue</a></p>
    </div>`;
};

function renderPack(pack, others) {
  const image = pack.preview?.animation || pack.preview?.image;
  document.title = `${pack.name} — Hanami Shimeji`;
  document.querySelector('meta[name="description"]')?.setAttribute('content', pack.description ?? '');

  const tags = (pack.tags ?? []).map((tag) => `<span class="chip neutral">${escapeHtml(tag)}</span>`).join('');
  const more = others.map((item) => `
    <a class="mini-card" href="${escapeHtml(packUrl(item.slug))}">
      <img src="${escapeHtml(item.preview?.animation || item.preview?.image)}" alt="" loading="lazy">
      <span>${escapeHtml(item.name)}</span>
    </a>`).join('');

  root.innerHTML = `
    <p class="crumbs"><a href="index.html#catalogue">← All packs</a></p>
    <article class="pack-detail">
      <div class="detail-preview">
        <img src="${escapeHtml(image)}" alt="${escapeHtml(pack.name)} preview">
      </div>
      <div class="detail-body">
        <p class="eyebrow">${escapeHtml(pack.character?.source || 'Original character')} · v${escapeHtml(pack.version)}</p>
        <h1>${escapeHtml(pack.name)}</h1>
        <p class="detail-desc">${escapeHtml(pack.description)}</p>
        <div class="chips">${capabilityChips(pack).map((chip) => `<span class="chip">${escapeHtml(chip)}</span>`).join('')}${tags}</div>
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
    </article>
    ${others.length ? `<section class="more"><h2>More packs</h2><div class="mini-grid">${more}</div></section>` : ''}
  `;
}

async function load() {
  const slug = new URLSearchParams(location.search).get('slug');
  if (!slug) return notFound('No pack selected');
  try {
    const packs = await fetchCatalog();
    const pack = packs.find((item) => item.slug === slug);
    if (!pack) return notFound('That pack is not in the catalogue');
    renderPack(pack, packs.filter((item) => item.slug !== slug).slice(0, 4));
  } catch (error) {
    console.error(error);
    notFound('The catalogue could not load');
  }
}

load();

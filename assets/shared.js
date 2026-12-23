// Helpers shared by the catalogue page (app.js) and the pack detail page (pack.js).
window.HS = (() => {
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

  // Every pack has its own page: pack.html?slug=<slug>. One template, no build step.
  const packUrl = (slug) => `pack.html?slug=${encodeURIComponent(slug)}`;

  // Individual frames are published with the site, next to each pack's sources.
  const frameUrl = (slug, n) => `packs/${encodeURIComponent(slug)}/src/frames/shime${n}.png`;

  async function fetchCatalog() {
    const response = await fetch('data/catalog.json', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Catalogue request failed: ${response.status}`);
    const catalog = await response.json();
    return Array.isArray(catalog.packs) ? catalog.packs : [];
  }

  return { escapeHtml, formatBytes, capabilityChips, packUrl, frameUrl, fetchCatalog };
})();

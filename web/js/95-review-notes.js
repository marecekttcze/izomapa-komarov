// Review-only poznámky k UI prvkům. Bez účtu ani automatických síťových přenosů.
(() => {
  const enabled = new URLSearchParams(location.search).get('review') === '1';
  const openButton = document.getElementById('reviewOpen');
  if (!enabled || !openButton) return;

  const dialog = document.getElementById('reviewDlg');
  const closeButton = document.getElementById('reviewClose');
  const pickButton = document.getElementById('reviewPick');
  const cancelPickButton = document.getElementById('reviewPickCancel');
  const pickHint = document.getElementById('reviewPickHint');
  const notice = document.getElementById('reviewNotice');
  const targetView = document.getElementById('reviewTarget');
  const statusView = document.getElementById('reviewStatus');
  const exportButton = document.getElementById('reviewExport');
  const importButton = document.getElementById('reviewImport');
  const importFile = document.getElementById('reviewImportFile');
  const transferHelp = document.getElementById('reviewTransferHelp');
  const versionView = document.getElementById('reviewVersion');
  const form = document.getElementById('reviewForm');
  const textInput = document.getElementById('reviewText');
  const saveButton = document.getElementById('reviewSave');
  const list = document.getElementById('reviewList');
  const empty = document.getElementById('reviewEmpty');
  const reviewVersion = (new URLSearchParams(location.search).get('reviewVersion') || '').trim().slice(0, 40);
  const storageKey = 'komarov-ui-review-notes-v1:' + (reviewVersion || 'unversioned');
  const bundleKind = 'izomapa-ui-review-notes';
  const maxBundleBytes = 1_000_000;
  const maxNotes = 500;
  versionView.textContent = reviewVersion ? 'Označená verze: ' + reviewVersion : 'Verze není označená (jednorevizní pilot).';
  let selected = null;
  let picking = false;
  let highlighted = null;
  let highlightTimer = 0;
  let noticeTimer = 0;

  openButton.hidden = false;
  exportButton.disabled = !reviewVersion;
  importButton.disabled = !reviewVersion;
  transferHelp.textContent = reviewVersion
    ? 'Soubor obsahuje připomínky pro označení ' + reviewVersion + '. Předávejte ho pouze přes soukromý kanál.'
    : 'Přenos zapnete přidáním ?reviewVersion=<SHA> do adresy. Bez štítku nelze bezpečně ověřit stejnou revizi.';

  function readNotes() {
    try {
      const value = JSON.parse(localStorage.getItem(storageKey) || '[]');
      return Array.isArray(value) ? value.filter(note =>
        note && typeof note.id === 'string' && typeof note.selector === 'string' &&
        typeof note.label === 'string' && typeof note.text === 'string' &&
        typeof note.resolved === 'boolean'
      ).map(note => ({
        id: note.id, selector: note.selector, label: note.label, text: note.text,
        resolved: note.resolved,
        revision: Number.isSafeInteger(note.revision) && note.revision > 0 ? note.revision : 1
      })) : [];
    } catch {
      statusView.textContent = 'Tento prohlížeč nedovolil načíst místní poznámky.';
      return [];
    }
  }

  let notes = readNotes();

  function saveNotes(candidate = notes) {
    try {
      localStorage.setItem(storageKey, JSON.stringify(candidate));
      return true;
    } catch {
      statusView.textContent = 'Poznámku se nepodařilo uložit v tomto prohlížeči.';
      return false;
    }
  }

  function selectorFor(element) {
    const parts = [];
    let current = element;
    while (current && current.nodeType === 1 && current !== document.documentElement) {
      if (current.id) {
        parts.unshift('#' + CSS.escape(current.id));
        break;
      }
      const parent = current.parentElement;
      const siblings = parent ? Array.from(parent.children).filter(item => item.localName === current.localName) : [];
      parts.unshift(current.localName + ':nth-of-type(' + (siblings.indexOf(current) + 1) + ')');
      current = parent;
      if (parts.length >= 7) break;
    }
    return parts.join(' > ');
  }

  function labelFor(element) {
    const label = element.getAttribute('aria-label') || element.getAttribute('title') ||
      (element.innerText || '').replace(/\\s+/g, ' ').trim() || element.localName;
    return label.slice(0, 100);
  }

  function findTarget(note) {
    try { return document.querySelector(note.selector); } catch { return null; }
  }

  function sameNoteContent(a, b) {
    return a.selector === b.selector && a.label === b.label &&
      a.text === b.text && a.resolved === b.resolved;
  }

  function render() {
    list.replaceChildren();
    empty.hidden = notes.length > 0;
    for (const note of notes) {
      const item = document.createElement('li');
      item.className = 'review-note' + (note.resolved ? ' is-resolved' : '');
      const heading = document.createElement('strong');
      heading.className = 'review-note-target';
      heading.textContent = note.label || 'Prvek obrazovky';
      const body = document.createElement('p');
      body.textContent = note.text;
      const state = document.createElement('span');
      state.className = 'review-note-state' + (findTarget(note) ? '' : ' is-missing');
      state.textContent = (note.resolved ? 'Vyřešeno' : 'Otevřeno') + ' · ' + (findTarget(note) ? 'Prvek nalezen' : 'Kotva chybí');
      const actions = document.createElement('div');
      actions.className = 'review-note-actions';
      const show = document.createElement('button');
      show.type = 'button';
      show.className = 'px-btn';
      show.textContent = 'Ukázat prvek';
      show.addEventListener('click', () => showTarget(note));
      const resolve = document.createElement('button');
      resolve.type = 'button';
      resolve.className = 'px-btn';
      resolve.textContent = note.resolved ? 'Znovu otevřít' : 'Vyřešit';
      resolve.setAttribute('aria-pressed', String(note.resolved));
      resolve.addEventListener('click', () => {
        const previous = note.resolved;
        note.resolved = !previous;
        note.revision = (note.revision || 1) + 1;
        if (saveNotes()) {
          statusView.textContent = note.resolved ? 'Poznámka je vyřešená.' : 'Poznámka je znovu otevřená.';
          render();
        } else {
          note.resolved = previous;
          note.revision -= 1;
        }
      });
      actions.append(show, resolve);
      item.append(heading, body, state, actions);
      list.append(item);
    }
  }

  function announce(message) {
    statusView.textContent = message;
    if (!dialog.open) {
      notice.textContent = message;
      notice.hidden = false;
      clearTimeout(noticeTimer);
      noticeTimer = setTimeout(() => { notice.hidden = true; }, 5000);
    }
  }

  function showTarget(note) {
    const element = findTarget(note);
    if (!element) {
      statusView.textContent = 'Původní prvek už na této obrazovce není. Kotva chybí; poznámku ponechávám.';
      return;
    }
    dialog.close();
    element.scrollIntoView({block: 'center', behavior: 'smooth'});
    if (highlighted) highlighted.classList.remove('review-highlight');
    clearTimeout(highlightTimer);
    highlighted = element;
    element.classList.add('review-highlight');
    highlightTimer = setTimeout(() => {
      element.classList.remove('review-highlight');
      if (highlighted === element) highlighted = null;
    }, 1800);
    announce('Zvýraznil jsem „' + note.label + '“.');
  }

  function stopPicking(message) {
    picking = false;
    document.documentElement.classList.remove('review-picking');
    pickHint.hidden = true;
    pickButton.setAttribute('aria-pressed', 'false');
    if (message) announce(message);
  }

  function startPicking() {
    picking = true;
    dialog.close();
    pickHint.hidden = false;
    document.documentElement.classList.add('review-picking');
    pickButton.setAttribute('aria-pressed', 'true');
  }

  openButton.addEventListener('click', () => {
    render();
    dialog.showModal();
  });
  closeButton.addEventListener('click', () => dialog.close());
  pickButton.addEventListener('click', startPicking);
  cancelPickButton.addEventListener('click', () => stopPicking('Výběr prvku byl zrušen.'));
  document.addEventListener('keydown', event => {
    if (picking && event.key === 'Escape') {
      event.preventDefault();
      stopPicking('Výběr prvku byl zrušen.');
    }
  }, true);
  document.addEventListener('click', event => {
    if (!picking || dialog.contains(event.target) || event.target.closest('#reviewOpen, #reviewPickHint')) return;
    const element = event.target.closest('button, a, label, summary, input, select, textarea, [role], h1, h2, h3, p, section, details, canvas') || event.target;
    if (element.closest('#reviewDlg, #reviewPickHint, #reviewOpen')) return;
    event.preventDefault();
    event.stopPropagation();
    event.stopImmediatePropagation();
    selected = {selector: selectorFor(element), label: labelFor(element)};
    stopPicking('Vybraný prvek: ' + selected.label);
    targetView.textContent = selected.label + ' · ' + selected.selector;
    textInput.value = '';
    saveButton.disabled = false;
    dialog.showModal();
    textInput.focus();
  }, true);

  form.addEventListener('submit', event => {
    event.preventDefault();
    const text = textInput.value.trim();
    if (!selected || !text) return;
    const note = {
      id: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2)),
      selector: selected.selector,
      label: selected.label,
      text: text.slice(0, 500),
      resolved: false,
      revision: 1
    };
    notes.unshift(note);
    if (!saveNotes()) {
      notes.shift();
      return;
    }
    statusView.textContent = 'Poznámka je uložená jen v tomto prohlížeči.';
    selected = null;
    targetView.textContent = 'Vyberte další prvek na obrazovce.';
    textInput.value = '';
    saveButton.disabled = true;
    render();
  });

  exportButton.addEventListener('click', () => {
    if (!reviewVersion) return;
    const bundle = {
      kind: bundleKind,
      schemaVersion: 1,
      reviewVersion,
      exportedAt: new Date().toISOString(),
      notes: notes.map(note => ({
        id: note.id, selector: note.selector, label: note.label, text: note.text,
        resolved: note.resolved, revision: note.revision || 1
      }))
    };
    const blob = new Blob([JSON.stringify(bundle, null, 2)], {type: 'application/json'});
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    const safeVersion = reviewVersion.replace(/[^a-zA-Z0-9._-]/g, '-');
    link.href = url;
    link.download = 'izomapa-review-' + safeVersion + '-' + new Date().toISOString().slice(0, 10) + '.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    announce('Export připraven: ' + notes.length + ' poznámek pro revizi ' + reviewVersion + '.');
  });

  function validateBundle(bundle) {
    if (!reviewVersion) throw Error('Nejdřív označte revizi přes reviewVersion.');
    if (!bundle || bundle.kind !== bundleKind || bundle.schemaVersion !== 1) {
      throw Error('Soubor nemá podporovaný formát poznámek.');
    }
    if (bundle.reviewVersion !== reviewVersion) {
      throw Error('Soubor patří jiné revizi. Nic nebylo změněno.');
    }
    if (!Array.isArray(bundle.notes) || bundle.notes.length > maxNotes) {
      throw Error('Počet poznámek v souboru překračuje limit.');
    }
    const ids = new Set();
    return bundle.notes.map(note => {
      if (!note || typeof note.id !== 'string' || !/^[a-zA-Z0-9._-]{1,80}$/.test(note.id) ||
          typeof note.selector !== 'string' || note.selector.length > 1000 ||
          typeof note.label !== 'string' || note.label.length > 100 ||
          typeof note.text !== 'string' || !note.text.trim() || note.text.length > 500 ||
          typeof note.resolved !== 'boolean' || !Number.isSafeInteger(note.revision) ||
          note.revision < 1 || note.revision > 1000000) {
        throw Error('Soubor obsahuje neplatný záznam.');
      }
      if (ids.has(note.id)) throw Error('Soubor obsahuje duplicitní ID. Nic nebylo změněno.');
      ids.add(note.id);
      return {
        id: note.id, selector: note.selector, label: note.label,
        text: note.text, resolved: note.resolved, revision: note.revision
      };
    });
  }

  async function importBundleFile(file) {
    if (!file) return;
    try {
      if (file.size > maxBundleBytes) throw Error('Soubor je větší než 1 MB.');
      const imported = validateBundle(JSON.parse(await file.text()));
      const next = notes.map(note => ({...note}));
      let added = 0, updated = 0, skipped = 0, conflicts = 0;
      for (const incoming of imported) {
        const index = next.findIndex(note => note.id === incoming.id);
        if (index < 0) {
          next.push(incoming);
          added += 1;
          continue;
        }
        const current = next[index];
        if (incoming.revision > current.revision) {
          next[index] = incoming;
          updated += 1;
        } else if (incoming.revision < current.revision || sameNoteContent(incoming, current)) {
          skipped += 1;
        } else {
          conflicts += 1;
        }
      }
      if (added || updated) {
        if (!saveNotes(next)) return;
        notes = next;
      }
      render();
      announce('Import hotov: ' + added + ' nových, ' + updated + ' aktualizovaných, ' +
        skipped + ' duplicitních nebo starších. ' +
        (conflicts ? conflicts + ' kolizí stejné revize zůstalo beze změny.' : ''));
    } catch (error) {
      announce('Import odmítnut: ' + (error && error.message ? error.message : 'neplatný soubor'));
    }
  }

  importButton.addEventListener('click', () => {
    if (reviewVersion) importFile.click();
  });
  importFile.addEventListener('change', async () => {
    const file = importFile.files && importFile.files[0];
    importFile.value = '';
    await importBundleFile(file);
  });

  render();
})();
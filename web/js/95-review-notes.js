// Review-only poznámky k UI prvkům. Bez účtu, přenosu dat a síťových požadavků.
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
  const versionView = document.getElementById('reviewVersion');
  const form = document.getElementById('reviewForm');
  const textInput = document.getElementById('reviewText');
  const saveButton = document.getElementById('reviewSave');
  const list = document.getElementById('reviewList');
  const empty = document.getElementById('reviewEmpty');
  const reviewVersion = (new URLSearchParams(location.search).get('reviewVersion') || '').trim().slice(0, 40);
  const storageKey = 'komarov-ui-review-notes-v1:' + (reviewVersion || 'unversioned');
  versionView.textContent = reviewVersion ? 'Označená verze: ' + reviewVersion : 'Verze není označená (jednorevizní pilot).';
  let selected = null;
  let picking = false;
  let highlighted = null;
  let highlightTimer = 0;
  let noticeTimer = 0;

  openButton.hidden = false;

  function readNotes() {
    try {
      const value = JSON.parse(localStorage.getItem(storageKey) || '[]');
      return Array.isArray(value) ? value.filter(note =>
        note && typeof note.id === 'string' && typeof note.selector === 'string' &&
        typeof note.label === 'string' && typeof note.text === 'string' &&
        typeof note.resolved === 'boolean'
      ) : [];
    } catch {
      statusView.textContent = 'Tento prohlížeč nedovolil načíst místní poznámky.';
      return [];
    }
  }

  let notes = readNotes();

  function saveNotes() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(notes));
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
      state.className = 'review-note-state';
      state.textContent = note.resolved ? 'Vyřešeno' : 'Otevřeno';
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
        note.resolved = !note.resolved;
        if (saveNotes()) {
          statusView.textContent = note.resolved ? 'Poznámka je vyřešená.' : 'Poznámka je znovu otevřená.';
          render();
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
    let element = null;
    try { element = document.querySelector(note.selector); } catch {}
    if (!element) {
      statusView.textContent = 'Původní prvek už na této obrazovce není.';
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
      resolved: false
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

  render();
})();
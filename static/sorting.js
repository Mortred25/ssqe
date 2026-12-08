(() => {
  const select = document.getElementById('algo');
  const info = document.getElementById('sort-info');
  if (select && info) {
    const infoText = {merge: 'Merge Sort: membagi data, lalu menggabungkannya secara terurut. Stabil.', quick: 'Quick Sort: memilih pivot, lalu mempartisi data. Tidak stabil.'};
    select.addEventListener('change', () => { info.textContent = infoText[select.value]; });
  }
  const source = document.getElementById('sort-data');
  if (!source) return;
  const traces = JSON.parse(source.textContent);
  const groups = document.getElementById('sort-groups');
  const title = document.getElementById('sort-step-title');
  const counter = document.getElementById('sort-counter');
  const prev = document.getElementById('sort-prev');
  const next = document.getElementById('sort-next');
  const play = document.getElementById('sort-play');
  const tabs = document.querySelectorAll('[data-sort]');
  let algo = select && select.value === 'quick' ? 'quick' : 'merge', step = 0, timer = null;
  const stop = () => { if (timer !== null) clearInterval(timer); timer = null; play.textContent = 'Putar otomatis'; };
  function render() {
    const steps = traces[algo], frame = steps[step];
    title.textContent = frame.judul;
    counter.textContent = `${step + 1} / ${steps.length}`;
    prev.disabled = step === 0; next.disabled = step === steps.length - 1;
    tabs.forEach(t => t.setAttribute('aria-pressed', String(t.dataset.sort === algo)));
    groups.replaceChildren();
    frame.kelompok.forEach(items => {
      const group = document.createElement('div'); group.className = 'sort-group';
      if (!items.length) { group.classList.add('sort-empty'); group.textContent = 'Kosong'; }
      items.forEach(item => {
        const tile = document.createElement('div'); tile.className = 'sort-tile';
        if (item.rujukan === frame.pivot) tile.classList.add('sort-pivot');
        const score = document.createElement('strong'); score.textContent = item.skor.toFixed(6);
        const ref = document.createElement('span'); ref.textContent = item.rujukan;
        tile.append(score, ref); group.append(tile);
      });
      groups.append(group);
    });
    if (next.disabled) stop();
  }
  tabs.forEach(tab => tab.addEventListener('click', () => { stop(); algo = tab.dataset.sort; step = 0; render(); }));
  prev.addEventListener('click', () => { stop(); if (step > 0) step--; render(); });
  next.addEventListener('click', () => { stop(); if (step < traces[algo].length - 1) step++; render(); });
  document.getElementById('sort-reset').addEventListener('click', () => { stop(); step = 0; render(); });
  play.addEventListener('click', () => {
    if (timer !== null) { stop(); return; }
    if (step === traces[algo].length - 1) { step = 0; render(); }
    play.textContent = 'Jeda';
    timer = setInterval(() => { if (step < traces[algo].length - 1) step++; render(); }, 1000);
  });
  render();
})();

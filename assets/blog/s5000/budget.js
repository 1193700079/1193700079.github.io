// Counterfactual for a measured, non-overlapping MD trace. Never a hardware result.
(() => {
  const box = document.getElementById('s5-budget');
  if (!box) return;
  const select = box.querySelector('select');
  const slider = box.querySelector('input');
  const out = (name, value) => {
    box.querySelector('[data-out="' + name + '"]').textContent = value;
  };
  const pct = x => (100 * x).toFixed(2) + '%';
  const render = () => {
    const entry = select.selectedOptions[0];
    const t = Number(entry.dataset.time);
    const part = Number(entry.dataset.fit);
    const factor = Number(slider.value);
    const target = t - part + part / factor;
    out('multiple', factor.toFixed(2) + '×');
    out('share', pct(part / t));
    out('base', t.toFixed(2));
    out('new', target.toFixed(2));
    out('ratio', (t / target).toFixed(3) + '×');
    out('ceiling', (t / (t - part)).toFixed(3) + '×');
    box.style.setProperty('--other', pct(1 - part / t));
    box.style.setProperty('--fit', pct(part / t));
    box.style.setProperty('--new-fit', pct(part / (t * factor)));
  };
  select.addEventListener('change', render);
  slider.addEventListener('input', render);
  render();
  box.hidden = false;
})();

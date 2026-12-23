const sourceSelect = document.querySelector('#source-language');
const targetSelect = document.querySelector('#target-language');
const sourceText = document.querySelector('#source-text');
const translatedText = document.querySelector('#translated-text');
const translateButton = document.querySelector('#translate-button');
const errorMessage = document.querySelector('#error-message');
const historyKey = 'lingua.translationHistory.v1';
const historySection = document.querySelector('#history-section');
const languageName = (select) => select.options[select.selectedIndex]?.textContent || '';
sourceText.addEventListener('input', () => { document.querySelector('#char-count').textContent = `${sourceText.value.length.toLocaleString()} / 5,000`; });
targetSelect.addEventListener('change', () => { document.querySelector('#output-language').textContent = languageName(targetSelect); });
document.querySelector('#swap-button').addEventListener('click', () => {
  const oldSource = sourceSelect.value; sourceSelect.value = targetSelect.value; targetSelect.value = oldSource;
  document.querySelector('#output-language').textContent = languageName(targetSelect);
  const oldResult = translatedText.classList.contains('is-placeholder') ? '' : translatedText.textContent;
  if (oldResult) { sourceText.value = oldResult; sourceText.dispatchEvent(new Event('input')); }
  translatedText.textContent = 'Your translation will appear here'; translatedText.classList.add('is-placeholder'); setReady(false);
});
document.querySelector('#clear-button').addEventListener('click', () => {
  sourceText.value = ''; sourceText.dispatchEvent(new Event('input')); translatedText.textContent = 'Your translation will appear here';
  translatedText.classList.add('is-placeholder'); errorMessage.hidden = true; document.querySelector('#result-state').textContent = 'Ready when you are'; setReady(false); sourceText.focus();
});
function setReady(ready) { document.querySelector('#copy-button').disabled = !ready; document.querySelector('#listen-button').disabled = !ready || !('speechSynthesis' in window); }
function setLoading(loading) { translateButton.disabled = loading; translateButton.querySelector('.button-label').textContent = loading ? 'Translating' : 'Translate'; translateButton.querySelector('.button-arrow').innerHTML = loading ? '<span class="loading-spinner"></span>' : '→'; }
translateButton.addEventListener('click', async () => {
  errorMessage.hidden = true;
  if (!sourceText.value.trim()) { errorMessage.textContent = 'Enter some text to translate.'; errorMessage.hidden = false; sourceText.focus(); return; }
  if (sourceSelect.value === targetSelect.value) { errorMessage.textContent = 'Choose two different languages.'; errorMessage.hidden = false; return; }
  setLoading(true); document.querySelector('#result-state').textContent = 'Translating…';
  try {
    const response = await fetch('/api/translate', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:sourceText.value,source:sourceSelect.value,target:targetSelect.value})});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Translation failed. Please try again.');
    translatedText.textContent = data.translated_text; translatedText.classList.remove('is-placeholder'); document.querySelector('#result-state').textContent = 'Translation complete'; setReady(true);
    saveHistory({text:sourceText.value, translated:data.translated_text, source:sourceSelect.value, target:targetSelect.value, time:Date.now()});
  } catch (error) { errorMessage.textContent = error.message || 'Something went wrong. Please try again.'; errorMessage.hidden = false; document.querySelector('#result-state').textContent = 'Translation could not be completed'; setReady(false); }
  finally { setLoading(false); }
});
document.querySelector('#copy-button').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(translatedText.textContent); document.querySelector('#result-state').textContent = 'Copied to clipboard'; setTimeout(() => { if (document.querySelector('#result-state').textContent === 'Copied to clipboard') document.querySelector('#result-state').textContent = 'Translation complete'; }, 1500); }
  catch { errorMessage.textContent = 'Clipboard access is unavailable in this browser.'; errorMessage.hidden = false; }
});
document.querySelector('#listen-button').addEventListener('click', () => {
  if (!('speechSynthesis' in window)) return; speechSynthesis.cancel(); const utterance = new SpeechSynthesisUtterance(translatedText.textContent); utterance.lang = targetSelect.value; speechSynthesis.speak(utterance);
});
function readHistory() { try { const value = JSON.parse(localStorage.getItem(historyKey) || '[]'); return Array.isArray(value) ? value : []; } catch { return []; } }
function saveHistory(item) { const history = [item, ...readHistory().filter(entry => !(entry.text === item.text && entry.source === item.source && entry.target === item.target))].slice(0, 8); localStorage.setItem(historyKey, JSON.stringify(history)); renderHistory(); }
function renderHistory() {
  const history = readHistory(); historySection.hidden = history.length === 0; const list = document.querySelector('#history-list'); list.replaceChildren();
  for (const entry of history) {
    const card = document.createElement('article'); card.className = 'history-item'; card.tabIndex = 0;
    const route = document.createElement('span'); route.className = 'history-route'; route.textContent = `${entry.source.toUpperCase()} → ${entry.target.toUpperCase()}`;
    const original = document.createElement('span'); original.className = 'history-source'; original.textContent = entry.text;
    const result = document.createElement('span'); result.className = 'history-result'; result.textContent = entry.translated; card.append(route, original, result);
    const load = () => { sourceSelect.value = entry.source; targetSelect.value = entry.target; sourceText.value = entry.text; sourceText.dispatchEvent(new Event('input')); translatedText.textContent = entry.translated; translatedText.classList.remove('is-placeholder'); document.querySelector('#output-language').textContent = languageName(targetSelect); document.querySelector('#result-state').textContent = 'From your recent history'; setReady(true); window.scrollTo({top:0,behavior:'smooth'}); };
    card.addEventListener('click', load); card.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); load(); } }); list.append(card);
  }
}
document.querySelector('#clear-history').addEventListener('click', () => { localStorage.removeItem(historyKey); renderHistory(); });
renderHistory();

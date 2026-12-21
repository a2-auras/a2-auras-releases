'use strict';

const repo = 'a2-auras/a2-auras-releases';
const latest = 'https://api.github.com/repos/' + repo + '/releases/latest';
const buttons = document.querySelectorAll('[data-release]');

function statusText(message) {
  document.querySelectorAll('[data-status]').forEach(node => { node.textContent = message; });
}

// Only link to a complete, stable release in this repository. Do not follow a URL from metadata.
function installer(release) {
  const match = /^v?((?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*))$/.exec(release.tag_name);
  if (!match || release.draft !== false || release.prerelease !== false || !Array.isArray(release.assets)) return;
  const version = match[1];
  const setup = 'A2-Auras_' + version + '_x64-setup.exe';
  const required = new Map([
    [setup, Number.MAX_SAFE_INTEGER],
    ['A2-Auras-windows-x64.bin', 128 * 1024 * 1024],
    ['A2-Auras-windows-x64.bin.sig', 16384],
    ['A2-Auras-data.pack', 4 + 16384 + 16 * 1024 * 1024]
  ]);
  let size;
  for (const [name, max] of required) {
    const files = release.assets.filter(file => file.name === name);
    const file = files[0];
    if (files.length !== 1 || file.state !== 'uploaded' || !Number.isSafeInteger(file.size) ||
        file.size <= 0 || file.size > max) return;
    if (name === setup) size = file.size;
  }
  return { version, size, url: 'https://github.com/' + repo + '/releases/download/' + match[0] + '/' + setup };
}

async function checkRelease() {
  const request = new AbortController();
  const timeout = setTimeout(() => request.abort(), 9000);
  statusText('Проверяем выпуски на GitHub…');
  try {
    const response = await fetch(latest, { signal: request.signal, credentials: 'omit', referrerPolicy: 'no-referrer' });
    if (response.status === 404) return statusText('Первый выпуск готовится. Здесь появится установщик.');
    if (!response.ok) throw new Error();
    const file = installer(await response.json());
    if (!file) return statusText('Проверяем комплект выпуска. Загляните чуть позже.');
    for (const link of buttons) {
      link.href = file.url;
      link.querySelector('span').textContent = 'Скачать для Windows';
      link.querySelector('use').setAttribute('href', '#download');
    }
    const size = (file.size / 1048576).toLocaleString('ru-RU', { maximumFractionDigits: 1 });
    statusText('Версия ' + file.version + ' · ' + size + ' МБ · Установщик x64');
  } catch {
    statusText('Не удалось проверить версию. Откройте выпуски на GitHub.');
  } finally {
    clearTimeout(timeout);
  }
}

const demo = document.querySelector('.app-frame');
const modes = {
  cooldown: 'Иконка обесцвечена до конца отката. Выберите «Готово».',
  ready: 'Умение готово. Для подсветки не хватает эффекта «Замедленный урон».',
  buffed: 'Совпали все четыре условия. В игре можно добавить звук в момент подсветки.'
};
for (const button of demo.querySelectorAll('[data-state]')) {
  button.addEventListener('click', () => {
    const mode = button.dataset.state;
    demo.dataset.mode = mode;
    demo.querySelectorAll('[data-state]').forEach(item => item.setAttribute('aria-pressed', item === button));
    demo.querySelector('li:last-child span').textContent = mode === 'buffed' ? '6 с' : '—';
    demo.querySelector('p').textContent = modes[mode];
  });
}
const frame = document.querySelector('.hero__window');
if (matchMedia('(hover: hover) and (prefers-reduced-motion: no-preference)').matches) {
  frame.addEventListener('pointermove', event => {
    const rect = frame.getBoundingClientRect();
    frame.style.setProperty('--pointer', (event.clientX - rect.left) + 'px ' + (event.clientY - rect.top) + 'px');
  });
  frame.addEventListener('pointerleave', () => frame.style.removeProperty('--pointer'));
}

checkRelease();
window.addEventListener('pageshow', event => { if (event.persisted) checkRelease(); });

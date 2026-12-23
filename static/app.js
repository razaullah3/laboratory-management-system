document.querySelectorAll('input:not([type=checkbox]):not([type=hidden]),select').forEach(e => e.classList.add(e.tagName === 'SELECT' ? 'form-select' : 'form-control'));
document.querySelectorAll('[data-print]').forEach(b => b.onclick = () => window.print());

fetch('/uptime.json', {credentials: 'omit', redirect: 'error'})
  .then(response => response.ok && response.json())
  .then(({percent, updated}) => {
    const age = Date.now() / 1000 - updated;
    if (!Number.isInteger(updated) || age < -60 || age >= 3600 ||
        !Number.isFinite(percent) || percent < 0 || percent > 100) return;
    const link = document.createElement('a');
    link.href = 'https://status.phronema.xyz/';
    link.textContent = percent + '% Uptime last 7 days';
    if (percent <= 65) link.className = 'low';
    document.getElementById('uptime').append(' | ', link);
  }).catch(() => {}); // Status is still available in the menu.

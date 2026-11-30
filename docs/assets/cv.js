const copyButton = document.querySelector('.email-copy');
const copyStatus = document.querySelector('#copy-status');
let copyStatusTimeout;

function showCopyStatus(message) {
  clearTimeout(copyStatusTimeout);
  copyStatus.textContent = message;
  copyStatusTimeout = setTimeout(() => {
    copyStatus.textContent = '';
  }, 2000);
}

copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(copyButton.dataset.email);
    showCopyStatus('Correo copiado al portapapeles.');
  } catch {
    showCopyStatus('No se pudo copiar el correo. Intentá nuevamente.');
  }
});

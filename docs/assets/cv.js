const copyButton = document.querySelector('.email-copy');
const copyStatus = document.querySelector('#copy-status');
const copyToast = document.querySelector('#copy-toast');
let copyStatusTimeout;

function showCopyStatus(message) {
  clearTimeout(copyStatusTimeout);
  copyStatus.textContent = message;
  copyToast.textContent = message;
  copyToast.classList.add('is-visible');

  copyStatusTimeout = setTimeout(() => {
    copyStatus.textContent = '';
    copyToast.classList.remove('is-visible');
  }, 2000);
}

copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(copyButton.dataset.email);
    showCopyStatus(copyButton.dataset.copySuccess);
  } catch {
    showCopyStatus(copyButton.dataset.copyFailure);
  }
});

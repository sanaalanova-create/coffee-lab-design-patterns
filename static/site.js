document.addEventListener('click', event => {
  const button = event.target.closest('[data-step]');
  if (!button) return;
  const input = button.closest('.qty-box').querySelector('input');
  const next = Math.max(1, Math.min(10, Number(input.value) + Number(button.dataset.step)));
  if (next === Number(input.value)) return;
  input.value = next;
  const form = button.closest('.cart-quantity');
  if (form) form.requestSubmit();
});

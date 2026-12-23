const token = document.querySelector('meta[name="csrf-token"]').content;
const feedback = document.querySelector('#feedback');

function showMessage(message, kind = 'success') {
  feedback.textContent = message;
  feedback.className = kind;
}

async function postJson(url, data) {
  const response = await fetch(url, {
    method: 'POST',
    credentials: 'same-origin',
    headers: {'Content-Type': 'application/json', 'X-CSRF-Token': token},
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok || result.status !== 'success') throw new Error(result.message || 'Request failed');
  return result;
}

document.querySelector('#booking-rows').addEventListener('change', async event => {
  const input = event.target.closest('.booking-date');
  if (!input) return;
  const row = input.closest('tr');
  const oldValue = input.dataset.previous || input.defaultValue;
  input.disabled = true;
  try {
    const result = await postJson('/update_booking_date', {
      booking_id: Number(row.dataset.id), date_type: input.dataset.field, new_date: input.value,
    });
    input.defaultValue = input.value;
    input.dataset.previous = input.value;
    row.querySelector('.price').textContent = `NT$ ${result.total_price}`;
    showMessage(result.message);
  } catch (error) {
    input.value = oldValue;
    showMessage(error.message, 'error');
  } finally {
    input.disabled = false;
  }
});

document.querySelector('#booking-rows').addEventListener('click', async event => {
  const button = event.target.closest('.cancel-btn');
  if (!button) return;
  const row = button.closest('tr');
  if (!confirm(`Cancel booking #${row.dataset.id}?`)) return;
  button.disabled = true;
  try {
    const result = await postJson('/cancel_booking', {booking_id: Number(row.dataset.id)});
    row.remove();
    if (!document.querySelector('#booking-rows tr')) {
      document.querySelector('#booking-rows').innerHTML = '<tr id="empty-row"><td colspan="8">No bookings yet. Add one at the guest site.</td></tr>';
    }
    showMessage(result.message);
  } catch (error) {
    button.disabled = false;
    showMessage(error.message, 'error');
  }
});

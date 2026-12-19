document.addEventListener('DOMContentLoaded', () => {
    const seats = document.querySelectorAll('.seat[data-seat]');
    if (!seats.length) return;

    const selected = new Map();
    const labelEl = document.getElementById('selected-label');
    const totalEl = document.getElementById('selected-total');
    const inputsEl = document.getElementById('seat-inputs');
    const payBtn = document.getElementById('pay-btn');

    document.querySelectorAll('.seat.selected').forEach(el => {
        selected.set(el.dataset.seat, parseFloat(el.dataset.price));
    });

    function refresh() {
        inputsEl.innerHTML = '';
        let total = 0;
        const labels = [];
        selected.forEach((price, id) => {
            const btn = document.querySelector(`.seat[data-seat="${id}"]`);
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'seat_ids';
            input.value = id;
            input.setAttribute('form', 'sale-form');
            inputsEl.appendChild(input);
            total += price;
            labels.push(`${btn.closest('.seat-row').querySelector('.row-label').textContent} ряд, место ${btn.textContent}`);
        });
        labelEl.textContent = labels.length ? labels.join('; ') : 'нет';
        totalEl.textContent = total.toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + ' ₽';
        payBtn.disabled = selected.size === 0;
    }

    seats.forEach(el => {
        el.addEventListener('click', () => {
            const id = el.dataset.seat;
            if (selected.has(id)) {
                selected.delete(id);
                el.classList.remove('selected');
            } else {
                selected.set(id, parseFloat(el.dataset.price));
                el.classList.add('selected');
            }
            refresh();
        });
    });

    refresh();
});

document.addEventListener('DOMContentLoaded', () => {
    const statusSel = document.getElementById('f_discount_status');
    const untilInput = document.getElementById('f_discount_valid_until');
    if (statusSel && untilInput) {
        statusSel.addEventListener('change', () => {
            if (statusSel.value === 'подтверждена' && !untilInput.value) {
                const d = new Date();
                d.setFullYear(d.getFullYear() + 1);
                untilInput.value = d.toISOString().slice(0, 10);
            }
        });
    }
});

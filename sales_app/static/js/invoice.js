// ==================== API BASE URL ====================
const API_BASE = 'http://localhost:5000/api';

// ==================== STATE ====================
let customers = [];
let items = [];
let selectedCustomer = null;
let invoiceItems = [];
let currentInvoiceId = null;

// ==================== UTILITY FUNCTIONS ====================
function showAlert(message, type = 'success') {
    const alertContainer = document.getElementById('alert-container');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    alertContainer.appendChild(alert);

    setTimeout(() => {
        alert.remove();
    }, 5000);
}

function formatNumber(num) {
    return parseFloat(num).toFixed(2);
}

// ==================== LOAD DATA ====================
async function loadCustomers() {
    try {
        const response = await fetch(`${API_BASE}/customers`);
        const data = await response.json();

        if (data.success) {
            customers = data.customers;
            const select = document.getElementById('customer-select');
            select.innerHTML = '<option value="">-- اختر عميل --</option>';

            customers.forEach(customer => {
                const option = document.createElement('option');
                option.value = customer.id;
                option.textContent = `${customer.name} (الرصيد: ${formatNumber(customer.balance)} ج.م)`;
                option.dataset.balance = customer.balance;
                select.appendChild(option);
            });
        }
    } catch (error) {
        showAlert('فشل تحميل العملاء', 'danger');
        console.error(error);
    }
}

async function loadItems() {
    try {
        const response = await fetch(`${API_BASE}/items`);
        const data = await response.json();

        if (data.success) {
            items = data.items;
            const select = document.getElementById('item-select');
            select.innerHTML = '<option value="">-- اختر صنف --</option>';

            items.forEach(item => {
                const option = document.createElement('option');
                option.value = item.id;
                option.textContent = `${item.name} (${formatNumber(item.price_per_kg)} ج.م/كيلو)`;
                option.dataset.name = item.name;
                option.dataset.price = item.price_per_kg;
                select.appendChild(option);
            });
        }
    } catch (error) {
        showAlert('فشل تحميل الأصناف', 'danger');
        console.error(error);
    }
}

// ==================== CUSTOMER SELECTION ====================
document.getElementById('customer-select').addEventListener('change', (e) => {
    const customerId = e.target.value;

    if (!customerId) {
        selectedCustomer = null;
        document.getElementById('customer-balance-display').value = '0.00 ج.م';
        document.getElementById('previous-balance-section').classList.add('hidden');
        updateCalculations();
        return;
    }

    const customer = customers.find(c => c.id == customerId);
    selectedCustomer = customer;

    document.getElementById('customer-balance-display').value = `${formatNumber(customer.balance)} ج.م`;

    if (customer.balance > 0) {
        document.getElementById('previous-balance-section').classList.remove('hidden');
        document.getElementById('previous-balance-amount').textContent = `${formatNumber(customer.balance)} ج.م`;
    } else {
        document.getElementById('previous-balance-section').classList.add('hidden');
    }

    updateCalculations();
});

// ==================== ADD ITEM TO INVOICE ====================
document.getElementById('add-item-btn').addEventListener('click', () => {
    const itemSelect = document.getElementById('item-select');
    const quantity = parseFloat(document.getElementById('item-quantity').value);

    if (!itemSelect.value) {
        showAlert('يرجى اختيار صنف', 'warning');
        return;
    }

    if (!quantity || quantity <= 0) {
        showAlert('يرجى إدخال كمية صحيحة', 'warning');
        return;
    }

    const selectedOption = itemSelect.options[itemSelect.selectedIndex];
    const item = {
        item_id: parseInt(itemSelect.value),
        name: selectedOption.dataset.name,
        quantity_kg: quantity,
        price_per_kg: parseFloat(selectedOption.dataset.price),
        total_price: quantity * parseFloat(selectedOption.dataset.price)
    };

    invoiceItems.push(item);
    renderInvoiceItems();
    updateCalculations();

    // Reset form
    document.getElementById('item-quantity').value = '';
    itemSelect.value = '';
});

// ==================== RENDER INVOICE ITEMS ====================
function renderInvoiceItems() {
    const tbody = document.querySelector('#invoice-items-table tbody');
    tbody.innerHTML = '';

    invoiceItems.forEach((item, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.name}</td>
            <td>${formatNumber(item.quantity_kg)}</td>
            <td>${formatNumber(item.price_per_kg)}</td>
            <td>${formatNumber(item.total_price)}</td>
            <td>
                <button class="btn btn-danger" onclick="removeItem(${index})">حذف</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function removeItem(index) {
    invoiceItems.splice(index, 1);
    renderInvoiceItems();
    updateCalculations();
}

// ==================== CALCULATIONS ====================
function updateCalculations() {
    const previousBalance = selectedCustomer ? selectedCustomer.balance : 0;
    const itemsTotal = invoiceItems.reduce((sum, item) => sum + item.total_price, 0);
    const paymentAmount = parseFloat(document.getElementById('payment-amount').value) || 0;
    const invoiceType = document.getElementById('invoice-type').value;

    let newBalance = 0;
    let grandTotal = 0;

    if (invoiceType === 'return') {
        grandTotal = itemsTotal;
        newBalance = previousBalance - itemsTotal;
    } else {
        grandTotal = previousBalance + itemsTotal;
        newBalance = grandTotal - paymentAmount;
    }

    document.getElementById('items-subtotal').textContent = `${formatNumber(itemsTotal)} ج.م`;

    if (invoiceType === 'return') {
        document.getElementById('grand-total').textContent = `-${formatNumber(itemsTotal)} ج.م (مرتجع)`;
        document.getElementById('grand-total').style.color = 'var(--success)';
    } else {
        document.getElementById('grand-total').textContent = `${formatNumber(grandTotal)} ج.م`;
        document.getElementById('grand-total').style.color = 'var(--primary-lighter)';
    }

    document.getElementById('new-balance').textContent = `${formatNumber(newBalance)} ج.م`;

    // Enable/disable create invoice button
    const createBtn = document.getElementById('create-invoice-btn');
    createBtn.disabled = !selectedCustomer || invoiceItems.length === 0;
}

document.getElementById('payment-amount').addEventListener('input', updateCalculations);
document.getElementById('invoice-type').addEventListener('change', updateCalculations);

// ==================== CREATE INVOICE ====================
document.getElementById('create-invoice-btn').addEventListener('click', async () => {
    if (!selectedCustomer || invoiceItems.length === 0) {
        showAlert('يرجى اختيار عميل وإضافة صنف واحد على الأقل', 'warning');
        return;
    }

    const paymentAmount = parseFloat(document.getElementById('payment-amount').value) || 0;
    const invoiceType = document.getElementById('invoice-type').value;

    const invoiceData = {
        customer_id: selectedCustomer.id,
        items: invoiceItems.map(item => ({
            item_id: item.item_id,
            quantity_kg: item.quantity_kg
        })),
        payment_amount: paymentAmount,
        type: invoiceType
    };

    try {
        const response = await fetch(`${API_BASE}/invoices`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(invoiceData)
        });

        const data = await response.json();

        if (data.success) {
            currentInvoiceId = data.invoice.id;
            const invId = data.invoice ? data.invoice.id : data.invoice_id;

            showAlert(`تم إنشاء الفاتورة #INV-${String(invId).padStart(5, '0')} بنجاح!`, 'success');

            // Enable PDF download
            const pdfBtn = document.getElementById('download-pdf-btn');
            pdfBtn.disabled = false;
            pdfBtn.onclick = () => {
                window.open(data.pdf_url || `${API_BASE}/invoices/${invId}/pdf`, '_blank');
            };

            // Reload customers to update balances
            await loadCustomers();

            // Reset state
            invoiceItems = [];
            renderInvoiceItems();
            document.getElementById('payment-amount').value = '0';

            // Re-select customer to update UI
            document.getElementById('customer-select').value = selectedCustomer.id;
            const updatedCustomer = customers.find(c => c.id == selectedCustomer.id);
            if (updatedCustomer) {
                selectedCustomer = updatedCustomer;
                document.getElementById('customer-balance-display').value = `${formatNumber(updatedCustomer.balance)} ج.م`;
                if (updatedCustomer.balance > 0) {
                    document.getElementById('previous-balance-amount').textContent = `${formatNumber(updatedCustomer.balance)} ج.م`;
                }
                updateCalculations();
            }

        } else {
            showAlert(data.error || 'فشل إنشاء الفاتورة', 'danger');
        }
    } catch (error) {
        showAlert('فشل إنشاء الفاتورة', 'danger');
        console.error(error);
    }
});

// ==================== DOWNLOAD PDF ====================
document.getElementById('download-pdf-btn').addEventListener('click', () => {
    if (!currentInvoiceId) {
        showAlert('لا توجد فاتورة للتحميل. يرجى إنشاء فاتورة أولاً.', 'warning');
        return;
    }

    window.open(`${API_BASE}/invoices/${currentInvoiceId}/pdf`, '_blank');
    showAlert('بدأ تحميل الـ PDF!', 'success');
});

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', () => {
    loadCustomers();
    loadItems();
});

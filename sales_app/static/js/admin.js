// ==================== API BASE URL ====================
const API_BASE = 'http://localhost:5000/api';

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

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ar-EG') + ' ' + date.toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
}

function formatNumber(num) {
    return parseFloat(num).toFixed(2);
}

// ==================== TAB FUNCTIONALITY ====================
const tabs = document.querySelectorAll('.tab');
const contents = document.querySelectorAll('.tab-content');

tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        tabs.forEach(t => t.classList.remove('active'));
        contents.forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        const tabId = tab.dataset.tab;
        document.getElementById(`${tabId}-tab`).classList.add('active');
    });
});

// ==================== ITEMS MANAGEMENT ====================
async function loadItems() {
    try {
        const response = await fetch(`${API_BASE}/items`);
        const data = await response.json();

        if (data.success) {
            const tbody = document.querySelector('#items-table tbody');
            tbody.innerHTML = '';

            data.items.forEach(item => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${item.id}</td>
                    <td>${item.name}</td>
                    <td>${formatNumber(item.price_per_kg)}</td>
                    <td>${formatDate(item.created_date)}</td>
                    <td>
                        <button class="btn btn-primary" onclick="updateItem(${item.id}, '${item.name}', ${item.price_per_kg})">
                            تعديل
                        </button>
                        <button class="btn btn-danger" style="background-color: #d32f2f; margin-right: 5px;" onclick="deleteItem(${item.id}, '${item.name}')">
                            حذف
                        </button>
                    </td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        showAlert('فشل تحميل الأصناف', 'danger');
        console.error(error);
    }
}

async function updateItem(itemId, currentName, currentPrice) {
    const newPrice = prompt(`أدخل السعر الجديد للصنف ${currentName} (الحالي: ${formatNumber(currentPrice)} ج.م):`, currentPrice);
    if (newPrice === null) return;

    try {
        const response = await fetch(`${API_BASE}/items/${itemId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ price_per_kg: parseFloat(newPrice) })
        });
        const data = await response.json();
        if (data.success) {
            showAlert('تم تحديث الصنف بنجاح!', 'success');
            loadItems();
        } else {
            showAlert(data.error || 'فشل تحديث الصنف', 'danger');
        }
    } catch (error) {
        showAlert('فشل تحديث الصنف', 'danger');
        console.error(error);
    }
}

async function deleteItem(itemId, itemName) {
    if (!confirm(`هل أنت متأكد من حذف "${itemName}"؟ لا يمكن التراجع عن هذا الإجراء.`)) return;

    try {
        const response = await fetch(`${API_BASE}/items/${itemId}`, { method: 'DELETE' });
        const data = await response.json();
        if (data.success) {
            showAlert('تم حذف الصنف بنجاح!', 'success');
            loadItems();
        } else {
            showAlert(data.error || 'فشل حذف الصنف', 'danger');
        }
    } catch (error) {
        showAlert('فشل حذف الصنف', 'danger');
        console.error(error);
    }
}

document.getElementById('add-item-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('item-name').value;
    const price_per_kg = document.getElementById('item-price').value;

    try {
        const response = await fetch(`${API_BASE}/items`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, price_per_kg })
        });
        const data = await response.json();
        if (data.success) {
            showAlert('تمت إضافة الصنف بنجاح!', 'success');
            e.target.reset();
            loadItems();
        } else {
            showAlert(data.error || 'فشل إضافة الصنف', 'danger');
        }
    } catch (error) {
        showAlert('فشل إضافة الصنف', 'danger');
        console.error(error);
    }
});

// ==================== CUSTOMERS MANAGEMENT ====================
async function loadCustomers() {
    try {
        const response = await fetch(`${API_BASE}/customers`);
        const data = await response.json();

        if (data.success) {
            const tbody = document.querySelector('#customers-table tbody');
            tbody.innerHTML = '';

            const insightsSelect = document.getElementById('insights-customer');
            insightsSelect.innerHTML = '<option value="">-- اختر عميل --</option>';

            data.customers.forEach(customer => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${customer.id}</td>
                    <td>${customer.name}</td>
                    <td>${customer.contact_info || 'غير متوفر'}</td>
                    <td>${formatNumber(customer.balance)}</td>
                    <td>
                        <button class="btn btn-accent" onclick="updateBalance(${customer.id}, ${customer.balance})">
                            تعديل الرصيد
                        </button>
                        <button class="btn btn-success" onclick="recordPayment(${customer.id}, '${customer.name}', ${customer.balance})">
                            دفع
                        </button>
                        <button class="btn btn-danger" onclick="deleteCustomer(${customer.id}, '${customer.name}')">
                            حذف
                        </button>
                    </td>
                `;
                tbody.appendChild(row);

                const option = document.createElement('option');
                option.value = customer.id;
                option.textContent = customer.name;
                insightsSelect.appendChild(option);
            });
        }
    } catch (error) {
        showAlert('فشل تحميل العملاء', 'danger');
        console.error(error);
    }
}

document.getElementById('add-customer-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('customer-name').value;
    const contact_info = document.getElementById('customer-contact').value;
    const balance = document.getElementById('customer-balance').value;

    try {
        const response = await fetch(`${API_BASE}/customers`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, contact_info, balance })
        });
        const data = await response.json();
        if (data.success) {
            showAlert('تمت إضافة العميل بنجاح!', 'success');
            e.target.reset();
            loadCustomers();
        } else {
            showAlert(data.error || 'فشل إضافة العميل', 'danger');
        }
    } catch (error) {
        showAlert('فشل إضافة العميل', 'danger');
        console.error(error);
    }
});

async function updateBalance(customerId, currentBalance) {
    const newBalance = prompt(`أدخل الرصيد الجديد للعميل (الحالي: ${formatNumber(currentBalance)} ج.م):`, currentBalance);
    if (newBalance === null) return;

    try {
        const response = await fetch(`${API_BASE}/customers/${customerId}/balance`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ balance: parseFloat(newBalance) })
        });
        const data = await response.json();
        if (data.success) {
            showAlert('تم تحديث الرصيد بنجاح!', 'success');
            loadCustomers();
        } else {
            showAlert(data.error || 'فشل تحديث الرصيد', 'danger');
        }
    } catch (error) {
        showAlert('فشل تحديث الرصيد', 'danger');
        console.error(error);
    }
}

async function recordPayment(customerId, customerName, currentBalance) {
    const amount = prompt(`أدخل مبلغ الدفع من ${customerName} (الرصيد الحالي: ${formatNumber(currentBalance)} ج.م):`);
    if (amount === null) return;
    const notes = prompt("أدخل ملاحظات لهذا الدفع (اختياري):");

    try {
        const response = await fetch(`${API_BASE}/customers/${customerId}/payments`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ amount: parseFloat(amount), notes: notes || '' })
        });
        const data = await response.json();
        if (data.success) {
            showAlert(`تم تسجيل دفعة بقيمة ${formatNumber(amount)} ج.م بنجاح! الرصيد الجديد: ${formatNumber(data.new_balance)} ج.م`, 'success');
            loadCustomers();
        } else {
            showAlert(data.error || 'فشل تسجيل الدفعة', 'danger');
        }
    } catch (error) {
        showAlert('فشل تسجيل الدفعة', 'danger');
        console.error(error);
    }
}

// ==================== DELETE CUSTOMER ====================
async function deleteCustomer(customerId, customerName) {
    if (!confirm(`هل أنت متأكد من حذف العميل "${customerName}"؟ لا يمكن التراجع عن هذا الإجراء.`)) return;

    try {
        const response = await fetch(`${API_BASE}/customers/${customerId}`, { method: 'DELETE' });
        const data = await response.json();
        if (data.success) {
            showAlert('تم حذف العميل بنجاح!', 'success');
            loadCustomers();
        } else {
            showAlert(data.error || 'فشل حذف العميل', 'danger');
        }
    } catch (error) {
        showAlert('فشل حذف العميل', 'danger');
        console.error(error);
    }
}

// ==================== INSIGHTS ====================
// Store the current insights data for refreshing after delete
let currentInsightsCustomerId = null;

async function loadInsights(customerId) {
    if (!customerId) {
        document.getElementById('insights-display').classList.add('hidden');
        currentInsightsCustomerId = null;
        return;
    }

    currentInsightsCustomerId = customerId;

    try {
        const insightsResponse = await fetch(`${API_BASE}/customers/${customerId}/insights`);
        const insightsData = await insightsResponse.json();

        const paymentsResponse = await fetch(`${API_BASE}/customers/${customerId}/payments`);
        const paymentsData = await paymentsResponse.json();

        if (insightsData.success) {
            const insights = insightsData.insights;

            // Update stats
            document.getElementById('stat-orders').textContent = insights.total_orders;
            document.getElementById('stat-spent').textContent = `${formatNumber(insights.total_spent)} ج.م`;
            document.getElementById('stat-paid').textContent = `${formatNumber(insights.total_paid)} ج.م`;
            document.getElementById('stat-balance').textContent = `${formatNumber(insights.current_balance)} ج.م`;

            // Update recent invoices table
            const invoicesTbody = document.querySelector('#recent-invoices-table tbody');
            invoicesTbody.innerHTML = '';

            insights.recent_invoices.forEach(invoice => {
                const typeLabel = invoice.type === 'return' ? '<span class="badge badge-warning">مرتجع</span>' : '';

                // Main invoice row
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>INV-${String(invoice.id).padStart(5, '0')} ${typeLabel}</td>
                    <td>${formatDate(invoice.invoice_date)}</td>
                    <td>${formatNumber(invoice.previous_balance)}</td>
                    <td>${formatNumber(invoice.items_total)}</td>
                    <td>${formatNumber(invoice.payment_amount)}</td>
                    <td>${formatNumber(invoice.new_balance)}</td>
                    <td>
                        <button class="btn btn-sm btn-primary" onclick="toggleInvoiceItems(${invoice.id})" title="عرض الأصناف">
                            📋
                        </button>
                        <button class="btn btn-sm btn-accent" onclick="viewInvoicePdf(${invoice.id})" title="عرض PDF">
                            📄
                        </button>
                        <button class="btn btn-sm btn-danger" onclick="deleteInvoice(${invoice.id})" title="حذف الفاتورة">
                            🗑️
                        </button>
                    </td>
                `;
                invoicesTbody.appendChild(row);

                // Hidden items detail row
                const detailRow = document.createElement('tr');
                detailRow.id = `invoice-items-${invoice.id}`;
                detailRow.style.display = 'none';
                detailRow.classList.add('invoice-detail-row');

                let itemsHtml = `
                    <td colspan="7" style="padding: 0.5rem 1.5rem; background: var(--bg-card);">
                        <div style="border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden;">
                            <table style="width: 100%; margin: 0;">
                                <thead style="background: var(--bg-secondary);">
                                    <tr>
                                        <th style="font-size: 0.8rem; padding: 0.5rem 1rem;">اسم الصنف</th>
                                        <th style="font-size: 0.8rem; padding: 0.5rem 1rem;">الكمية (كيلو)</th>
                                        <th style="font-size: 0.8rem; padding: 0.5rem 1rem;">السعر/كيلو</th>
                                        <th style="font-size: 0.8rem; padding: 0.5rem 1rem;">الإجمالي</th>
                                    </tr>
                                </thead>
                                <tbody>
                `;

                if (invoice.items && invoice.items.length > 0) {
                    invoice.items.forEach(item => {
                        itemsHtml += `
                            <tr>
                                <td style="padding: 0.4rem 1rem; font-size: 0.9rem;">${item.item_name}</td>
                                <td style="padding: 0.4rem 1rem; font-size: 0.9rem;">${formatNumber(item.quantity_kg)}</td>
                                <td style="padding: 0.4rem 1rem; font-size: 0.9rem;">${formatNumber(item.price_per_kg)} ج.م</td>
                                <td style="padding: 0.4rem 1rem; font-size: 0.9rem;">${formatNumber(item.total_price)} ج.م</td>
                            </tr>
                        `;
                    });
                } else {
                    itemsHtml += `<tr><td colspan="4" style="text-align: center; padding: 0.5rem; color: var(--text-muted);">لا توجد أصناف</td></tr>`;
                }

                itemsHtml += `
                                </tbody>
                            </table>
                        </div>
                    </td>
                `;

                detailRow.innerHTML = itemsHtml;
                invoicesTbody.appendChild(detailRow);
            });

            // Update payment history table
            const paymentsTbody = document.querySelector('#payment-history-table tbody');
            paymentsTbody.innerHTML = '';

            if (paymentsData.success) {
                paymentsData.payments.forEach(payment => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${payment.id}</td>
                        <td>${formatDate(payment.transaction_date)}</td>
                        <td>${formatNumber(payment.amount)}</td>
                        <td>${payment.notes || '-'}</td>
                    `;
                    paymentsTbody.appendChild(row);
                });
            }

            document.getElementById('insights-display').classList.remove('hidden');
        }
    } catch (error) {
        showAlert('فشل تحميل التقارير', 'danger');
        console.error(error);
    }
}

document.getElementById('insights-customer').addEventListener('change', (e) => {
    loadInsights(e.target.value);
});

// Toggle invoice items detail row
function toggleInvoiceItems(invoiceId) {
    const detailRow = document.getElementById(`invoice-items-${invoiceId}`);
    if (detailRow) {
        detailRow.style.display = detailRow.style.display === 'none' ? 'table-row' : 'none';
    }
}

// ==================== INVOICE ACTIONS ====================
async function deleteInvoice(invoiceId) {
    if (!confirm('هل أنت متأكد من حذف هذه الفاتورة؟ سيتم التراجع عن تغييرات الرصيد!')) return;

    try {
        const response = await fetch(`${API_BASE}/invoices/${invoiceId}`, { method: 'DELETE' });
        const data = await response.json();
        if (data.success) {
            showAlert('تم حذف الفاتورة بنجاح!', 'success');
            // Refresh insights to update the four stat cards
            if (currentInsightsCustomerId) {
                loadInsights(currentInsightsCustomerId);
            }
            // Also refresh customer list to update balances
            loadCustomers();
        } else {
            showAlert(data.error || 'فشل حذف الفاتورة', 'danger');
        }
    } catch (error) {
        showAlert('فشل حذف الفاتورة', 'danger');
        console.error(error);
    }
}

function viewInvoicePdf(invoiceId) {
    window.open(`${API_BASE}/invoices/${invoiceId}/pdf`, '_blank');
}

// ==================== INITIALIZATION ====================
document.addEventListener('DOMContentLoaded', () => {
    loadItems();
    loadCustomers();
});

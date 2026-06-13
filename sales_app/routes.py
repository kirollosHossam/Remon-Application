from flask import Blueprint, request, jsonify, send_file
from models import db, Customer, Item, Invoice, InvoiceItem, PaymentTransaction
from pdf_generator import generate_invoice_pdf
from datetime import datetime
from sqlalchemy import func
from flask_login import login_required, current_user
import os

api = Blueprint('api', __name__)


# ============= ADMIN ROUTES =============
@api.route('/api/items', methods=['POST'])
@login_required
def add_item():
    """Add a new item"""
    try:
        data = request.json
        name = data['name'].strip()
        
        # Check for duplicate name (case insensitive)
        existing_item = Item.query.filter(func.lower(Item.name) == func.lower(name)).first()
        if existing_item:
            return jsonify({'success': False, 'error': f'Item "{name}" already exists'}), 400
            
        item = Item(
            name=name,
            price_per_kg=float(data['price_per_kg'])
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({'success': True, 'item': item.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/items', methods=['GET'])
def get_items():
    """Get all items"""
    items = Item.query.order_by(Item.name).all()
    return jsonify({'success': True, 'items': [item.to_dict() for item in items]})

@api.route('/api/items/<int:item_id>', methods=['PUT'])
@login_required
def update_item(item_id):
    """Update item details"""
    try:
        item = Item.query.get_or_404(item_id)
        data = request.json
        
        if 'name' in data:
            item.name = data['name']
        
        if 'price_per_kg' in data:
            item.price_per_kg = float(data['price_per_kg'])
            
        db.session.commit()
        return jsonify({'success': True, 'item': item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/items/<int:item_id>', methods=['DELETE'])
@login_required
def delete_item(item_id):
    """Delete an item if not used in any invoice"""
    try:
        item = Item.query.get_or_404(item_id)
        
        # Check if item is used in any invoice
        usage_count = InvoiceItem.query.filter_by(item_id=item_id).count()
        if usage_count > 0:
            return jsonify({
                'success': False, 
                'error': f'Cannot delete item. It is used in {usage_count} existing invoice(s).'
            }), 400
            
        db.session.delete(item)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Item deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers', methods=['POST'])
def add_customer():
    """Add a new customer"""
    try:
        data = request.json
        customer = Customer(
            name=data['name'],
            contact_info=data.get('contact_info', ''),
            balance=float(data.get('balance', 0))
        )
        db.session.add(customer)
        db.session.commit()
        return jsonify({'success': True, 'customer': customer.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers', methods=['GET'])
def get_customers():
    """Get all customers"""
    customers = Customer.query.order_by(Customer.name).all()
    return jsonify({'success': True, 'customers': [customer.to_dict() for customer in customers]})


@api.route('/api/customers/<int:customer_id>/balance', methods=['PUT'])
def update_customer_balance(customer_id):
    """Update customer balance"""
    try:
        customer = Customer.query.get_or_404(customer_id)
        data = request.json
        customer.balance = float(data['balance'])
        db.session.commit()
        return jsonify({'success': True, 'customer': customer.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers/<int:customer_id>', methods=['DELETE'])
@login_required
def delete_customer(customer_id):
    """Delete a customer if they have no invoices or payments"""
    try:
        customer = Customer.query.get_or_404(customer_id)
        
        # Check if customer has any invoices
        invoice_count = Invoice.query.filter_by(customer_id=customer_id).count()
        if invoice_count > 0:
            return jsonify({
                'success': False, 
                'error': f'لا يمكن حذف العميل. لديه {invoice_count} فاتورة/فواتير مسجلة.'
            }), 400
        
        # Check if customer has any payments
        payment_count = PaymentTransaction.query.filter_by(customer_id=customer_id).count()
        if payment_count > 0:
            return jsonify({
                'success': False, 
                'error': f'لا يمكن حذف العميل. لديه {payment_count} عملية دفع مسجلة.'
            }), 400
            
        db.session.delete(customer)
        db.session.commit()
        return jsonify({'success': True, 'message': 'تم حذف العميل بنجاح'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers/<int:customer_id>/insights', methods=['GET'])
def get_customer_insights(customer_id):
    """Get customer order insights"""
    try:
        customer = Customer.query.get_or_404(customer_id)
        invoices = Invoice.query.filter_by(customer_id=customer_id).order_by(Invoice.invoice_date.desc()).all()
        
        # Calculate insights
        total_orders = len(invoices)
        total_spent = sum(inv.items_total for inv in invoices)
        total_paid = sum(inv.payment_amount for inv in invoices)
        current_balance = customer.balance
        
        # Recent invoices
        recent_invoices = [inv.to_dict() for inv in invoices[:10]]
        
        insights = {
            'customer': customer.to_dict(),
            'total_orders': total_orders,
            'total_spent': total_spent,
            'total_paid': total_paid,
            'current_balance': current_balance,
            'recent_invoices': recent_invoices
        }
        
        return jsonify({'success': True, 'insights': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers/<int:customer_id>/payments', methods=['POST'])
@login_required
def record_payment(customer_id):
    """Record a payment for a customer"""
    try:
        customer = Customer.query.get_or_404(customer_id)
        data = request.json
        amount = float(data['amount'])
        notes = data.get('notes', '')
        
        # Create payment transaction
        payment = PaymentTransaction(
            customer_id=customer_id,
            amount=amount,
            notes=notes
        )
        
        # Update customer balance (subtract payment)
        customer.balance -= amount
        
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'payment': payment.to_dict(),
            'new_balance': customer.balance
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/customers/<int:customer_id>/payments', methods=['GET'])
def get_customer_payments(customer_id):
    """Get payment history for a customer"""
    try:
        payments = PaymentTransaction.query.filter_by(customer_id=customer_id)\
            .order_by(PaymentTransaction.transaction_date.desc()).all()
        return jsonify({
            'success': True, 
            'payments': [p.to_dict() for p in payments]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


# ============= USER ROUTES =============

@api.route('/api/invoices', methods=['POST'])
@login_required
def create_invoice():
    """Create a new invoice and update customer balance"""
    try:
        data = request.json
        customer = Customer.query.get_or_404(data['customer_id'])
        
        # 1. Fetch items and calculate totals first
        cart_items = []
        items_total = 0.0
        
        for item_data in data['items']:
            item = Item.query.get_or_404(item_data['item_id'])
            qty = float(item_data['quantity_kg'])
            line_total = qty * item.price_per_kg
            items_total += line_total
            
            cart_items.append({
                'item': item,
                'qty': qty,
                'price_per_kg': item.price_per_kg,
                'total': line_total
            })

        payment_amount = float(data.get('payment_amount', 0.0))
        previous_balance = customer.balance
        
        # Determine new balance based on invoice type
        invoice_type = data.get('type', 'sale')
        
        if invoice_type == 'return':
            new_balance = previous_balance - items_total
        else:
            new_balance = previous_balance + items_total - payment_amount
        
        # Create invoice record
        invoice = Invoice(
            customer_id=customer.id,
            previous_balance=previous_balance,
            items_total=items_total,
            payment_amount=payment_amount,
            new_balance=new_balance,
            invoice_type=invoice_type
        )
        db.session.add(invoice)
        db.session.flush()  # Get ID
        
        # Add items to DB and prepare data for PDF
        invoice_items_data = []
        
        for cart_item in cart_items:
            invoice_item = InvoiceItem(
                invoice_id=invoice.id,
                item_id=cart_item['item'].id,
                quantity_kg=cart_item['qty'],
                price_per_kg=cart_item['price_per_kg'],
                total_price=cart_item['total']
            )
            db.session.add(invoice_item)
            
            invoice_items_data.append({
                'item_name': cart_item['item'].name,
                'quantity_kg': cart_item['qty'],
                'price_per_kg': cart_item['price_per_kg'],
                'total_price': cart_item['total']
            })
            
        # Update customer balance
        customer.balance = new_balance
        
        # Generate and Save PDF
        invoice_data_for_pdf = {
            'invoice_id': invoice.id,
            'customer_name': customer.name,
            'customer_contact': customer.contact_info,
            'invoice_date': invoice.invoice_date.isoformat(),
            'previous_balance': previous_balance,
            'items': invoice_items_data,
            'items_total': items_total,
            'payment_amount': payment_amount,
            'new_balance': new_balance,
            'type': invoice_type
        }
        
        pdf_buffer = generate_invoice_pdf(invoice_data_for_pdf)
        
        # Save to disk
        filename = f"invoice_{invoice.id}.pdf"
        save_dir = os.path.join(api.root_path, 'static', 'invoices')
        os.makedirs(save_dir, exist_ok=True)
        file_path = os.path.join(save_dir, filename)
        
        with open(file_path, 'wb') as f:
            f.write(pdf_buffer.getvalue())
            
        invoice.pdf_path = f"invoices/{filename}"
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'invoice': invoice.to_dict(),
            'pdf_url': f"/static/invoices/{filename}" 
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/invoices/<int:invoice_id>', methods=['GET'])
def get_invoice(invoice_id):
    """Get invoice details"""
    try:
        invoice = Invoice.query.get_or_404(invoice_id)
        return jsonify({'success': True, 'invoice': invoice.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/invoices/<int:invoice_id>', methods=['DELETE'])
@login_required
def delete_invoice(invoice_id):
    """Delete invoice and revert balance changes"""
    try:
        invoice = Invoice.query.get_or_404(invoice_id)
        customer = Customer.query.get(invoice.customer_id)
        
        # Revert balance
        if invoice.invoice_type == 'return':
            customer.balance += invoice.items_total
        else:
            customer.balance -= invoice.items_total
            customer.balance += invoice.payment_amount
            
        # Remove PDF file
        if invoice.pdf_path:
            full_path = os.path.join(api.root_path, 'static', invoice.pdf_path)
            if os.path.exists(full_path):
                try:
                    os.remove(full_path)
                except:
                    pass 
                    
        db.session.delete(invoice)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Invoice deleted and balance reverted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400


@api.route('/api/invoices/<int:invoice_id>/pdf', methods=['GET'])
def download_invoice_pdf(invoice_id):
    """Download invoice as PDF"""
    try:
        invoice = Invoice.query.get_or_404(invoice_id)
        
        # Use saved PDF if available
        if invoice.pdf_path:
            full_path = os.path.join(api.root_path, 'static', invoice.pdf_path)
            if os.path.exists(full_path):
                return send_file(
                    full_path,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name=f'invoice_{invoice.id}.pdf'
                )
        
        # Fallback: Regenerate (though we should save it on creation now)
        customer = invoice.customer
        invoice_data = {
            'invoice_id': invoice.id,
            'customer_name': customer.name,
            'customer_contact': customer.contact_info,
            'invoice_date': invoice.invoice_date.isoformat(),
            'previous_balance': invoice.previous_balance,
            'items': [item.to_dict() for item in invoice.invoice_items],
            'items_total': invoice.items_total,
            'payment_amount': invoice.payment_amount,
            'new_balance': invoice.new_balance,
            'type': invoice.invoice_type
        }
        
        pdf_buffer = generate_invoice_pdf(invoice_data)
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'invoice_{invoice.id}.pdf'
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Customer(db.Model):
    """Customer model with balance tracking"""
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    contact_info = db.Column(db.String(200))
    balance = db.Column(db.Float, default=0.0)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    invoices = db.relationship('Invoice', backref='customer', lazy=True)
    payments = db.relationship('PaymentTransaction', backref='customer', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'contact_info': self.contact_info,
            'balance': self.balance,
            'created_date': self.created_date.isoformat()
        }


class PaymentTransaction(db.Model):
    """Payment transaction model"""
    __tablename__ = 'payment_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.String(500))
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'customer_name': self.customer.name,
            'amount': self.amount,
            'transaction_date': self.transaction_date.isoformat(),
            'notes': self.notes,
            'created_date': self.created_date.isoformat()
        }


class Item(db.Model):
    """Item model for inventory"""
    __tablename__ = 'items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price_per_kg': self.price_per_kg,
            'created_date': self.created_date.isoformat()
        }


class Invoice(db.Model):
    """Invoice model with payment tracking"""
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    invoice_date = db.Column(db.DateTime, default=datetime.utcnow)
    previous_balance = db.Column(db.Float, default=0.0)
    items_total = db.Column(db.Float, default=0.0)
    payment_amount = db.Column(db.Float, default=0.0)
    new_balance = db.Column(db.Float, default=0.0)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # New columns for Phase 2
    invoice_type = db.Column(db.String(20), default='sale')  # 'sale' or 'return'
    pdf_path = db.Column(db.String(255), nullable=True)
    
    # Relationship
    invoice_items = db.relationship('InvoiceItem', backref='invoice', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'customer_name': self.customer.name,
            'invoice_date': self.invoice_date.isoformat(),
            'previous_balance': self.previous_balance,
            'items_total': self.items_total,
            'payment_amount': self.payment_amount,
            'new_balance': self.new_balance,
            'created_date': self.created_date.isoformat(),
            'type': self.invoice_type,
            'pdf_path': self.pdf_path,
            'items': [item.to_dict() for item in self.invoice_items]
        }


class InvoiceItem(db.Model):
    """Individual items in an invoice"""
    __tablename__ = 'invoice_items'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    
    # Relationship
    item = db.relationship('Item', backref='invoice_items')
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_name': self.item.name,
            'quantity_kg': self.quantity_kg,
            'price_per_kg': self.price_per_kg,
            'total_price': self.total_price
        }

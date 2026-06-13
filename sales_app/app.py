from flask import Flask, render_template, request, redirect, url_for, flash
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from models import db
from routes import api
import os


def create_app():
    """Application factory"""
    app = Flask(__name__)
    CORS(app)
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sales.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    
    # Initialize database
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    
    # Register blueprints
    app.register_blueprint(api)
    
    # User Model for Flask-Login
    class User(UserMixin):
        def __init__(self, id):
            self.id = id
            
    # Hardcoded admin user
    ADMIN_USER = User(id=1)
    
    @login_manager.user_loader
    def load_user(user_id):
        if int(user_id) == 1:
            return ADMIN_USER
        return None
    
    # Routes for serving HTML pages
    @app.route('/')
    def index():
        return render_template('invoice.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        from flask import request, redirect, url_for, flash
        from flask_login import login_user
        
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            # Simple hardcoded check
            if username == 'admin' and password == 'admin':
                login_user(ADMIN_USER)
                next_page = request.args.get('next')
                return redirect(next_page or url_for('admin'))
            else:
                flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'danger')
        
        return render_template('login.html')
        
    @app.route('/logout')
    @login_required
    def logout():
        from flask_login import logout_user
        from flask import redirect, url_for
        logout_user()
        return redirect(url_for('login'))
    
    @app.route('/admin')
    @login_required
    def admin():
        return render_template('admin.html')
    
    @app.route('/invoice')
    def invoice():
        return render_template('invoice.html')
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*50)
    print("Sales Application is running!")
    print("="*50)
    print("\nAccess the application at:")
    print("   - Invoice Page: http://localhost:5000/")
    print("   - Admin Panel:  http://localhost:5000/admin")
    print("\n" + "="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)

import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, current_user
from models import db, User, Farmer, Product

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_key_123_farm_to_home')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.shop import shop_bp
    from routes.farmer import farmer_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(farmer_bp, url_prefix='/farmer')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    with app.app_context():
        db.create_all()
        # Seed initial admin if not exists
        if not User.query.filter_by(email='admin@farmtohome.com').first():
            from werkzeug.security import generate_password_hash
            admin = User(
                name='Admin System',
                email='admin@farmtohome.com',
                phone='0000000000',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()

    return app

app = create_app()

if __name__ == '__main__':
    # Ensure upload directories exist
    os.makedirs(os.path.join('static', 'uploads', 'products'), exist_ok=True)
    os.makedirs(os.path.join('static', 'uploads', 'id_proofs'), exist_ok=True)
    app.run(debug=True)

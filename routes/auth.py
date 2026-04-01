from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Farmer
import os
from werkzeug.utils import secure_filename

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier') # email or phone
        password = request.form.get('password')
        
        user = User.query.filter((User.email == identifier) | (User.phone == identifier)).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user.role == 'farmer':
                return redirect(url_for('farmer.dashboard'))
            return redirect(url_for('shop.home'))
        else:
            flash('Login failed. Check your email/phone and password.', 'danger')
            
    return render_template('pages/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # This page handles both Customer and Farmer registration toggles
    if request.method == 'POST':
        role = request.form.get('role')
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        address = request.form.get('address')
        
        # Check if user exists
        if User.query.filter((User.email == email) | (User.phone == phone)).first():
            flash('Email or Phone already registered.', 'warning')
            return redirect(url_for('auth.register'))
            
        new_user = User(
            name=name,
            email=email,
            phone=phone,
            password_hash=generate_password_hash(password),
            role=role,
            address=address
        )
        
        db.session.add(new_user)
        db.session.flush() # Get user id
        
        if role == 'farmer':
            farm_name = request.form.get('farm_name')
            farm_location = request.form.get('farm_location')
            product_type = request.form.get('product_type')
            
            # ID Proof handling
            id_proof = request.files.get('id_proof')
            id_proof_path = None
            if id_proof:
                filename = secure_filename(f"{new_user.id}_proof_{id_proof.filename}")
                id_proof_path = os.path.join('uploads', 'id_proofs', filename)
                full_path = os.path.join(current_app.static_folder, id_proof_path)
                id_proof.save(full_path)
                
            new_farmer = Farmer(
                user_id=new_user.id,
                farm_name=farm_name,
                farm_location=farm_location,
                product_type=product_type,
                id_proof_path=id_proof_path,
                is_approved=False # Admin must approve
            )
            db.session.add(new_farmer)
            
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('pages/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('shop.home'))

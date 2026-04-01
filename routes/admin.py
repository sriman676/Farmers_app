from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, Farmer, Order, Product

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        flash('Admin access required.', 'danger')
        return redirect(url_for('shop.home'))
        
    total_users = User.query.count()
    pending_farmers = Farmer.query.filter_by(is_approved=False).all()
    approved_farmers = Farmer.query.filter_by(is_approved=True).all()
    total_orders = Order.query.count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    
    # Efficient revenue calculation
    from sqlalchemy import func
    revenue = db.session.query(func.sum(Order.total_price)).scalar() or 0.0

@admin_bp.route('/approve_farmer/<int:farmer_id>')
@login_required
def approve_farmer(farmer_id):
    if current_user.role != 'admin':
        return redirect(url_for('shop.home'))
        
    farmer = Farmer.query.get_or_404(farmer_id)
    farmer.is_approved = True
    db.session.commit()
    flash(f'Farmer {farmer.farm_name} approved!', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        return redirect(url_for('shop.home'))
        
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete admin user.', 'danger')
        return redirect(url_for('admin.dashboard'))
        
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

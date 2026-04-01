from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models import db, Product, Farmer, Order, OrderItem
import os
from werkzeug.utils import secure_filename
from datetime import datetime

farmer_bp = Blueprint('farmer', __name__)

@farmer_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'farmer':
        flash('Only farmers can access this dashboard.', 'danger')
        return redirect(url_for('shop.home'))
        
    farmer = Farmer.query.filter_by(user_id=current_user.id).first()
    if not farmer:
        flash('Farmer profile not found.', 'danger')
        return redirect(url_for('shop.home'))
        
    if not farmer.is_approved:
        return render_template('pages/farmer_not_approved.html')
        
    products = Product.query.filter_by(farmer_id=farmer.id).all()
    # Get orders for this farmer's products
    order_items = OrderItem.query.join(Product).filter(Product.farmer_id == farmer.id).all()
    
    total_earnings = sum(item.quantity * item.price_at_order for item in order_items)
    total_orders = len(set(item.order_id for item in order_items))
    
    return render_template('pages/farmer_dashboard.html', 
                            products=products, 
                            earnings=total_earnings, 
                            total_orders=total_orders,
                            farmer=farmer)

@farmer_bp.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    if current_user.role != 'farmer':
        return redirect(url_for('shop.home'))
        
    farmer = Farmer.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price', type=float)
        quantity = request.form.get('quantity', type=float)
        category = request.form.get('category')
        
        image = request.files.get('image')
        image_path = None
        if image:
            filename = secure_filename(f"product_{datetime.now().timestamp()}_{image.filename}")
            image_path = os.path.join('uploads', 'products', filename)
            full_path = os.path.join(current_app.static_folder, image_path)
            image.save(full_path)
            
        new_product = Product(
            farmer_id=farmer.id,
            name=name,
            description=description,
            price_per_kg=price,
            quantity_available=quantity,
            image_path=image_path,
            category=category
        )
        db.session.add(new_product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('farmer.dashboard'))
        
    return render_template('pages/add_product.html')

@farmer_bp.route('/update_order_status/<int:order_id>', methods=['POST'])
@login_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    status = request.form.get('status')
    order.status = status
    db.session.commit()
    flash('Order status updated!', 'success')
    return redirect(url_for('farmer.dashboard'))

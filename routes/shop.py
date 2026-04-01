from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user, login_required
from models import db, Product, CartItem, Order, OrderItem, Review, Farmer
from datetime import datetime

shop_bp = Blueprint('shop', __name__)

@shop_bp.route('/')
def home():
    featured_products = Product.query.limit(4).all()
    seasonal_products = Product.query.order_by(Product.harvest_date.desc()).limit(4).all()
    return render_template('pages/home.html', featured=featured_products, seasonal=seasonal_products)

@shop_bp.route('/products')
def products():
    category = request.args.get('category')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    location = request.args.get('location')
    
    query = Product.query
    if category:
        query = query.filter(Product.category == category)
    if min_price:
        query = query.filter(Product.price_per_kg >= min_price)
    if max_price:
        query = query.filter(Product.price_per_kg <= max_price)
    if location:
        query = query.join(Farmer).filter(Farmer.farm_location.like(f"%{location}%"))
        
    products_list = query.all()
    return render_template('pages/products.html', products=products_list)

@shop_bp.route('/product/<int:product_id>')
def product_details(product_id):
    product = Product.query.get_or_404(product_id)
    reviews = Review.query.filter_by(product_id=product_id).all()
    return render_template('pages/product_details.html', product=product, reviews=reviews)

@shop_bp.route('/cart')
@login_required
def cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price_per_kg * item.quantity for item in items)
    return render_template('pages/cart.html', items=items, total=total)

@shop_bp.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    quantity = request.form.get('quantity', type=float, default=1.0)
    existing_item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if existing_item:
        existing_item.quantity += quantity
    else:
        new_item = CartItem(user_id=current_user.id, product_id=product_id, quantity=quantity)
        db.session.add(new_item)
    
    db.session.commit()
    flash('Product added to cart!', 'success')
    return redirect(url_for('shop.cart'))

@shop_bp.route('/remove_from_cart/<int:item_id>')
@login_required
def remove_from_cart(item_id):
    item = CartItem.query.get_or_404(item_id)
    if item.user_id == current_user.id:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for('shop.cart'))

@shop_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price_per_kg * item.quantity for item in items)
    
    if not items:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('shop.products'))

    if request.method == 'POST':
        address = request.form.get('address')
        payment_method = request.form.get('payment_method')
        
        new_order = Order(
            user_id=current_user.id,
            total_price=total,
            status='Order Placed',
            payment_method=payment_method,
            delivery_address=address
        )
        db.session.add(new_order)
        db.session.flush()
        
        for item in items:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_order=item.product.price_per_kg
            )
            # Update product quantity
            item.product.quantity_available -= item.quantity
            db.session.add(order_item)
            db.session.delete(item)
            
        db.session.commit()
        flash('Order placed successfully!', 'success')
        return redirect(url_for('shop.order_tracking', order_id=new_order.id))
        
    return render_template('pages/checkout.html', total=total, items=items)

@shop_bp.route('/order_tracking/<int:order_id>')
@login_required
def order_tracking(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('shop.home'))
    return render_template('pages/order_tracking.html', order=order)

@shop_bp.route('/submit_review/<int:product_id>', methods=['POST'])
@login_required
def submit_review(product_id):
    rating = request.form.get('rating', type=int)
    comment = request.form.get('comment')
    
    new_review = Review(
        user_id=current_user.id,
        product_id=product_id,
        rating=rating,
        comment=comment
    )
    db.session.add(new_review)
    db.session.commit()
    flash('Review submitted!', 'success')
    return redirect(url_for('shop.product_details', product_id=product_id))

@shop_bp.route('/contact')
def contact():
    return render_template('pages/contact.html')

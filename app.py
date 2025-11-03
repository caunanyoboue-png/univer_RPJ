from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'votre_cle_secrete_a_changer'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/univers_rpj'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'

# Modèles de base de données
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='client')
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    orders = db.relationship('Order', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    prix = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    image = db.Column(db.String(255))
    categorie_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    reviews = db.relationship('Review', backref='product', lazy=True)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date_commande = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Float, nullable=False)
    statut = db.Column(db.String(50), default='en_attente')
    adresse_livraison = db.Column(db.Text)
    order_items = db.relationship('OrderItem', backref='order', lazy=True)
    payment = db.relationship('Payment', backref='order', uselist=False)

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantite = db.Column(db.Integer, nullable=False)
    prix_unitaire = db.Column(db.Float, nullable=False)

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    note = db.Column(db.Integer, nullable=False)
    commentaire = db.Column(db.Text)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    montant = db.Column(db.Float, nullable=False)
    mode_paiement = db.Column(db.String(50), nullable=False)
    statut = db.Column(db.String(50), default='en_attente')
    date_paiement = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Accès réservé aux administrateurs.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Routes publiques
@app.route('/')
def index():
    produits_phares = Product.query.limit(8).all()
    categories = Category.query.all()
    return render_template('index.html', produits=produits_phares, categories=categories)

@app.route('/catalogue')
def catalogue():
    categorie_id = request.args.get('categorie', type=int)
    tri = request.args.get('tri', 'recent')
    
    query = Product.query
    if categorie_id:
        query = query.filter_by(categorie_id=categorie_id)
    
    if tri == 'prix_asc':
        query = query.order_by(Product.prix.asc())
    elif tri == 'prix_desc':
        query = query.order_by(Product.prix.desc())
    else:
        query = query.order_by(Product.date_ajout.desc())
    
    produits = query.all()
    categories = Category.query.all()
    return render_template('catalogue.html', produits=produits, categories=categories)

@app.route('/produit/<int:id>')
def produit_detail(id):
    produit = Product.query.get_or_404(id)
    reviews = Review.query.filter_by(product_id=id).all()
    return render_template('produit.html', produit=produit, reviews=reviews)

@app.route('/panier')
def panier():
    panier = session.get('panier', {})
    items = []
    total = 0
    
    for product_id, quantite in panier.items():
        produit = Product.query.get(int(product_id))
        if produit:
            items.append({
                'produit': produit,
                'quantite': quantite,
                'sous_total': produit.prix * quantite
            })
            total += produit.prix * quantite
    
    return render_template('panier.html', items=items, total=total)

@app.route('/ajouter_panier/<int:product_id>', methods=['POST'])
def ajouter_panier(product_id):
    quantite = request.form.get('quantite', 1, type=int)
    panier = session.get('panier', {})
    
    if str(product_id) in panier:
        panier[str(product_id)] += quantite
    else:
        panier[str(product_id)] = quantite
    
    session['panier'] = panier
    flash('Produit ajouté au panier !', 'success')
    return redirect(url_for('panier'))

@app.route('/supprimer_panier/<int:product_id>')
def supprimer_panier(product_id):
    panier = session.get('panier', {})
    if str(product_id) in panier:
        del panier[str(product_id)]
        session['panier'] = panier
        flash('Produit retiré du panier.', 'info')
    return redirect(url_for('panier'))

@app.route('/inscription', methods=['GET', 'POST'])
def inscription():
    if request.method == 'POST':
        nom = request.form.get('nom')
        email = request.form.get('email')
        mot_de_passe = request.form.get('mot_de_passe')
        
        if User.query.filter_by(email=email).first():
            flash('Cet email est déjà utilisé.', 'danger')
            return redirect(url_for('inscription'))
        
        hashed_password = bcrypt.generate_password_hash(mot_de_passe).decode('utf-8')
        user = User(nom=nom, email=email, mot_de_passe=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('login'))
    
    return render_template('inscription.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        mot_de_passe = request.form.get('mot_de_passe')
        
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.mot_de_passe, mot_de_passe):
            login_user(user)
            flash('Connexion réussie !', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email ou mot de passe incorrect.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Déconnexion réussie.', 'info')
    return redirect(url_for('index'))

@app.route('/commander', methods=['GET', 'POST'])
@login_required
def commander():
    if request.method == 'POST':
        panier = session.get('panier', {})
        if not panier:
            flash('Votre panier est vide.', 'warning')
            return redirect(url_for('panier'))
        
        total = 0
        order = Order(user_id=current_user.id, adresse_livraison=request.form.get('adresse'))
        db.session.add(order)
        db.session.flush()
        
        for product_id, quantite in panier.items():
            produit = Product.query.get(int(product_id))
            if produit and produit.stock >= quantite:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=produit.id,
                    quantite=quantite,
                    prix_unitaire=produit.prix
                )
                db.session.add(order_item)
                produit.stock -= quantite
                total += produit.prix * quantite
        
        order.total = total
        
        payment = Payment(
            order_id=order.id,
            montant=total,
            mode_paiement=request.form.get('mode_paiement', 'carte')
        )
        db.session.add(payment)
        db.session.commit()
        
        session['panier'] = {}
        flash('Commande passée avec succès !', 'success')
        return redirect(url_for('mes_commandes'))
    
    return render_template('commander.html')

@app.route('/mes-commandes')
@login_required
def mes_commandes():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_commande.desc()).all()
    return render_template('mes_commandes.html', orders=orders)

# Routes administrateur
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    total_produits = Product.query.count()
    total_commandes = Order.query.count()
    total_clients = User.query.filter_by(role='client').count()
    commandes_recentes = Order.query.order_by(Order.date_commande.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_produits=total_produits,
                         total_commandes=total_commandes,
                         total_clients=total_clients,
                         commandes_recentes=commandes_recentes)

@app.route('/admin/produits')
@login_required
@admin_required
def admin_produits():
    produits = Product.query.all()
    return render_template('admin/produits.html', produits=produits)

@app.route('/admin/produit/ajouter', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_ajouter_produit():
    if request.method == 'POST':
        produit = Product(
            nom=request.form.get('nom'),
            description=request.form.get('description'),
            prix=float(request.form.get('prix')),
            stock=int(request.form.get('stock')),
            categorie_id=int(request.form.get('categorie_id')),
            image=request.form.get('image')
        )
        db.session.add(produit)
        db.session.commit()
        flash('Produit ajouté avec succès !', 'success')
        return redirect(url_for('admin_produits'))
    
    categories = Category.query.all()
    return render_template('admin/ajouter_produit.html', categories=categories)

# ✅ ROUTE MODIFIER PRODUIT - BIEN PLACÉE AVANT if __name__
@app.route('/admin/produit/modifier/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_modifier_produit(id):
    produit = Product.query.get_or_404(id)
    
    if request.method == 'POST':
        produit.nom = request.form.get('nom')
        produit.description = request.form.get('description')
        produit.prix = float(request.form.get('prix'))
        produit.stock = int(request.form.get('stock'))
        produit.categorie_id = int(request.form.get('categorie_id'))
        if request.form.get('image'):
            produit.image = request.form.get('image')
        
        db.session.commit()
        flash('Produit modifié avec succès !', 'success')
        return redirect(url_for('admin_produits'))
    
    categories = Category.query.all()
    return render_template('admin/modifier_produit.html', produit=produit, categories=categories)

# ✅ ROUTE SUPPRIMER PRODUIT - BIEN PLACÉE AVANT if __name__
@app.route('/admin/produit/supprimer/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_supprimer_produit(id):
    produit = Product.query.get_or_404(id)
    db.session.delete(produit)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/admin/commandes')
@login_required
@admin_required
def admin_commandes():
    orders = Order.query.order_by(Order.date_commande.desc()).all()
    return render_template('admin/commandes.html', orders=orders)

# ✅ CE BLOC DOIT ÊTRE À LA TOUTE FIN
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
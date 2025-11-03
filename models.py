"""
Modèles de données pour l'application L'univers RPJ
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Modèle utilisateur (clients et administrateurs)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='client')
    telephone = db.Column(db.String(20))
    adresse = db.Column(db.Text)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    actif = db.Column(db.Boolean, default=True)
    
    # Relations
    orders = db.relationship('Order', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def est_admin(self):
        return self.role == 'admin'

class Category(db.Model):
    """Modèle catégorie de produits"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    image = db.Column(db.String(255))
    actif = db.Column(db.Boolean, default=True)
    ordre = db.Column(db.Integer, default=0)
    
    # Relations
    products = db.relationship('Product', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.nom}>'
    
    def nombre_produits(self):
        return self.products.filter_by(actif=True).count()

class Product(db.Model):
    """Modèle produit"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)
    prix = db.Column(db.Float, nullable=False)
    prix_promo = db.Column(db.Float)
    stock = db.Column(db.Integer, default=0)
    image = db.Column(db.String(255))
    images_supplementaires = db.Column(db.Text)  # JSON list
    categorie_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    marque = db.Column(db.String(100))
    reference = db.Column(db.String(50), unique=True)
    poids = db.Column(db.Float)  # en kg
    dimensions = db.Column(db.String(100))  # LxlxH
    couleurs_disponibles = db.Column(db.Text)  # JSON list
    tailles_disponibles = db.Column(db.Text)  # JSON list
    en_vedette = db.Column(db.Boolean, default=False)
    actif = db.Column(db.Boolean, default=True)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    vues = db.Column(db.Integer, default=0)
    ventes = db.Column(db.Integer, default=0)
    
    # Relations
    order_items = db.relationship('OrderItem', backref='product', lazy='dynamic')
    reviews = db.relationship('Review', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Product {self.nom}>'
    
    def prix_final(self):
        """Retourne le prix promotionnel si disponible, sinon le prix normal"""
        return self.prix_promo if self.prix_promo else self.prix
    
    def est_en_stock(self):
        return self.stock > 0
    
    def note_moyenne(self):
        """Calcule la note moyenne des avis"""
        reviews = self.reviews.all()
        if not reviews:
            return 0
        return sum(r.note for r in reviews) / len(reviews)
    
    def nombre_avis(self):
        return self.reviews.count()

class Order(db.Model):
    """Modèle commande"""
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_commande = db.Column(db.String(50), unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date_commande = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    statut = db.Column(db.String(50), default='en_attente', index=True)
    # Statuts: en_attente, confirmee, en_preparation, expedie, livre, annulee
    
    # Informations de livraison
    nom_destinataire = db.Column(db.String(100))
    telephone_destinataire = db.Column(db.String(20))
    adresse_livraison = db.Column(db.Text)
    ville = db.Column(db.String(100))
    code_postal = db.Column(db.String(20))
    pays = db.Column(db.String(100), default='Côte d\'Ivoire')
    
    # Montants
    sous_total = db.Column(db.Float, nullable=False)
    frais_livraison = db.Column(db.Float, default=0)
    reduction = db.Column(db.Float, default=0)
    total = db.Column(db.Float, nullable=False)
    
    # Informations supplémentaires
    notes = db.Column(db.Text)
    numero_suivi = db.Column(db.String(100))
    date_expedition = db.Column(db.DateTime)
    date_livraison = db.Column(db.DateTime)
    
    # Relations
    order_items = db.relationship('OrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    payment = db.relationship('Payment', backref='order', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Order {self.numero_commande}>'
    
    def generer_numero_commande(self):
        """Génère un numéro de commande unique"""
        from datetime import datetime
        date_str = datetime.now().strftime('%Y%m%d')
        return f'CMD-{date_str}-{self.id:06d}'

class OrderItem(db.Model):
    """Modèle article de commande"""
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    nom_produit = db.Column(db.String(200))  # Sauvegarde du nom au moment de la commande
    quantite = db.Column(db.Integer, nullable=False)
    prix_unitaire = db.Column(db.Float, nullable=False)
    couleur = db.Column(db.String(50))
    taille = db.Column(db.String(50))
    
    def __repr__(self):
        return f'<OrderItem {self.nom_produit} x{self.quantite}>'
    
    def sous_total(self):
        return self.quantite * self.prix_unitaire

class Review(db.Model):
    """Modèle avis client"""
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    note = db.Column(db.Integer, nullable=False)  # 1 à 5
    titre = db.Column(db.String(200))
    commentaire = db.Column(db.Text)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    verifie = db.Column(db.Boolean, default=False)
    utile = db.Column(db.Integer, default=0)  # Nombre de "utile"
    
    # Contrainte unique: un utilisateur ne peut donner qu'un seul avis par produit
    __table_args__ = (
        db.UniqueConstraint('user_id', 'product_id', name='unique_user_product_review'),
    )
    
    def __repr__(self):
        return f'<Review by {self.user.nom} for {self.product.nom}>'

class Payment(db.Model):
    """Modèle paiement"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, unique=True)
    montant = db.Column(db.Float, nullable=False)
    mode_paiement = db.Column(db.String(50), nullable=False)
    # Modes: carte, paypal, mobile_money, especes, virement
    statut = db.Column(db.String(50), default='en_attente')
    # Statuts: en_attente, valide, refuse, rembourse
    
    # Informations de transaction
    transaction_id = db.Column(db.String(200), unique=True)
    numero_telephone = db.Column(db.String(20))  # Pour mobile money
    operateur = db.Column(db.String(50))  # Orange, MTN, Moov
    date_paiement = db.Column(db.DateTime, default=datetime.utcnow)
    date_validation = db.Column(db.DateTime)
    
    # Informations supplémentaires
    details = db.Column(db.Text)  # JSON avec détails spécifiques
    
    def __repr__(self):
        return f'<Payment {self.transaction_id}>'

class Wishlist(db.Model):
    """Modèle liste de souhaits"""
    __tablename__ = 'wishlist'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Contrainte unique
    __table_args__ = (
        db.UniqueConstraint('user_id', 'product_id', name='unique_user_product_wishlist'),
    )
    
    def __repr__(self):
        return f'<Wishlist user:{self.user_id} product:{self.product_id}>'

class Coupon(db.Model):
    """Modèle coupon de réduction"""
    __tablename__ = 'coupons'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(200))
    type_reduction = db.Column(db.String(20))  # pourcentage ou montant
    valeur = db.Column(db.Float, nullable=False)
    montant_minimum = db.Column(db.Float, default=0)
    date_debut = db.Column(db.DateTime, default=datetime.utcnow)
    date_fin = db.Column(db.DateTime)
    utilisations_max = db.Column(db.Integer)
    utilisations_actuelles = db.Column(db.Integer, default=0)
    actif = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Coupon {self.code}>'
    
    def est_valide(self):
        """Vérifie si le coupon est encore valide"""
        now = datetime.utcnow()
        if not self.actif:
            return False
        if self.date_fin and now > self.date_fin:
            return False
        if self.utilisations_max and self.utilisations_actuelles >= self.utilisations_max:
            return False
        return True
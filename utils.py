"""
Fonctions utilitaires pour l'application L'univers RPJ
"""

import os
import re
import secrets
from datetime import datetime
from werkzeug.utils import secure_filename
from PIL import Image
from flask import current_app

# Configuration upload d'images
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_IMAGE_SIZE = (1200, 1200)  # Taille maximale en pixels

def allowed_file(filename):
    """Vérifie si l'extension du fichier est autorisée"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_filename(filename):
    """Génère un nom de fichier unique"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    random_str = secrets.token_hex(4)
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'jpg'
    return f"{timestamp}_{random_str}.{ext}"

def save_image(file, folder='products'):
    """
    Sauvegarde une image uploadée avec redimensionnement
    
    Args:
        file: Fichier image de Flask request.files
        folder: Sous-dossier dans uploads/ où sauvegarder
    
    Returns:
        str: Chemin relatif de l'image sauvegardée
    """
    if not file or not allowed_file(file.filename):
        return None
    
    # Créer les dossiers si nécessaire
    upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(upload_folder, exist_ok=True)
    
    # Générer un nom unique
    filename = generate_unique_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    
    # Ouvrir et redimensionner l'image
    try:
        image = Image.open(file)
        
        # Convertir en RGB si nécessaire
        if image.mode in ('RGBA', 'LA', 'P'):
            image = image.convert('RGB')
        
        # Redimensionner en conservant le ratio
        image.thumbnail(MAX_IMAGE_SIZE, Image.Resampling.LANCZOS)
        
        # Sauvegarder avec optimisation
        image.save(filepath, optimize=True, quality=85)
        
        # Retourner le chemin relatif
        return f'uploads/{folder}/{filename}'
    
    except Exception as e:
        print(f"Erreur lors de la sauvegarde de l'image: {e}")
        return None

def delete_image(image_path):
    """Supprime une image du système de fichiers"""
    try:
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
            return True
    except Exception as e:
        print(f"Erreur lors de la suppression de l'image: {e}")
    return False

def format_price(price):
    """Formate un prix en FCFA"""
    return f"{price:,.0f}".replace(',', ' ') + ' FCFA'

def validate_email(email):
    """Valide le format d'un email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Valide le format d'un numéro de téléphone ivoirien"""
    # Format accepté: +225 XX XX XX XX XX ou 07/05/01 XX XX XX XX
    pattern = r'^(\+225|0)[0-9]{10}$'
    cleaned = phone.replace(' ', '').replace('-', '')
    return re.match(pattern, cleaned) is not None

def sanitize_filename(filename):
    """Nettoie un nom de fichier"""
    filename = secure_filename(filename)
    # Remplacer les espaces par des underscores
    filename = filename.replace(' ', '_')
    # Supprimer les caractères spéciaux
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    return filename

def calculate_discount(prix_original, prix_promo):
    """Calcule le pourcentage de réduction"""
    if not prix_promo or prix_promo >= prix_original:
        return 0
    return int(((prix_original - prix_promo) / prix_original) * 100)

def paginate_query(query, page, per_page=20):
    """
    Pagine une requête SQLAlchemy
    
    Args:
        query: Requête SQLAlchemy
        page: Numéro de page (commence à 1)
        per_page: Nombre d'éléments par page
    
    Returns:
        dict: items, total, pages, current_page, has_next, has_prev
    """
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        'items': pagination.items,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev,
        'next_page': pagination.next_num,
        'prev_page': pagination.prev_num
    }

def generate_order_number():
    """Génère un numéro de commande unique"""
    date_str = datetime.now().strftime('%Y%m%d')
    random_str = secrets.token_hex(3).upper()
    return f'CMD-{date_str}-{random_str}'

def generate_reference():
    """Génère une référence produit unique"""
    return f'REF-{secrets.token_hex(4).upper()}'

def send_email(to, subject, body):
    """
    Envoie un email (à implémenter avec Flask-Mail)
    
    Args:
        to: Adresse email destinataire
        subject: Sujet de l'email
        body: Corps de l'email (HTML)
    """
    # TODO: Implémenter avec Flask-Mail
    print(f"Email envoyé à {to}: {subject}")
    pass

def send_sms(phone, message):
    """
    Envoie un SMS (à implémenter avec une API SMS)
    
    Args:
        phone: Numéro de téléphone
        message: Message à envoyer
    """
    # TODO: Implémenter avec une API SMS (ex: Twilio, AfricasTalking)
    print(f"SMS envoyé à {phone}: {message}")
    pass

def format_date(date, format='%d/%m/%Y'):
    """Formate une date"""
    if isinstance(date, datetime):
        return date.strftime(format)
    return ''

def time_ago(date):
    """Retourne une représentation relative du temps"""
    if not isinstance(date, datetime):
        return ''
    
    now = datetime.utcnow()
    diff = now - date
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "À l'instant"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"Il y a {minutes} minute{'s' if minutes > 1 else ''}"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"Il y a {hours} heure{'s' if hours > 1 else ''}"
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f"Il y a {days} jour{'s' if days > 1 else ''}"
    else:
        return format_date(date)

def slugify(text):
    """Convertit un texte en slug URL-friendly"""
    # Convertir en minuscules
    text = text.lower()
    # Remplacer les espaces et caractères spéciaux
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

def get_client_ip(request):
    """Récupère l'adresse IP du client"""
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0]
    return request.environ.get('REMOTE_ADDR')

def calculate_shipping_cost(ville, poids=1):
    """
    Calcule les frais de livraison
    
    Args:
        ville: Ville de livraison
        poids: Poids total en kg
    
    Returns:
        float: Frais de livraison en FCFA
    """
    # Tarifs de base (à adapter selon vos besoins)
    tarifs = {
        'Abidjan': 1000,
        'Yamoussoukro': 2000,
        'Bouaké': 2500,
        'San-Pédro': 3000,
        'Daloa': 3000,
        'Korhogo': 3500,
        'Man': 3500,
    }
    
    # Tarif de base
    frais_base = tarifs.get(ville, 2000)
    
    # Ajouter un coût supplémentaire pour le poids
    if poids > 5:
        frais_base += (poids - 5) * 500
    
    return frais_base

def generate_invoice_pdf(order):
    """
    Génère une facture PDF pour une commande
    
    Args:
        order: Objet Order
    
    Returns:
        str: Chemin vers le fichier PDF généré
    """
    # TODO: Implémenter avec ReportLab ou WeasyPrint
    print(f"Génération de la facture pour la commande {order.numero_commande}")
    pass

def backup_database():
    """Effectue une sauvegarde de la base de données"""
    # TODO: Implémenter la sauvegarde MySQL
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'backup_{timestamp}.sql'
    print(f"Sauvegarde de la base de données: {backup_file}")
    pass

class FlashMessages:
    """Classe helper pour les messages flash"""
    
    @staticmethod
    def success(message):
        from flask import flash
        flash(message, 'success')
    
    @staticmethod
    def error(message):
        from flask import flash
        flash(message, 'danger')
    
    @staticmethod
    def warning(message):
        from flask import flash
        flash(message, 'warning')
    
    @staticmethod
    def info(message):
        from flask import flash
        flash(message, 'info')
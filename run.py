"""
Point d'entrée de l'application L'univers RPJ
Lance l'application Flask en mode développement ou production
"""

import os
from app import create_app
from models import db

# Créer l'application
app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    """
    Définit les variables disponibles dans le shell Flask
    Usage: flask shell
    """
    from models import User, Product, Category, Order, OrderItem, Review, Payment
    return {
        'db': db,
        'User': User,
        'Product': Product,
        'Category': Category,
        'Order': Order,
        'OrderItem': OrderItem,
        'Review': Review,
        'Payment': Payment
    }

@app.cli.command()
def init_db():
    """
    Initialise la base de données
    Usage: flask init-db
    """
    db.create_all()
    print('✅ Base de données initialisée')

@app.cli.command()
def seed_db():
    """
    Remplit la base de données avec des données de test
    Usage: flask seed-db
    """
    from init_db import init_database
    init_database()
    print('✅ Données de test ajoutées')

@app.cli.command()
def create_admin():
    """
    Crée un compte administrateur
    Usage: flask create-admin
    """
    from models import User
    from flask_bcrypt import Bcrypt
    
    bcrypt = Bcrypt(app)
    
    email = input('Email admin: ')
    nom = input('Nom: ')
    password = input('Mot de passe: ')
    
    admin = User(
        nom=nom,
        email=email,
        mot_de_passe=bcrypt.generate_password_hash(password).decode('utf-8'),
        role='admin'
    )
    
    db.session.add(admin)
    db.session.commit()
    
    print(f'✅ Administrateur créé: {email}')

@app.cli.command()
def routes():
    """
    Affiche toutes les routes de l'application
    Usage: flask routes
    """
    import urllib
    output = []
    for rule in app.url_map.iter_rules():
        methods = ','.join(sorted(rule.methods))
        line = urllib.parse.unquote(f"{rule.endpoint:30s} {methods:20s} {rule}")
        output.append(line)
    
    for line in sorted(output):
        print(line)

if __name__ == '__main__':
    # Configuration pour le développement
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
@app.route('/admin/produit/modifier/<int:id>', methods=['GET', 'POST'])
def admin_modifier_produit(id):
    produit = Produit.query.get_or_404(id)

    if request.method == 'POST':
        produit.nom = request.form['nom']
        produit.prix = request.form['prix']
        produit.description = request.form['description']
        db.session.commit()
        flash('Produit modifié avec succès !', 'success')
        return redirect(url_for('admin_produits'))

    return render_template('admin/modifier_produit.html', produit=produit)

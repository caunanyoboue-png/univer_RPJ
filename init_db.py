"""
Script d'initialisation de la base de données
Crée les tables et insère des données de test
"""

from app import app, db, User, Category, Product, bcrypt
from datetime import datetime

def init_database():
    """Initialise la base de données avec des données de test"""
    with app.app_context():
        # Supprime et recrée toutes les tables
        print("Suppression des anciennes tables...")
        db.drop_all()
        
        print("Création des nouvelles tables...")
        db.create_all()
        
        # Création d'un utilisateur admin
        print("Création de l'utilisateur admin...")
        admin = User(
            nom='Administrateur',
            email='admin@univers-rpj.com',
            mot_de_passe=bcrypt.generate_password_hash('admin123').decode('utf-8'),
            role='admin'
        )
        db.session.add(admin)
        
        # Création d'un utilisateur client de test
        print("Création d'un client de test...")
        client = User(
            nom='Jean Kouassi',
            email='jean@example.com',
            mot_de_passe=bcrypt.generate_password_hash('password123').decode('utf-8'),
            role='client'
        )
        db.session.add(client)
        
        # Création des catégories
        print("Création des catégories...")
        categories_data = [
            {'nom': 'Vêtements Homme'},
            {'nom': 'Vêtements Femme'},
            {'nom': 'Smartphones'},
            {'nom': 'Ordinateurs'},
            {'nom': 'Accessoires Électroniques'},
            {'nom': 'Chaussures'}
        ]
        
        categories = []
        for cat_data in categories_data:
            category = Category(nom=cat_data['nom'])
            db.session.add(category)
            categories.append(category)
        
        db.session.commit()
        
        # Création de produits de test
        print("Création des produits...")
        products_data = [
            # Vêtements Homme
            {
                'nom': 'T-shirt Polo Classique',
                'description': 'T-shirt polo en coton de haute qualité, confortable et élégant. Disponible en plusieurs couleurs.',
                'prix': 15000,
                'stock': 50,
                'categorie_id': 1,
                'image': 'https://images.unsplash.com/photo-1586790170083-2f9ceadc732d?w=400'
            },
            {
                'nom': 'Jean Slim Fit',
                'description': 'Jean moderne coupe slim, parfait pour toutes les occasions.',
                'prix': 25000,
                'stock': 30,
                'categorie_id': 1,
                'image': 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=400'
            },
            {
                'nom': 'Chemise Business',
                'description': 'Chemise élégante pour le bureau et les occasions formelles.',
                'prix': 20000,
                'stock': 40,
                'categorie_id': 1,
                'image': 'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=400'
            },
            
            # Vêtements Femme
            {
                'nom': 'Robe d\'été Florale',
                'description': 'Robe légère et confortable avec imprimés floraux, parfaite pour l\'été.',
                'prix': 30000,
                'stock': 25,
                'categorie_id': 2,
                'image': 'https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400'
            },
            {
                'nom': 'Ensemble Sportswear',
                'description': 'Ensemble confortable pour le sport et les loisirs.',
                'prix': 35000,
                'stock': 20,
                'categorie_id': 2,
                'image': 'https://images.unsplash.com/photo-1556906781-9a412961c28c?w=400'
            },
            
            # Smartphones
            {
                'nom': 'Smartphone Galaxy Pro',
                'description': 'Smartphone haut de gamme avec écran AMOLED 6.5", 128GB, 8GB RAM, appareil photo 48MP.',
                'prix': 450000,
                'stock': 15,
                'categorie_id': 3,
                'image': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'
            },
            {
                'nom': 'iPhone X Plus',
                'description': 'Dernière génération iPhone avec performances exceptionnelles.',
                'prix': 650000,
                'stock': 10,
                'categorie_id': 3,
                'image': 'https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400'
            },
            {
                'nom': 'Xiaomi Note 12',
                'description': 'Excellent rapport qualité-prix, 64GB, batterie longue durée.',
                'prix': 180000,
                'stock': 30,
                'categorie_id': 3,
                'image': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=400'
            },
            
            # Ordinateurs
            {
                'nom': 'Laptop Dell Inspiron',
                'description': 'Ordinateur portable 15.6", Intel i5, 8GB RAM, 512GB SSD, parfait pour le travail et les études.',
                'prix': 550000,
                'stock': 12,
                'categorie_id': 4,
                'image': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400'
            },
            {
                'nom': 'MacBook Air M2',
                'description': 'Ultra-portable avec puce M2, design élégant et performances exceptionnelles.',
                'prix': 950000,
                'stock': 8,
                'categorie_id': 4,
                'image': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400'
            },
            
            # Accessoires
            {
                'nom': 'Écouteurs Bluetooth Premium',
                'description': 'Écouteurs sans fil avec réduction de bruit active, autonomie 24h.',
                'prix': 45000,
                'stock': 50,
                'categorie_id': 5,
                'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'
            },
            {
                'nom': 'Chargeur Rapide USB-C',
                'description': 'Chargeur rapide 65W compatible avec tous les appareils USB-C.',
                'prix': 15000,
                'stock': 100,
                'categorie_id': 5,
                'image': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=400'
            },
            
            # Chaussures
            {
                'nom': 'Baskets Sport Air',
                'description': 'Baskets confortables pour le sport et le quotidien.',
                'prix': 35000,
                'stock': 40,
                'categorie_id': 6,
                'image': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'
            },
            {
                'nom': 'Chaussures de Ville Cuir',
                'description': 'Chaussures élégantes en cuir véritable pour occasions formelles.',
                'prix': 45000,
                'stock': 25,
                'categorie_id': 6,
                'image': 'https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=400'
            }
        ]
        
        for prod_data in products_data:
            product = Product(**prod_data)
            db.session.add(product)
        
        # Commit final
        db.session.commit()
        
        print("\n✅ Base de données initialisée avec succès !")
        print("\n📊 Statistiques:")
        print(f"   - Utilisateurs: {User.query.count()}")
        print(f"   - Catégories: {Category.query.count()}")
        print(f"   - Produits: {Product.query.count()}")
        print("\n🔐 Identifiants admin:")
        print("   Email: admin@univers-rpj.com")
        print("   Mot de passe: admin123")
        print("\n👤 Identifiants client test:")
        print("   Email: jean@example.com")
        print("   Mot de passe: password123")

if __name__ == '__main__':
    init_database()
# 🛍️ L'univers RPJ - Plateforme E-commerce

Plateforme e-commerce moderne développée avec Flask et MySQL pour la vente de vêtements et d'électronique.

## 📋 Prérequis

- Python 3.8 ou supérieur
- MySQL 5.7 ou supérieur
- pip (gestionnaire de paquets Python)

## 🚀 Installation

### 1. Cloner le projet

```bash
git clone <votre-repository>
cd univers-rpj
```

### 2. Créer un environnement virtuel

```bash
# Sur Windows
python -m venv venv
venv\Scripts\activate

# Sur Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer la base de données

#### Créer la base de données MySQL

```sql
CREATE DATABASE univers_rpj CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rpj_user'@'localhost' IDENTIFIED BY 'votre_mot_de_passe';
GRANT ALL PRIVILEGES ON univers_rpj.* TO 'rpj_user'@'localhost';
FLUSH PRIVILEGES;
```

#### Modifier la configuration

Créez un fichier `.env` à la racine du projet :

```env
SECRET_KEY=votre_cle_secrete_super_longue_et_aleatoire
DATABASE_URL=mysql+pymysql://rpj_user:votre_mot_de_passe@localhost/univers_rpj
FLASK_ENV=development
```

### 5. Initialiser la base de données

```bash
python init_db.py
```

Cette commande va :
- Créer toutes les tables nécessaires
- Insérer des catégories et produits de test
- Créer un compte administrateur et un compte client

### 6. Lancer l'application

```bash
python app.py
```

L'application sera accessible sur `http://127.0.0.1:5000`

## 👤 Comptes de test

### Administrateur
- **Email** : admin@univers-rpj.com
- **Mot de passe** : admin123

### Client
- **Email** : jean@example.com
- **Mot de passe** : password123

## 📁 Structure du projet

```
univers-rpj/
├── app.py                 # Application Flask principale
├── config.py              # Configuration de l'application
├── init_db.py             # Script d'initialisation de la BDD
├── requirements.txt       # Dépendances Python
├── .env                   # Variables d'environnement (à créer)
├── static/
│   ├── css/
│   │   └── style.css     # Styles personnalisés
│   ├── js/
│   │   └── main.js       # JavaScript principal
│   └── uploads/          # Images uploadées
├── templates/
│   ├── base.html         # Template de base
│   ├── index.html        # Page d'accueil
│   ├── catalogue.html    # Page catalogue
│   ├── produit.html      # Détails d'un produit
│   ├── panier.html       # Page panier
│   ├── login.html        # Connexion
│   ├── inscription.html  # Inscription
│   ├── commander.html    # Passage de commande
│   ├── mes_commandes.html # Historique commandes
│   └── admin/
│       ├── dashboard.html
│       ├── produits.html
│       └── commandes.html
└── README.md
```

## 🔧 Fonctionnalités

### Pour les clients
- ✅ Navigation du catalogue avec filtres et tri
- ✅ Fiche détaillée des produits
- ✅ Gestion du panier
- ✅ Système d'authentification
- ✅ Passage de commande
- ✅ Historique des commandes
- ✅ Avis et notes sur les produits

### Pour les administrateurs
- ✅ Tableau de bord avec statistiques
- ✅ Gestion des produits (CRUD)
- ✅ Gestion des catégories
- ✅ Suivi des commandes
- ✅ Gestion des clients
- ✅ Gestion des paiements

## 💳 Modes de paiement

L'application supporte (à configurer) :
- PayPal
- Carte bancaire
- Mobile Money

## 🔒 Sécurité

- Mots de passe hashés avec bcrypt
- Protection CSRF activée
- Sessions sécurisées
- Protection contre les injections SQL (via SQLAlchemy)
- Validation des données côté serveur

## 🌐 Déploiement en production

### Configuration pour la production

1. Modifier `.env` :

```env
FLASK_ENV=production
SECRET_KEY=<générer_une_clé_aléatoire_forte>
DATABASE_URL=mysql+pymysql://user:password@host/database
```

2. Configurer Gunicorn :

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

3. Configurer Nginx comme reverse proxy

Exemple de configuration Nginx (`/etc/nginx/sites-available/univers-rpj`) :

```nginx
server {
    listen 80;
    server_name votre-domaine.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /chemin/vers/univers-rpj/static;
    }
}
```

4. Configurer SSL avec Let's Encrypt :

```bash
sudo certbot --nginx -d votre-domaine.com
```

## 📊 Base de données

### Tables principales

- `users` : Utilisateurs (clients et administrateurs)
- `categories` : Catégories de produits
- `products` : Produits en vente
- `orders` : Commandes
- `order_items` : Détails des commandes
- `reviews` : Avis clients
- `payments` : Paiements

## 🛠️ Technologies utilisées

- **Backend** : Python 3, Flask
- **Base de données** : MySQL
- **ORM** : SQLAlchemy
- **Authentification** : Flask-Login, bcrypt
- **Frontend** : HTML5, CSS3, JavaScript
- **Framework CSS** : Bootstrap 5
- **Icônes** : Font Awesome

## 📝 TODO / Améliorations futures

- [ ] Intégration API de paiement réelle
- [ ] Système de notifications par email
- [ ] Gestion avancée des stocks
- [ ] Système de promotions et codes promo
- [ ] Export des statistiques en PDF
- [ ] API REST pour applications mobiles
- [ ] Chat support en direct
- [ ] Système de wishlist
- [ ] Recommandations de produits
- [ ] Multi-langue (FR/EN)

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou un pull request.

## 📄 Licence

Ce projet est sous licence MIT.

## 📧 Contact

Pour toute question : contact@univers-rpj.com

---

**Développé avec ❤️ pour L'univers RPJ**
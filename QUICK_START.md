# 🚀 Guide de démarrage rapide - L'univers RPJ

Ce guide vous permettra de lancer l'application en quelques minutes.

## ⚡ Installation rapide (5 minutes)

### 1. Prérequis

Assurez-vous d'avoir installé :
- Python 3.8+ → [Télécharger](https://www.python.org/downloads/)
- MySQL 5.7+ → [Télécharger](https://dev.mysql.com/downloads/mysql/)

### 2. Créer la base de données

Ouvrez MySQL et exécutez :

```sql
CREATE DATABASE univers_rpj CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Installation en une commande

Sur **Windows** :
```bash
python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt
```

Sur **Linux/Mac** :
```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
```

### 4. Configuration

Copiez `.env.example` vers `.env` et modifiez :

```env
DATABASE_URL=mysql+pymysql://root:votre_mot_de_passe@localhost/univers_rpj
SECRET_KEY=changez_cette_cle_secrete
```

### 5. Initialiser et lancer

```bash
python init_db.py
python app.py
```

🎉 **C'est fait !** Ouvrez http://127.0.0.1:5000

---

## 👤 Comptes de test

### Admin
```
Email: admin@univers-rpj.com
Mot de passe: admin123
```

### Client
```
Email: jean@example.com
Mot de passe: password123
```

---

## 📋 Checklist de vérification

- [ ] Python 3.8+ installé
- [ ] MySQL installé et démarré
- [ ] Base de données créée
- [ ] Fichier `.env` configuré
- [ ] Environnement virtuel activé
- [ ] Dépendances installées
- [ ] Base de données initialisée
- [ ] Application lancée

---

## 🐛 Problèmes courants

### Erreur de connexion MySQL

**Problème** : `Can't connect to MySQL server`

**Solution** :
```bash
# Vérifiez que MySQL est démarré
# Windows : Services → MySQL
# Linux : sudo service mysql start
# Mac : brew services start mysql
```

### Erreur d'import

**Problème** : `ModuleNotFoundError: No module named 'flask'`

**Solution** :
```bash
# Assurez-vous que l'environnement virtuel est activé
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Réinstallez les dépendances
pip install -r requirements.txt
```

### Erreur d'encodage

**Problème** : Caractères spéciaux mal affichés

**Solution** :
```sql
-- Vérifiez l'encodage de la base de données
ALTER DATABASE univers_rpj CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Port déjà utilisé

**Problème** : `Address already in use`

**Solution** :
```python
# Modifiez le port dans app.py
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Changez 5000 en 5001
```

---

## 🎯 Prochaines étapes

1. **Personnalisez le design** → Modifiez `static/css/style.css`
2. **Ajoutez vos produits** → Via l'interface admin
3. **Configurez les paiements** → Intégrez vos API de paiement
4. **Déployez** → Suivez le guide de déploiement dans README.md

---

## 📚 Structure des fichiers principaux

```
univers-rpj/
├── app.py                 ← Application principale
├── config.py              ← Configuration
├── init_db.py             ← Initialisation BDD
├── requirements.txt       ← Dépendances
├── .env                   ← Variables d'environnement (à créer)
├── static/
│   ├── css/style.css      ← Styles
│   └── js/main.js         ← JavaScript
└── templates/
    ├── base.html          ← Template de base
    ├── index.html         ← Page d'accueil
    └── ...                ← Autres pages
```

---

## 🔧 Commandes utiles

```bash
# Activer l'environnement virtuel
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Installer une nouvelle dépendance
pip install nom_package
pip freeze > requirements.txt

# Réinitialiser la base de données
python init_db.py

# Lancer en mode développement
python app.py

# Lancer avec Gunicorn (production)
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

---

## 💡 Astuces

### Mode debug
Le mode debug est activé par défaut. Il permet :
- ✅ Rechargement automatique du code
- ✅ Messages d'erreur détaillés
- ⚠️ À désactiver en production !

### Ajouter des produits rapidement
Utilisez l'interface admin après connexion :
1. Connectez-vous avec le compte admin
2. Allez dans Admin → Produits
3. Cliquez sur "Ajouter un produit"

### Tester les paiements
En développement, tous les modes de paiement acceptent automatiquement les commandes.

---

## 📞 Besoin d'aide ?

- 📖 Documentation complète → [README.md](README.md)
- 🐛 Problème technique → Ouvrez une issue
- 💬 Question → contact@univers-rpj.com

---

**Développé avec ❤️ pour L'univers RPJ**
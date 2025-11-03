# 🚀 Guide de déploiement en production - L'univers RPJ

Ce guide détaille les étapes pour déployer l'application en production.

## 📋 Table des matières

1. [Prérequis](#prérequis)
2. [Déploiement avec Docker](#déploiement-avec-docker)
3. [Déploiement manuel](#déploiement-manuel)
4. [Configuration Nginx](#configuration-nginx)
5. [Configuration SSL](#configuration-ssl)
6. [Sauvegardes](#sauvegardes)
7. [Monitoring](#monitoring)

---

## Prérequis

### Serveur
- Ubuntu 20.04+ / Debian 11+ (recommandé)
- 2GB RAM minimum (4GB recommandé)
- 20GB d'espace disque
- Nom de domaine configuré

### Logiciels
- Docker et Docker Compose (pour déploiement Docker)
- Python 3.8+ (pour déploiement manuel)
- MySQL 8.0+
- Nginx
- Certbot (pour SSL)

---

## Déploiement avec Docker

### 1. Installation de Docker

```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Installer Docker Compose
sudo apt install docker-compose -y

# Ajouter l'utilisateur au groupe docker
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Préparer l'application

```bash
# Cloner le projet
git clone <votre-repository>
cd univers-rpj

# Créer le fichier .env
cp .env.example .env

# Éditer les variables d'environnement
nano .env
```

Variables importantes à configurer :
```env
FLASK_ENV=production
SECRET_KEY=<générer une clé aléatoire forte>
MYSQL_ROOT_PASSWORD=<mot de passe sécurisé>
MYSQL_PASSWORD=<mot de passe sécurisé>
DATABASE_URL=mysql+pymysql://rpj_user:password@db:3306/univers_rpj
```

### 3. Lancer les conteneurs

```bash
# Construire et démarrer
docker-compose up -d --build

# Vérifier le statut
docker-compose ps

# Voir les logs
docker-compose logs -f web
```

### 4. Initialiser la base de données

```bash
# Accéder au conteneur
docker-compose exec web bash

# Initialiser la BDD
flask init-db
flask seed-db  # Optionnel: données de test

# Créer un admin
flask create-admin

# Quitter
exit
```

### Commandes Docker utiles

```bash
# Arrêter les conteneurs
docker-compose down

# Redémarrer
docker-compose restart

# Voir les logs en temps réel
docker-compose logs -f

# Sauvegarder la base de données
docker-compose exec db mysqldump -u root -p univers_rpj > backup.sql

# Restaurer la base de données
docker-compose exec -T db mysql -u root -p univers_rpj < backup.sql
```

---

## Déploiement manuel

### 1. Installer les dépendances

```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer Python et MySQL
sudo apt install python3 python3-pip python3-venv mysql-server nginx -y
```

### 2. Configurer MySQL

```bash
# Sécuriser MySQL
sudo mysql_secure_installation

# Créer la base de données
sudo mysql -u root -p

# Dans le shell MySQL:
CREATE DATABASE univers_rpj CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rpj_user'@'localhost' IDENTIFIED BY 'mot_de_passe_fort';
GRANT ALL PRIVILEGES ON univers_rpj.* TO 'rpj_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Installer l'application

```bash
# Créer un utilisateur pour l'application
sudo adduser --system --group --home /var/www/univers-rpj rpj

# Se placer dans le répertoire
cd /var/www/univers-rpj

# Cloner le projet
sudo -u rpj git clone <repository> .

# Créer l'environnement virtuel
sudo -u rpj python3 -m venv venv

# Activer et installer les dépendances
sudo -u rpj bash -c "source venv/bin/activate && pip install -r requirements.txt"

# Créer le fichier .env
sudo -u rpj cp .env.example .env
sudo -u rpj nano .env
```

### 4. Initialiser la base de données

```bash
sudo -u rpj bash -c "source venv/bin/activate && flask init-db"
sudo -u rpj bash -c "source venv/bin/activate && flask create-admin"
```

### 5. Configurer Gunicorn

Créer `/etc/systemd/system/univers-rpj.service`:

```ini
[Unit]
Description=Gunicorn instance for L'univers RPJ
After=network.target

[Service]
User=rpj
Group=rpj
WorkingDirectory=/var/www/univers-rpj
Environment="PATH=/var/www/univers-rpj/venv/bin"
ExecStart=/var/www/univers-rpj/venv/bin/gunicorn \
    --workers 4 \
    --bind unix:/var/www/univers-rpj/univers-rpj.sock \
    --timeout 120 \
    --access-logfile /var/log/univers-rpj/access.log \
    --error-logfile /var/log/univers-rpj/error.log \
    run:app

[Install]
WantedBy=multi-user.target
```

Créer le dossier de logs:
```bash
sudo mkdir -p /var/log/univers-rpj
sudo chown rpj:rpj /var/log/univers-rpj
```

Démarrer le service:
```bash
sudo systemctl start univers-rpj
sudo systemctl enable univers-rpj
sudo systemctl status univers-rpj
```

---

## Configuration Nginx

Créer `/etc/nginx/sites-available/univers-rpj`:

```nginx
server {
    listen 80;
    server_name votre-domaine.com www.votre-domaine.com;

    # Logs
    access_log /var/log/nginx/univers-rpj-access.log;
    error_log /var/log/nginx/univers-rpj-error.log;

    # Fichiers statiques
    location /static {
        alias /var/www/univers-rpj/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /uploads {
        alias /var/www/univers-rpj/static/uploads;
        expires 30d;
    }

    # Proxy vers Gunicorn
    location / {
        proxy_pass http://unix:/var/www/univers-rpj/univers-rpj.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Limite de taille upload
    client_max_body_size 20M;

    # Compression gzip
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
}
```

Activer le site:
```bash
sudo ln -s /etc/nginx/sites-available/univers-rpj /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Configuration SSL

### Avec Let's Encrypt (gratuit)

```bash
# Installer Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtenir le certificat
sudo certbot --nginx -d votre-domaine.com -d www.votre-domaine.com

# Le renouvellement automatique est configuré par défaut
# Tester le renouvellement
sudo certbot renew --dry-run
```

Nginx sera automatiquement configuré pour HTTPS.

---

## Sauvegardes

### Script de sauvegarde automatique

Créer `/usr/local/bin/backup-univers-rpj.sh`:

```bash
#!/bin/bash

# Variables
BACKUP_DIR="/var/backups/univers-rpj"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="univers_rpj"
DB_USER="rpj_user"
DB_PASS="votre_password"

# Créer le dossier de sauvegarde
mkdir -p $BACKUP_DIR

# Sauvegarde de la base de données
mysqldump -u $DB_USER -p$DB_PASS $DB_NAME | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Sauvegarde des uploads
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz /var/www/univers-rpj/static/uploads

# Supprimer les sauvegardes de plus de 30 jours
find $BACKUP_DIR -type f -mtime +30 -delete

echo "Sauvegarde terminée: $DATE"
```

Rendre exécutable et planifier:
```bash
sudo chmod +x /usr/local/bin/backup-univers-rpj.sh

# Ajouter au crontab (tous les jours à 2h du matin)
sudo crontab -e
# Ajouter:
0 2 * * * /usr/local/bin/backup-univers-rpj.sh >> /var/log/backup-univers-rpj.log 2>&1
```

---

## Monitoring

### Logs à surveiller

```bash
# Logs application
tail -f /var/log/univers-rpj/error.log
tail -f /var/log/univers-rpj/access.log

# Logs Nginx
tail -f /var/log/nginx/error.log
tail -f /var/log/nginx/access.log

# Logs système
sudo journalctl -u univers-rpj -f
```

### Monitoring avec des outils

Recommandations:
- **Uptime monitoring**: UptimeRobot, Pingdom
- **Performance**: New Relic, DataDog
- **Logs**: Papertrail, Loggly
- **Errors**: Sentry

---

## Checklist de déploiement

- [ ] Serveur configuré et sécurisé
- [ ] MySQL installé et configuré
- [ ] Application déployée
- [ ] Base de données initialisée
- [ ] Gunicorn configuré et en cours d'exécution
- [ ] Nginx configuré
- [ ] SSL/HTTPS activé
- [ ] Firewall configuré (ports 80, 443)
- [ ] Sauvegardes automatiques configurées
- [ ] Monitoring configuré
- [ ] Variables d'environnement de production configurées
- [ ] Tests effectués
- [ ] Documentation à jour

---

## Sécurité

### Recommandations

1. **Firewall**:
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

2. **Fail2ban**:
```bash
sudo apt install fail2ban -y
sudo systemctl enable fail2ban
```

3. **Mises à jour automatiques**:
```bash
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

4. **Clés SSH** (désactiver mot de passe):
```bash
# /etc/ssh/sshd_config
PasswordAuthentication no
```

---

## Dépannage

### L'application ne démarre pas

```bash
# Vérifier les logs
sudo journalctl -u univers-rpj -n 50

# Vérifier les permissions
ls -la /var/www/univers-rpj

# Redémarrer
sudo systemctl restart univers-rpj
```

### Problème de connexion MySQL

```bash
# Vérifier MySQL
sudo systemctl status mysql

# Tester la connexion
mysql -u rpj_user -p univers_rpj
```

### Nginx retourne 502

```bash
# Vérifier que Gunicorn tourne
sudo systemctl status univers-rpj

# Vérifier le socket
ls -la /var/www/univers-rpj/univers-rpj.sock

# Logs Nginx
tail -f /var/log/nginx/error.log
```

---

**Pour toute question : contact@univers-rpj.com**
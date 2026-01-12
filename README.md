<<<<<<< HEAD
# Application de Gestion de Tontine

Application web Django pour la gestion complète des tontines : membres, cotisations, prêts, remboursements, sanctions et notifications.

## Prérequis

- Python 3.8+
- pip
- SQLite3

## Installation

### 1. Créer et activer l'environnement virtuel

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

Si `requirements.txt` n'existe pas, installez Django :
```bash
pip install django
```

### 3. Vérifier la configuration

Assurez-vous que `settings.py` utilise SQLite :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

## Lancement de l'application

### 1. Démarrer le serveur de développement
```bash
python manage.py runserver
```

### 2. Accéder à l'application
Ouvrez votre navigateur : `http://127.0.0.1:8000/`

### 3. Connexion administrateur
- **Username:** `MEWALI`
- **Mot de passe:** 1234tati || À récupérer dans la base ou réinitialiser avec :
```bash
python manage.py changepassword MEWALI
```

## Commandes utiles

### Créer un superutilisateur
```bash
python manage.py createsuperuser
```

### Accéder à l'admin Django
`http://127.0.0.1:8000/admin/`

### Effectuer les migrations (si nécessaire)
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collecter les fichiers statiques
```bash
python manage.py collectstatic
```

### Désactiver l'environnement virtuel
```bash
deactivate
```

## Structure de la base de données

L'application gère :
- **Tontines** : 4 types (A, B, C, D)
- **Membres** : 25 membres enregistrés
- **Cotisations** : Hebdomadaires/Mensuelles
- **Prêts & Remboursements**
- **Sanctions & Aides**
- **Notifications** : Système de validation
- **Dons & Épargnes**

## Fonctionnalités principales

✅ Gestion multi-tontines  
✅ Suivi des cotisations  
✅ Système de prêts avec avaliste  
✅ Remboursements progressifs  
✅ Notifications de modifications  
✅ Sanctions et aides  
✅ Gestion des permissions utilisateurs  

## Support

Pour toute question, contactez l'administrateur : `nzuchuon@gmail.com`

---

**Développé avec Django - Système de gestion de tontine**
=======


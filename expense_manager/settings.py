"""
FICHIER DE CONFIGURATION DJANGO - GESTIONNAIRE DE DÉPENSES

Ce fichier contient toute la configuration du projet Django pour l'application
de gestion des dépenses personnelles.

SECTIONS PRINCIPALES :
1. Configuration des chemins et sécurité
2. Applications installées et middleware
3. Configuration des templates et base de données
4. Internationalisation et fichiers statiques
5. Authentification et gestion des médias
6. Configuration email et autres services

ENVIRONNEMENTS :
- Développement : DEBUG=True, base SQLite, email console
- Production : Modifier DEBUG, ALLOWED_HOSTS, base de données, email SMTP

SÉCURITÉ :
- Secret key à changer en production
- CSRF et clickjacking activés
- Validation des mots de passe
- Gestion sécurisée des fichiers uploadés
"""

from pathlib import Path

# ==================== CHEMINS DU PROJET ====================

# Chemin de base du projet Django
# Utilisé pour construire tous les autres chemins de manière relative
BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== CONFIGURATION DE SÉCURITÉ ====================

# Clé secrète Django pour le chiffrement des sessions, CSRF, etc.
# ⚠️ SÉCURITÉ : En production, utilisez une variable d'environnement
# Exemple : SECRET_KEY = os.environ.get('SECRET_KEY')
SECRET_KEY = 'django-insecure-v1e-bi=w8!gqpr8pf6hxue18qzow%grgixto^b=5@)wz8*e8lt'

# Mode débogage Django
# ⚠️ SÉCURITÉ : OBLIGATOIREMENT False en production
# En développement : affiche les erreurs détaillées, recharge automatique
# En production : masque les erreurs, améliore les performances
DEBUG = True

# Domaines autorisés à servir l'application
# ⚠️ SÉCURITÉ : En production, spécifiez vos domaines exacts
# Exemple : ALLOWED_HOSTS = ['monsite.com', 'www.monsite.com', '192.168.1.100']
ALLOWED_HOSTS = []  # Vide = tous domaines autorisés en développement

# ==================== APPLICATIONS DJANGO ====================

# Liste des applications installées dans le projet
# Django charge ces applications au démarrage et active leurs fonctionnalités
INSTALLED_APPS = [
    # ==================== APPLICATIONS DJANGO INTÉGRÉES ====================
    'django.contrib.admin',        # Interface d'administration web (/admin/)
    'django.contrib.auth',         # Système d'authentification (User, Group, permissions)
    'django.contrib.contenttypes', # Système de types de contenu (relations génériques)
    'django.contrib.sessions',     # Gestion des sessions utilisateur (cookies, base de données)
    'django.contrib.messages',     # Système de messages flash (success, error, info, warning)
    'django.contrib.staticfiles',  # Gestion des fichiers statiques (CSS, JS, images)
    
    # ==================== APPLICATIONS PERSONNALISÉES ====================
    'transactions',                # Notre application principale de gestion des dépenses
    # Contient : modèles (Transaction, Todo, BudgetGoal, UserProfile)
    #           vues (dashboard, transactions, profil, etc.)
    #           templates et formulaires
]

# ==================== MIDDLEWARES ====================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',        # Sécurité
    'django.contrib.sessions.middleware.SessionMiddleware', # Gestion des sessions
    'django.middleware.common.CommonMiddleware',            # Middleware commun
    'django.middleware.csrf.CsrfViewMiddleware',           # Protection CSRF
    'django.contrib.auth.middleware.AuthenticationMiddleware', # Authentification
    'django.contrib.messages.middleware.MessageMiddleware', # Messages
    'django.middleware.clickjacking.XFrameOptionsMiddleware', # Protection clickjacking
]

# ==================== CONFIGURATION DES URLs ====================

ROOT_URLCONF = 'expense_manager.urls'  # Fichier de configuration des URLs principal

# ==================== CONFIGURATION DES TEMPLATES ====================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',  # Moteur de templates
        'DIRS': [BASE_DIR / 'templates'],  # ← DOSSIERS SUPPLEMENTAIRES POUR LES TEMPLATES
        'APP_DIRS': True,  # Chercher les templates dans les dossiers 'templates' de chaque app
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',      # Variables de débogage
                'django.template.context_processors.request',    # ← IMPORTANT POUR L'AUTHENTIFICATION
                'django.contrib.auth.context_processors.auth',   # Utilisateur connecté
                'django.contrib.messages.context_processors.messages', # Messages
            ],
        },
    },
]

# ==================== CONFIGURATION WSGI ====================

WSGI_APPLICATION = 'expense_manager.wsgi.application'  # Point d'entrée WSGI

# ==================== BASE DE DONNÉES ====================

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Type de base de données
        'NAME': BASE_DIR / 'db.sqlite3',         # Chemin vers la base SQLite
    }
}

# ==================== VALIDATION DES MOTS DE PASSE ====================

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',  # Vérifie la similarité avec les infos utilisateur
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',  # Longueur minimale
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',  # Mots de passe communs
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',  # Pas que des chiffres
    },
]

# ==================== INTERNATIONALISATION ====================

# Internationalization
LANGUAGE_CODE = 'fr-fr'         # ← LANGUE FRANÇAISE
TIME_ZONE = 'Europe/Paris'      # ← FUSEAU HORAIRE FRANCE
USE_I18N = True                 # Activation de l'internationalisation
USE_TZ = True                   # Utilisation des timezones

# ==================== FICHIERS STATIQUES ====================

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'  # URL de base pour les fichiers statiques
STATICFILES_DIRS = [BASE_DIR / "static"]  # ← DOSSIER STATIC PERSONNALISÉ

# ==================== FICHIERS MEDIA (UPLOADS) ====================

# Configuration pour les fichiers uploadés (photos de profil, etc.)
MEDIA_URL = '/media/'  # URL de base pour les fichiers media
MEDIA_ROOT = BASE_DIR / 'media'  # Dossier où sont stockés les fichiers uploadés

# Taille maximale des fichiers uploadés (5MB)
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5MB

# ==================== CLÉ PRIMAIRE PAR DÉFAUT ====================

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'  # Type de clé primaire automatique

# ==================== CONFIGURATION AUTHENTIFICATION ====================

# ← CONFIGURATION DE L'AUTHENTIFICATION
LOGIN_REDIRECT_URL = '/'        # Redirection après connexion réussie
LOGOUT_REDIRECT_URL = '/login/'       # Redirection après déconnexion
LOGIN_URL = '/login/'           # URL de la page de connexion

# ==================== CONFIGURATION EMAIL ====================

# Configuration email pour la récupération de mot de passe
# En développement, les emails sont affichés dans la console
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# Pour la production, utilisez :
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'votre_email@gmail.com'
# EMAIL_HOST_PASSWORD = 'votre_mot_de_passe'
# DEFAULT_FROM_EMAIL = 'votre_email@gmail.com'
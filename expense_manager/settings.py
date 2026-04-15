from pathlib import Path

# ==================== CHEMINS DU PROJET ====================
BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== CONFIGURATION DE SÉCURITÉ ====================
SECRET_KEY = 'django-insecure-v1e-bi=w8!gqpr8pf6hxue18qzow%grgixto^b=5@)wz8*e8lt'

# En production sur AWS, on peut laisser True pour voir les erreurs, 
# mais False est plus pro.
DEBUG = True 

# MODIFICATION ICI : On autorise ton IP AWS et le wildcard '*'
ALLOWED_HOSTS = ['44.214.205.51', 'localhost', '127.0.0.1', '*']

# ==================== APPLICATIONS DJANGO ====================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'transactions',
]

# ==================== MIDDLEWARES ====================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'expense_manager.urls'

# ==================== CONFIGURATION DES TEMPLATES ====================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'expense_manager.wsgi.application'

# ==================== BASE DE DONNÉES ====================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ==================== VALIDATION DES MOTS DE PASSE ====================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==================== INTERNATIONALISATION ====================
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Europe/Paris'
USE_I18N = True
USE_TZ = True

# ==================== FICHIERS STATIQUES ====================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
# Pour Docker, on ajoute souvent cette ligne pour regrouper les fichiers
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ==================== FICHIERS MEDIA (UPLOADS) ====================
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ==================== CONFIGURATION AUTHENTIFICATION ====================
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/login/'
LOGIN_URL = '/login/'

# ==================== CONFIGURATION EMAIL ====================
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
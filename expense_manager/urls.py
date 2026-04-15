"""
CONFIGURATION DES URLs PRINCIPALES - GESTIONNAIRE DE DÉPENSES

Ce fichier définit le routage principal de l'application Django.
Il fait le lien entre les URLs saisies par l'utilisateur et les vues à exécuter.

STRUCTURE DU ROUTAGE :
1. URLs d'administration Django (/admin/)
2. URLs de l'application transactions (racine /)
3. URLs d'authentification (login, logout, récupération mot de passe)
4. Configuration des fichiers media en développement

FONCTIONNEMENT :
- Django parcourt urlpatterns de haut en bas
- Premier pattern qui correspond = vue exécutée
- Si aucun pattern ne correspond = erreur 404

SÉCURITÉ :
- Les URLs d'admin sont protégées par authentification
- Les URLs de récupération de mot de passe incluent des tokens sécurisés
- Les fichiers media ne sont servis qu'en mode DEBUG

EXEMPLES D'URLs :
- http://127.0.0.1:8000/ → Page d'accueil (transactions)
- http://127.0.0.1:8000/admin/ → Interface d'administration
- http://127.0.0.1:8000/login/ → Page de connexion
- http://127.0.0.1:8000/profile/ → Profil utilisateur
"""

# ==================== IMPORTS ====================

# Modules Django pour la configuration des URLs
from django.contrib import admin  # Interface d'administration Django
from django.urls import path, include  # Fonctions pour définir les routes URL
from django.contrib.auth import views as auth_views  # Vues d'authentification Django (renommées)
from django.conf import settings  # Accès aux paramètres de configuration
from django.conf.urls.static import static  # Servir les fichiers statiques en développement
from transactions import views  # Import des vues de notre application personnalisée

# ==================== CONFIGURATION DES URLs ====================

# Liste des patterns d'URLs du projet
# Django parcourt cette liste de haut en bas jusqu'à trouver une correspondance
urlpatterns = [
    
    # ==================== ADMINISTRATION DJANGO ====================
    # Interface d'administration web pour gérer les données
    # Accessible uniquement aux superutilisateurs
    # URL : http://127.0.0.1:8000/admin/
    path('admin/', admin.site.urls),

    # ==================== APPLICATION PRINCIPALE ====================
    # Inclusion de toutes les URLs de l'application transactions
    # Toutes les URLs définies dans transactions/urls.py seront disponibles à la racine
    # Exemples : /, /dashboard/, /add-transaction/, /profile/, etc.
    path('', include('transactions.urls')),

    # ==================== AUTHENTIFICATION ====================
    
    # Page de connexion utilisateur
    # Utilise la vue Django intégrée avec notre template personnalisé
    # URL : http://127.0.0.1:8000/login/
    path('login/', auth_views.LoginView.as_view(
        template_name='transactions/login.html'  # Template personnalisé
    ), name='login'),

    # Page de déconnexion utilisateur
    # Utilise notre vue personnalisée qui redirige vers login avec message
    # URL : http://127.0.0.1:8000/logout/
    path('logout/', views.logout_view, name='logout'),
    
    # ==================== RÉCUPÉRATION DE MOT DE PASSE ====================
    
    # Étape 1 : Demande de réinitialisation (saisie email)
    # L'utilisateur saisit son email pour recevoir le lien de réinitialisation
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='transactions/password_reset.html',           # Formulaire de demande
        email_template_name='transactions/password_reset_email.html', # Template de l'email
        subject_template_name='transactions/password_reset_subject.txt', # Sujet de l'email
        success_url='/password-reset/done/'                        # Redirection après envoi
    ), name='password_reset'),
    
    # Étape 2 : Confirmation d'envoi de l'email
    # Page informant que l'email a été envoyé
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='transactions/password_reset_done.html'
    ), name='password_reset_done'),
    
    # Étape 3 : Validation du lien et nouveau mot de passe
    # L'utilisateur clique sur le lien dans l'email et saisit son nouveau mot de passe
    # <uidb64> : ID utilisateur encodé en base64
    # <token> : Token de sécurité temporaire
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='transactions/password_reset_confirm.html',
        success_url='/password-reset/complete/'
    ), name='password_reset_confirm'),
    
    # Étape 4 : Confirmation finale
    # Page confirmant que le mot de passe a été changé avec succès
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='transactions/password_reset_complete.html'
    ), name='password_reset_complete'),
]

# ==================== FICHIERS MEDIA EN DÉVELOPPEMENT ====================

# Configuration pour servir les fichiers uploadés (photos de profil, etc.) en développement
# ⚠️ En production, ces fichiers doivent être servis par le serveur web (nginx, Apache)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

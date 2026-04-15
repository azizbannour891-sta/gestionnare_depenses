#!/usr/bin/env python
"""
Script de test pour les fonctionnalités de photo de profil
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expense_manager.settings')
django.setup()

from django.contrib.auth.models import User
from transactions.models import UserProfile

def test_photo_functions():
    print("=== TEST DES FONCTIONNALITÉS PHOTO ===\n")
    
    # Créer un utilisateur de test s'il n'existe pas
    username = "test_photo"
    try:
        user = User.objects.get(username=username)
        print(f"✅ Utilisateur {username} trouvé")
    except User.DoesNotExist:
        user = User.objects.create_user(
            username=username,
            email="test@example.com",
            password="testpass123"
        )
        print(f"🆕 Utilisateur {username} créé")
    
    # Vérifier le profil
    try:
        profile = user.profile
        print(f"✅ Profil existe")
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user)
        print(f"🆕 Profil créé")
    
    # Tester les méthodes
    print(f"\n📸 Avatar actuel : {profile.avatar}")
    print(f"🔗 URL avatar : {profile.get_avatar_url()}")
    
    # Tester la suppression (sans fichier)
    try:
        profile.delete_avatar()
        print(f"✅ Méthode delete_avatar fonctionne")
    except Exception as e:
        print(f"❌ Erreur delete_avatar : {e}")
    
    print(f"\n📊 Résumé :")
    print(f"- Utilisateur : {user.username}")
    print(f"- Email : {user.email}")
    print(f"- Profil : {'✅' if hasattr(user, 'profile') else '❌'}")
    print(f"- Avatar : {'✅' if profile.avatar else '❌'}")

if __name__ == "__main__":
    test_photo_functions()
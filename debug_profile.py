#!/usr/bin/env python
"""
Script de débogage pour vérifier les profils utilisateur
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expense_manager.settings')
django.setup()

from django.contrib.auth.models import User
from transactions.models import UserProfile

def debug_profiles():
    print("=== DÉBOGAGE DES PROFILS UTILISATEUR ===\n")
    
    # Lister tous les utilisateurs
    users = User.objects.all()
    print(f"Nombre d'utilisateurs : {users.count()}")
    
    for user in users:
        print(f"\n--- Utilisateur : {user.username} ---")
        print(f"Email : {user.email}")
        print(f"Nom complet : {user.get_full_name()}")
        
        # Vérifier si l'utilisateur a un profil
        try:
            profile = user.profile
            print(f"✅ Profil existe : OUI")
            print(f"Avatar : {profile.avatar}")
            if profile.avatar:
                print(f"URL Avatar : {profile.avatar.url}")
                print(f"Chemin Avatar : {profile.avatar.path}")
                # Vérifier si le fichier existe
                if os.path.exists(profile.avatar.path):
                    print(f"✅ Fichier existe : OUI")
                else:
                    print(f"❌ Fichier existe : NON")
            else:
                print(f"❌ Pas d'avatar uploadé")
            print(f"Bio : {profile.bio}")
            print(f"Téléphone : {profile.phone}")
        except UserProfile.DoesNotExist:
            print(f"❌ Profil existe : NON")
            # Créer le profil
            UserProfile.objects.create(user=user)
            print(f"✅ Profil créé automatiquement")

if __name__ == "__main__":
    debug_profiles()
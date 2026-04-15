#!/usr/bin/env python
"""
Script pour créer des profils pour tous les utilisateurs existants
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expense_manager.settings')
django.setup()

from django.contrib.auth.models import User
from transactions.models import UserProfile

def create_missing_profiles():
    print("=== CRÉATION DES PROFILS MANQUANTS ===\n")
    
    users = User.objects.all()
    created_count = 0
    
    for user in users:
        try:
            # Essayer d'accéder au profil
            profile = user.profile
            print(f"✅ {user.username} : Profil existe déjà")
        except UserProfile.DoesNotExist:
            # Créer le profil s'il n'existe pas
            UserProfile.objects.create(user=user)
            created_count += 1
            print(f"🆕 {user.username} : Profil créé")
    
    print(f"\n📊 Résumé :")
    print(f"Total utilisateurs : {users.count()}")
    print(f"Profils créés : {created_count}")
    print(f"Profils existants : {users.count() - created_count}")

if __name__ == "__main__":
    create_missing_profiles()
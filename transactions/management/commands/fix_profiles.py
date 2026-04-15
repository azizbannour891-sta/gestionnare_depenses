from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from transactions.models import UserProfile
import os

class Command(BaseCommand):
    help = 'Corrige les problèmes de profils utilisateur et photos'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🔧 Diagnostic et correction des profils...'))
        
        # 1. Créer les profils manquants
        users_without_profile = []
        for user in User.objects.all():
            try:
                profile = user.profile
                self.stdout.write(f'✅ {user.username}: Profil OK')
            except UserProfile.DoesNotExist:
                UserProfile.objects.create(user=user)
                users_without_profile.append(user.username)
                self.stdout.write(f'🆕 {user.username}: Profil créé')
        
        # 2. Vérifier les dossiers media
        media_dir = 'media'
        avatars_dir = 'media/avatars'
        
        if not os.path.exists(media_dir):
            os.makedirs(media_dir)
            self.stdout.write(f'📁 Dossier {media_dir} créé')
        
        if not os.path.exists(avatars_dir):
            os.makedirs(avatars_dir)
            self.stdout.write(f'📁 Dossier {avatars_dir} créé')
        
        # 3. Statistiques
        total_users = User.objects.count()
        users_with_avatar = UserProfile.objects.exclude(avatar='').count()
        
        self.stdout.write('\n📊 STATISTIQUES:')
        self.stdout.write(f'Total utilisateurs: {total_users}')
        self.stdout.write(f'Profils créés: {len(users_without_profile)}')
        self.stdout.write(f'Utilisateurs avec photo: {users_with_avatar}')
        
        # 4. Instructions
        self.stdout.write('\n🎯 PROCHAINES ÉTAPES:')
        self.stdout.write('1. Redémarrer le serveur: python manage.py runserver')
        self.stdout.write('2. Aller sur /profile/ pour ajouter une photo')
        self.stdout.write('3. Vérifier l\'affichage dans la navbar')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Correction terminée!'))
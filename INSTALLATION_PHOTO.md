# 📸 Installation et Configuration des Photos de Profil

## 🚀 Fonctionnalités ajoutées

### ✅ Ce qui a été implémenté
- **Modèle UserProfile** : Gestion des photos de profil et informations étendues
- **Upload d'images** : Support des formats JPG, PNG avec validation
- **Redimensionnement automatique** : Images redimensionnées à 300x300px
- **Interface d'inscription** : Possibilité d'ajouter une photo dès l'inscription
- **Page de profil complète** : Gestion de la photo, bio, téléphone, date de naissance
- **Avatar dans la navbar** : Affichage de la photo de profil dans la navigation
- **Avatar par défaut** : Image SVG élégante si aucune photo n'est uploadée

## 📋 Prérequis et Installation

### 1. Activer l'environnement virtuel
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Appliquer les migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Créer le dossier media (si pas déjà fait)
```bash
mkdir media
mkdir media/avatars
```

### 5. Démarrer le serveur
```bash
python manage.py runserver
```

## 🔧 Configuration

### Fichiers modifiés/créés :

#### Nouveaux fichiers :
- `transactions/migrations/0004_userprofile.py` - Migration pour le modèle UserProfile
- `static/images/default-avatar.svg` - Avatar par défaut
- `requirements.txt` - Dépendances du projet

#### Fichiers modifiés :
- `transactions/models.py` - Ajout du modèle UserProfile
- `transactions/forms.py` - Formulaires pour la gestion des photos
- `transactions/views.py` - Vues pour l'inscription et le profil
- `expense_manager/settings.py` - Configuration des fichiers media
- `expense_manager/urls.py` - URLs pour servir les fichiers media
- `transactions/templates/transactions/register.html` - Formulaire d'inscription avec photo
- `transactions/templates/transactions/profile.html` - Page de profil complète
- `transactions/templates/transactions/base.html` - Navbar avec photo de profil

## 🎯 Utilisation

### Pour les nouveaux utilisateurs :
1. Aller sur `/register/`
2. Remplir le formulaire d'inscription
3. Optionnellement, ajouter une photo de profil
4. Créer le compte

### Pour les utilisateurs existants :
1. Se connecter
2. Cliquer sur son avatar/nom dans la navbar
3. Aller dans "Mon Profil"
4. Utiliser l'onglet "📸 Photo de profil" pour :
   - Ajouter une nouvelle photo
   - Modifier la photo existante
   - Supprimer la photo actuelle

## 🔍 Fonctionnalités détaillées

### Validation des images :
- **Formats acceptés** : JPG, PNG, GIF
- **Taille maximale** : 5MB
- **Redimensionnement automatique** : 300x300px (si Pillow est installé)
- **Validation côté serveur** : Type MIME et taille

### Sécurité :
- Upload dans le dossier `media/avatars/`
- Validation du type de fichier
- Limitation de la taille
- Nettoyage automatique des anciens fichiers

### Interface utilisateur :
- **Avatar dans la navbar** : Photo miniature (32x32px) avec nom d'utilisateur
- **Page de profil** : Photo grande (200x200px) avec options de gestion
- **Avatar par défaut** : SVG élégant avec initiales si pas de photo
- **Responsive** : Adaptation mobile

## 🐛 Résolution de problèmes

### Erreur "No module named 'PIL'" :
```bash
pip install Pillow
```

### Erreur de permissions sur les fichiers :
- Vérifier que le dossier `media/` est accessible en écriture
- Sur Linux : `chmod 755 media/`

### Images non affichées :
- Vérifier que `DEBUG = True` en développement
- Vérifier la configuration des URLs media dans `urls.py`
- Vérifier que le dossier `media/` existe

### Migration échoue :
```bash
python manage.py makemigrations transactions
python manage.py migrate
```

## 🚀 Prochaines améliorations possibles

1. **Crop d'images** : Interface pour recadrer les photos
2. **Galerie** : Historique des photos de profil
3. **Compression** : Optimisation automatique des images
4. **CDN** : Stockage des images sur un service externe
5. **Filtres** : Effets et filtres sur les photos
6. **Import social** : Import depuis Facebook, Google, etc.

## ✅ Tests à effectuer

1. **Inscription avec photo** : Créer un compte avec une photo
2. **Inscription sans photo** : Créer un compte sans photo
3. **Modification de photo** : Changer la photo depuis le profil
4. **Suppression de photo** : Supprimer la photo actuelle
5. **Formats différents** : Tester JPG, PNG
6. **Tailles différentes** : Tester petites et grandes images
7. **Navigation** : Vérifier l'affichage dans la navbar
8. **Responsive** : Tester sur mobile

La fonctionnalité de photo de profil est maintenant complètement intégrée ! 🎉
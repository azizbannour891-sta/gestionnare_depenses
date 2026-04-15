# 🔍 Diagnostic - Photo de Profil ne s'affiche pas

## 🚨 Problème : La photo ne s'affiche pas

### Étapes de diagnostic :

#### 1. Vérifier si l'utilisateur a un profil
```bash
# Exécuter le script de diagnostic
python debug_profile.py
```

#### 2. Créer les profils manquants
```bash
# Créer les profils pour tous les utilisateurs
python create_profiles.py
```

#### 3. Vérifier l'upload de photo
1. Aller sur `/profile/`
2. Onglet "📸 Photo de profil"
3. Sélectionner une image (JPG/PNG < 5MB)
4. Cliquer "Mettre à jour la photo"
5. Vérifier le message de succès

#### 4. Vérifier les dossiers
```bash
# Vérifier que les dossiers existent
ls -la media/
ls -la media/avatars/
```

#### 5. Vérifier les URLs media
- Aller sur http://127.0.0.1:8000/media/avatars/
- Devrait afficher la liste des fichiers (ou 404 si vide)

## 🔧 Solutions courantes

### Solution 1 : Profil manquant
**Symptôme** : Erreur "User has no profile"
**Solution** :
```bash
python create_profiles.py
```

### Solution 2 : Dossier media manquant
**Symptôme** : Erreur lors de l'upload
**Solution** :
```bash
mkdir media
mkdir media/avatars
```

### Solution 3 : URLs media non configurées
**Symptôme** : 404 sur les images
**Solution** : Vérifier dans `expense_manager/urls.py` :
```python
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### Solution 4 : Permissions de fichiers
**Symptôme** : Erreur de permissions
**Solution** :
```bash
# Windows
icacls media /grant Everyone:F /T

# Linux/Mac
chmod -R 755 media/
```

### Solution 5 : Pillow non installé
**Symptôme** : Erreur lors du redimensionnement
**Solution** :
```bash
pip install Pillow
```

## 🧪 Test complet

### Test 1 : Créer un nouveau compte avec photo
1. Aller sur `/register/`
2. Remplir le formulaire
3. Ajouter une photo dans "📸 Photo de profil"
4. Créer le compte
5. ✅ Vérifier l'affichage dans la navbar

### Test 2 : Ajouter une photo à un compte existant
1. Se connecter
2. Aller sur `/profile/`
3. Onglet "📸 Photo de profil"
4. Sélectionner une image
5. Cliquer "Mettre à jour la photo"
6. ✅ Vérifier l'affichage immédiat

### Test 3 : Vérifier l'URL directe
1. Après upload, noter l'URL de l'image
2. Ouvrir l'URL directement : http://127.0.0.1:8000/media/avatars/nom_fichier.jpg
3. ✅ L'image doit s'afficher

## 📋 Checklist de vérification

- [ ] Environnement virtuel activé
- [ ] Pillow installé (`pip install Pillow`)
- [ ] Migrations appliquées (`python manage.py migrate`)
- [ ] Dossier `media/avatars/` existe
- [ ] Profils utilisateur créés
- [ ] URLs media configurées
- [ ] DEBUG = True en développement
- [ ] Serveur redémarré après modifications

## 🎯 Debug dans les templates

J'ai ajouté des messages de debug dans les templates :
- **Profil** : Affiche l'URL de l'image ou "Aucune photo"
- **Navbar** : Vérification de l'existence du profil

## 🚀 Commandes rapides

```bash
# 1. Activer l'environnement
venv\Scripts\activate

# 2. Créer les profils manquants
python create_profiles.py

# 3. Redémarrer le serveur
python manage.py runserver

# 4. Tester l'upload
# Aller sur /profile/ et uploader une photo
```

## ✅ Résolution attendue

Après ces étapes, vous devriez voir :
1. ✅ La photo dans le profil utilisateur
2. ✅ La photo miniature dans la navbar
3. ✅ L'URL de l'image affichée pour debug
4. ✅ Les fichiers dans `media/avatars/`

Si le problème persiste, vérifiez les logs du serveur Django pour des erreurs spécifiques.
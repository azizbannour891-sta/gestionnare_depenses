# 🔧 Guide de Dépannage - Photos de Profil

## ✅ Problème résolu : UnboundLocalError

### Erreur corrigée :
```
UnboundLocalError: cannot access local variable 'password_form' where it is not associated with a value
```

### Solution appliquée :
- Initialisation de tous les formulaires au début de la vue `profile`
- Évite les variables non définies dans certains cas de POST

## 🚀 Démarrage rapide

### 1. Activer l'environnement virtuel
```bash
venv\Scripts\activate
```

### 2. Installer Pillow (si pas déjà fait)
```bash
pip install Pillow
```

### 3. Appliquer les migrations
```bash
python manage.py migrate
```

### 4. Démarrer le serveur
```bash
python manage.py runserver
```

## 🐛 Erreurs courantes et solutions

### 1. "No module named 'PIL'"
**Cause** : Pillow n'est pas installé
**Solution** :
```bash
pip install Pillow
```

### 2. "No module named 'django'"
**Cause** : Environnement virtuel pas activé
**Solution** :
```bash
venv\Scripts\activate
pip install Django
```

### 3. "UnboundLocalError: password_form"
**Cause** : Variable non initialisée dans certains cas
**Solution** : ✅ Déjà corrigée dans le code

### 4. Images ne s'affichent pas
**Cause** : Configuration media incorrecte
**Solution** : Vérifier dans `settings.py` :
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### 5. Erreur de migration
**Cause** : Migration pas appliquée
**Solution** :
```bash
python manage.py makemigrations transactions
python manage.py migrate
```

### 6. Erreur de permissions sur les fichiers
**Cause** : Dossier media pas accessible
**Solution** :
- Créer le dossier : `mkdir media\avatars`
- Vérifier les permissions

### 7. Fichier trop volumineux
**Cause** : Image > 5MB
**Solution** : Utiliser une image plus petite ou modifier la limite dans `forms.py`

## 🎯 Test des fonctionnalités

### Test 1 : Inscription avec photo
1. Aller sur http://127.0.0.1:8000/register/
2. Remplir le formulaire
3. Ajouter une photo (JPG/PNG < 5MB)
4. Créer le compte
5. ✅ Vérifier que la photo apparaît dans la navbar

### Test 2 : Gestion du profil
1. Se connecter
2. Cliquer sur l'avatar dans la navbar
3. Aller dans "Mon Profil"
4. Tester l'onglet "📸 Photo de profil"
5. ✅ Ajouter/modifier/supprimer une photo

### Test 3 : Avatar par défaut
1. Créer un compte sans photo
2. ✅ Vérifier l'affichage des initiales dans un cercle coloré

## 📁 Structure des fichiers

```
gestionnaire_depenses/
├── media/
│   └── avatars/          # Photos uploadées
├── static/
│   └── images/
│       └── default-avatar.svg
├── transactions/
│   ├── models.py         # UserProfile
│   ├── forms.py          # Formulaires avec photo
│   ├── views.py          # ✅ Vue profile corrigée
│   └── templates/
└── requirements.txt      # Pillow + Django
```

## 🏆 Fonctionnalités disponibles

- ✅ **Inscription avec photo** : Upload optionnel à l'inscription
- ✅ **Gestion du profil** : Interface complète avec onglets
- ✅ **Avatar dans navbar** : Photo miniature avec nom
- ✅ **Avatar par défaut** : Initiales stylées si pas de photo
- ✅ **Validation sécurisée** : Contrôle type et taille
- ✅ **Redimensionnement** : Optimisation automatique
- ✅ **Interface responsive** : Adaptation mobile/desktop

## 🎉 Tout fonctionne maintenant !

L'erreur `UnboundLocalError` a été corrigée. Vous pouvez maintenant :
1. Créer des comptes avec photos
2. Gérer les profils utilisateur
3. Voir les photos dans la navigation
4. Profiter d'une interface moderne et intuitive

**Prêt à utiliser ! 🚀**
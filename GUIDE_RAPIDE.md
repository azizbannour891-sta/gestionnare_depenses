# 🚀 Guide Rapide - Photos de Profil

## ⚡ Démarrage Rapide

### 1. Activer l'environnement virtuel
```bash
# Dans le dossier du projet
venv\Scripts\activate
```

### 2. Installer Pillow (pour les images)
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

## 🎯 Test des fonctionnalités

### Tester l'inscription avec photo :
1. Aller sur http://127.0.0.1:8000/register/
2. Remplir le formulaire
3. Ajouter une photo dans "📸 Photo de profil"
4. Créer le compte

### Tester la gestion du profil :
1. Se connecter
2. Cliquer sur l'avatar dans la navbar
3. Aller dans "Mon Profil"
4. Utiliser l'onglet "📸 Photo de profil"

## 🔧 Si ça ne marche pas

### Problème : "No module named 'PIL'"
```bash
pip install Pillow
```

### Problème : "No module named 'django'"
```bash
# Activer l'environnement virtuel d'abord
venv\Scripts\activate
# Puis installer Django si nécessaire
pip install Django
```

### Problème : Migration
```bash
python manage.py makemigrations transactions
python manage.py migrate
```

## ✅ Fonctionnalités ajoutées

- ✅ Upload de photo à l'inscription
- ✅ Gestion complète du profil avec photo
- ✅ Avatar dans la navbar
- ✅ Avatar par défaut élégant
- ✅ Redimensionnement automatique
- ✅ Validation des fichiers
- ✅ Interface responsive

Tout est prêt ! 🎉
# transactions/forms.py
"""
Fichier des formulaires Django pour l'application de gestion des dépenses.

Ce fichier contient tous les formulaires utilisés dans l'application :

1. FORMULAIRES DE TRANSACTIONS
   - TransactionForm : Création et modification des transactions
   - Validation des montants et descriptions

2. FORMULAIRES DE GESTION DES TÂCHES
   - TodoForm : Gestion des tâches personnelles
   - Gestion des priorités et échéances

3. FORMULAIRES BUDGÉTAIRES
   - BudgetGoalForm : Définition d'objectifs mensuels
   - Validation des montants et périodes

4. FORMULAIRES UTILISATEUR
   - UserRegistrationForm : Inscription avec photo de profil
   - UserProfileForm : Modification des informations personnelles
   - UserProfileExtendedForm : Gestion du profil étendu (photo, bio, etc.)
   - PasswordChangeCustomForm : Changement de mot de passe

Tous les formulaires incluent :
- Validation côté serveur
- Styling Bootstrap automatique
- Messages d'aide et d'erreur en français
- Validation des fichiers uploadés (taille, format)
"""

# ==================== IMPORTS ====================

# Import des modules Django pour les formulaires
from django import forms  # Module principal pour les formulaires Django
from django.contrib.auth.forms import UserCreationForm  # Formulaire d'inscription Django de base
from django.contrib.auth.models import User  # Modèle utilisateur Django intégré
from .models import Transaction, Todo, BudgetGoal, UserProfile  # Import de nos modèles personnalisés

# ==================== FORMULAIRES DE TRANSACTIONS ====================

class TransactionForm(forms.ModelForm):
    """
    Formulaire pour créer et modifier des transactions financières.
    
    Fonctionnalités :
    - Validation automatique des champs du modèle Transaction
    - Styling Bootstrap intégré pour tous les champs
    - Validation métier personnalisée (montant > 0, description obligatoire pour dépenses)
    - Support des types HTML5 (date, number)
    - Placeholders informatifs pour guider l'utilisateur
    
    Champs inclus :
    - type : Type de transaction (revenu/dépense)
    - amount : Montant en dinars tunisiens (DT)
    - category : Catégorie prédéfinie
    - description : Description textuelle (optionnelle pour revenus, obligatoire pour dépenses)
    - date : Date de la transaction
    
    Validations :
    - Montant strictement positif
    - Description obligatoire pour les dépenses
    - Format de date valide
    """
    # ==================== CONFIGURATION DU FORMULAIRE ====================
    
    class Meta:
        """
        Configuration du formulaire basé sur le modèle Transaction.
        
        Définit quels champs inclure, leurs labels personnalisés,
        et les widgets HTML à utiliser pour chaque champ.
        """
        
        # Spécifie le modèle Django sur lequel ce formulaire est basé
        model = Transaction

        # Liste des champs du modèle à inclure dans le formulaire
        # L'ordre détermine l'ordre d'affichage dans le template
        fields = ['type', 'amount', 'category', 'description', 'date']

        # Dictionnaire pour personnaliser les labels (étiquettes) des champs
        labels = {
            'amount': 'Montant (DT)',  # Précise la devise tunisienne
            'description': 'Description (optionnelle pour les revenus)',  # Indique la règle métier
        }

        # Dictionnaire pour personnaliser les widgets (éléments HTML) des champs
        widgets = {
            # ==================== CHAMP DATE ====================
            'date': forms.DateInput(attrs={
                'type': 'date',           # Type HTML5 pour sélecteur de date natif
                'class': 'form-control'   # Classe Bootstrap pour le styling uniforme
            }),

            # ==================== CHAMP TYPE ====================
            'type': forms.Select(attrs={
                'class': 'form-control',  # Classe Bootstrap pour le styling
                'id': 'id_type'          # ID spécifique pour le JavaScript (validation dynamique)
            }),

            # ==================== CHAMP MONTANT ====================
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',      # Classe Bootstrap pour le styling
                'step': '0.01',              # Permet les valeurs décimales (centimes)
                'min': '0.01',               # Montant minimum autorisé
                'placeholder': 'Montant en DT'  # Texte indicatif dans le champ vide
            }),

            # ==================== CHAMP CATÉGORIE ====================
            'category': forms.Select(attrs={
                'class': 'form-control'   # Classe Bootstrap pour le styling uniforme
            }),

            # ==================== CHAMP DESCRIPTION ====================
            'description': forms.TextInput(attrs={
                'class': 'form-control',  # Classe Bootstrap pour le styling
                'placeholder': 'Description de la transaction (optionnelle pour les revenus)',
                'id': 'id_description'    # ID pour la validation JavaScript dynamique
            }),
        }
    
    # ==================== MÉTHODES DE VALIDATION ====================
    
    def __init__(self, *args, **kwargs):
        """
        Initialisation du formulaire avec personnalisations.
        
        Modifications apportées :
        - Rendre la description optionnelle par défaut
        - Permettre la validation conditionnelle selon le type
        """
        super().__init__(*args, **kwargs)
        
        # Rendre la description optionnelle au niveau du formulaire
        # La validation conditionnelle se fait dans clean()
        self.fields['description'].required = False
    
    def clean(self):
        """
        Validation personnalisée du formulaire.
        
        Règles métier appliquées :
        - Description obligatoire pour les dépenses (traçabilité)
        - Description optionnelle pour les revenus (simplification)
        - Validation croisée entre type et description
        
        Returns:
            dict: Données nettoyées et validées
            
        Raises:
            ValidationError: Si les règles métier ne sont pas respectées
        """
        # Récupérer les données nettoyées par les validateurs de base
        cleaned_data = super().clean()
        
        # Extraire les champs nécessaires pour la validation croisée
        transaction_type = cleaned_data.get('type')
        description = cleaned_data.get('description')
        
        # ==================== VALIDATION MÉTIER ====================
        
        # Règle : Pour les dépenses, la description est obligatoire
        # Justification : Traçabilité et contrôle des sorties d'argent
        if transaction_type == 'expense' and not description:
            raise forms.ValidationError({
                'description': 'La description est obligatoire pour les dépenses.'
            })
        
        # Retourner les données validées
        return cleaned_data


# ==================== FORMULAIRES DE GESTION DES TÂCHES ====================

class TodoForm(forms.ModelForm):
    """
    Formulaire pour créer et modifier des tâches personnelles.
    
    Fonctionnalités :
    - Gestion complète des tâches (titre, description, priorité, échéance)
    - Validation des dates d'échéance
    - Interface utilisateur optimisée avec Bootstrap
    - Support des priorités multiples
    
    Champs inclus :
    - title : Titre de la tâche (obligatoire)
    - description : Description détaillée (optionnelle)
    - priority : Niveau de priorité (faible, normale, haute, urgente)
    - due_date : Date d'échéance (optionnelle)
    
    Utilisé pour :
    - Création de nouvelles tâches
    - Modification de tâches existantes
    - Planification et organisation personnelle
    """
    
    class Meta:
        """Configuration du formulaire basé sur le modèle Todo."""
        
        model = Todo
        fields = ['title', 'description', 'priority', 'due_date']
        
        # ==================== WIDGETS PERSONNALISÉS ====================
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre de la tâche',
                'maxlength': '200'  # Limite de caractères
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,  # Hauteur du textarea
                'placeholder': 'Description détaillée (optionnelle)',
                'maxlength': '1000'  # Limite de caractères
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select'  # Bootstrap 5 class pour les select
            }),
            'due_date': forms.DateInput(attrs={
                'type': 'date',  # Sélecteur de date HTML5
                'class': 'form-control'
            }),
        }
        
        # ==================== LABELS PERSONNALISÉS ====================
        labels = {
            'title': 'Titre',
            'description': 'Description',
            'priority': 'Priorité',
            'due_date': 'Date d\'échéance',
        }


# ==================== FORMULAIRES BUDGÉTAIRES ====================

class BudgetGoalForm(forms.ModelForm):
    """
    Formulaire pour créer et modifier des objectifs budgétaires mensuels.
    
    Fonctionnalités :
    - Définition d'objectifs de revenus et limites de dépenses
    - Sélection de mois et année avec validation
    - Calcul automatique des performances
    - Validation des montants positifs
    
    Champs inclus :
    - month : Mois de l'objectif (sélecteur français)
    - year : Année de l'objectif (validation 2000-2100)
    - income_goal : Objectif de revenus en DT
    - expense_limit : Limite de dépenses en DT
    
    Utilisé pour :
    - Planification budgétaire mensuelle
    - Suivi des objectifs financiers
    - Contrôle des dépenses
    """
    
    # ==================== CHOIX PERSONNALISÉS ====================
    
    # Définir les choix pour le mois en français
    MONTH_CHOICES = [
        (1, 'Janvier'),    (2, 'Février'),   (3, 'Mars'),      (4, 'Avril'),
        (5, 'Mai'),        (6, 'Juin'),      (7, 'Juillet'),   (8, 'Août'),
        (9, 'Septembre'),  (10, 'Octobre'),  (11, 'Novembre'), (12, 'Décembre'),
    ]
    
    # ==================== CHAMPS PERSONNALISÉS ====================
    
    # Champ mois avec sélecteur personnalisé
    month = forms.ChoiceField(
        choices=MONTH_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'  # Bootstrap 5 styling
        }),
        label='Mois',
        help_text='Sélectionnez le mois pour lequel définir l\'objectif'
    )
    
    class Meta:
        """Configuration du formulaire basé sur le modèle BudgetGoal."""
        
        model = BudgetGoal
        fields = ['month', 'year', 'income_goal', 'expense_limit']
        
        # ==================== WIDGETS PERSONNALISÉS ====================
        widgets = {
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 2000,        # Année minimum raisonnable
                'max': 2100,        # Année maximum raisonnable
                'placeholder': '2024'
            }),
            'income_goal': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',     # Précision centimes
                'min': '0',         # Pas de revenus négatifs
                'placeholder': 'Ex: 2000.00'
            }),
            'expense_limit': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',     # Précision centimes
                'min': '0',         # Pas de limites négatives
                'placeholder': 'Ex: 1500.00'
            }),
        }
        
        # ==================== LABELS PERSONNALISÉS ====================
        labels = {
            'year': 'Année',
            'income_goal': 'Objectif de revenus (DT)',
            'expense_limit': 'Limite de dépenses (DT)',
        }
    
    # ==================== MÉTHODES DE VALIDATION ====================
    
    def clean_month(self):
        """
        Validation et conversion du mois sélectionné.
        
        Convertit la valeur string du formulaire en entier
        pour la compatibilité avec le modèle.
        
        Returns:
            int: Numéro du mois (1-12)
        """
        month = self.cleaned_data.get('month')
        return int(month)


class UserRegistrationForm(UserCreationForm):
    """Formulaire d'inscription personnalisé avec photo de profil."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'votre@email.com'
        }),
        label='Adresse email'
    )
    first_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom (optionnel)'
        }),
        label='Prénom'
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom (optionnel)'
        }),
        label='Nom'
    )
    avatar = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        label='Photo de profil (optionnelle)',
        help_text='Formats acceptés: JPG, PNG. Taille max: 5MB'
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom d\'utilisateur'
            }),
        }
        labels = {
            'username': 'Nom d\'utilisateur',
            'password1': 'Mot de passe',
            'password2': 'Confirmation du mot de passe',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnaliser les champs de mot de passe
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirmez le mot de passe'
        })
        # Ajouter des help texts
        self.fields['password1'].help_text = 'Votre mot de passe doit contenir au moins 8 caractères.'
        self.fields['username'].help_text = 'Requis. 150 caractères ou moins. Lettres, chiffres et @/./+/-/_ uniquement.'
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Cette adresse email est déjà utilisée.")
        return email
    
    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar:
            # Vérifier la taille du fichier (5MB max)
            if avatar.size > 5 * 1024 * 1024:
                raise forms.ValidationError("La taille de l'image ne doit pas dépasser 5MB.")
            
            # Vérifier le type de fichier
            if not avatar.content_type.startswith('image/'):
                raise forms.ValidationError("Le fichier doit être une image.")
        
        return avatar


class UserProfileForm(forms.ModelForm):
    """Formulaire pour modifier le profil utilisateur."""
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom d\'utilisateur'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'votre@email.com'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom'
            }),
        }
        labels = {
            'username': 'Nom d\'utilisateur',
            'email': 'Adresse email',
            'first_name': 'Prénom',
            'last_name': 'Nom',
        }


class PasswordChangeCustomForm(forms.Form):
    """Formulaire personnalisé pour changer le mot de passe."""
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe actuel'
        }),
        label='Mot de passe actuel'
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nouveau mot de passe'
        }),
        label='Nouveau mot de passe',
        help_text='Votre mot de passe doit contenir au moins 8 caractères.'
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmez le nouveau mot de passe'
        }),
        label='Confirmation du nouveau mot de passe'
    )


class UserProfileExtendedForm(forms.ModelForm):
    """Formulaire pour le profil utilisateur étendu avec photo."""
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'phone', 'birth_date']
        widgets = {
            'avatar': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Parlez-nous de vous...'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+216 XX XXX XXX'
            }),
            'birth_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
        }
        labels = {
            'avatar': 'Photo de profil',
            'bio': 'Biographie',
            'phone': 'Téléphone',
            'birth_date': 'Date de naissance',
        }
    
    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar:
            # Vérifier la taille du fichier (5MB max)
            if avatar.size > 5 * 1024 * 1024:
                raise forms.ValidationError("La taille de l'image ne doit pas dépasser 5MB.")
            
            # Vérifier le type de fichier
            if not avatar.content_type.startswith('image/'):
                raise forms.ValidationError("Le fichier doit être une image.")
        
        return avatar

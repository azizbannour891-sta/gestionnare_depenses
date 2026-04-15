# ==================== FICHIER MODELS.PY ====================
# Ce fichier contient tous les modèles de données de l'application
# Les modèles définissent la structure de la base de données

# ==================== IMPORTS ====================
from django.db import models                    # Module principal pour les modèles Django
from django.contrib.auth.models import User    # Modèle utilisateur intégré de Django
from django.utils import timezone              # Utilitaires pour les dates/heures
from django.urls import reverse                # Pour générer des URLs
from django.core.validators import MinValueValidator  # Validateur pour montants positifs
import os                                      # Pour la gestion des fichiers

# Import conditionnel de Pillow pour le redimensionnement d'images
try:
    from PIL import Image                      # Bibliothèque de traitement d'images
    PIL_AVAILABLE = True                       # Flag pour savoir si Pillow est disponible
except ImportError:
    PIL_AVAILABLE = False                      # Pillow n'est pas installé


# ==================== MODÈLE TRANSACTION ====================
class Transaction(models.Model):
    """
    Modèle principal pour gérer les transactions financières (revenus et dépenses).
    Chaque transaction appartient à un utilisateur et contient toutes les informations
    nécessaires pour le suivi financier.
    """

    # ==================== CHOIX POUR LE TYPE DE TRANSACTION ====================
    TYPE_CHOICES = [
        ('expense', 'Dépense'),    # Transaction sortante (argent dépensé)
        ('income', 'Revenu'),      # Transaction entrante (argent reçu)
    ]

    # ==================== CHOIX POUR LES CATÉGORIES ====================
    # Catégories prédéfinies avec emojis pour une meilleure UX
    CATEGORY_CHOICES = [
        ('food', '🍕 Nourriture'),           # Alimentation, restaurants, courses
        ('transport', '🚗 Transport'),       # Voiture, essence, transports publics
        ('entertainment', '🎬 Loisirs'),     # Cinéma, sorties, hobbies
        ('housing', '🏠 Logement'),          # Loyer, charges, entretien maison
        ('health', '🏥 Santé'),              # Médecin, pharmacie, assurance santé
        ('shopping', '🛍️ Shopping'),         # Vêtements, accessoires, achats divers
        ('salary', '💰 Salaire'),            # Salaire, primes, revenus du travail
        ('other', '📦 Autre'),               # Catégorie par défaut pour le reste
    ]

    # ==================== CHAMPS DE LA BASE DE DONNÉES ====================

    # Relation avec l'utilisateur (clé étrangère)
    # CASCADE = si l'utilisateur est supprimé, ses transactions le sont aussi
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")

    # Type de transaction (dépense ou revenu)
    type = models.CharField(
        max_length=10, 
        choices=TYPE_CHOICES,
        verbose_name="Type de transaction",
        help_text="Sélectionnez si c'est une dépense ou un revenu"
    )

    # Montant de la transaction avec validation
    # 🔥 IMPORTANT : Le montant doit être strictement positif (> 0.00)
    amount = models.DecimalField(
        max_digits=10,                        # Maximum 10 chiffres au total
        decimal_places=2,                     # 2 chiffres après la virgule (centimes)
        validators=[MinValueValidator(0.01)], # Empêche les montants négatifs ou nuls
        verbose_name="Montant (DT)",
        help_text="Montant en dinars tunisiens (doit être positif)"
    )

    # Catégorie de la transaction
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default='other',
        verbose_name="Catégorie",
        help_text="Catégorie de la transaction"
    )

    # Description optionnelle de la transaction
    description = models.CharField(
        max_length=200, 
        blank=True,                          # Peut être vide dans les formulaires
        null=True,                           # Peut être NULL en base de données
        verbose_name="Description",
        help_text="Description optionnelle de la transaction"
    )

    # Date de la transaction (par défaut = aujourd'hui)
    date = models.DateField(
        default=timezone.now,
        verbose_name="Date de la transaction",
        help_text="Date à laquelle la transaction a eu lieu"
    )

    # Date de création automatique (ne change jamais)
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création",
        help_text="Date et heure de création de l'enregistrement"
    )

    # ==================== MÉTADONNÉES DU MODÈLE ====================
    class Meta:
        ordering = ['-date']                 # Trier par date décroissante (plus récent en premier)
        verbose_name = "Transaction"         # Nom singulier pour l'admin Django
        verbose_name_plural = "Transactions" # Nom pluriel pour l'admin Django

    # ==================== MÉTHODES DU MODÈLE ====================
    
    def __str__(self):
        """
        Représentation textuelle de la transaction.
        Utilisée dans l'admin Django et les templates.
        """
        desc = self.description if self.description else "Sans description"
        return f"{desc} - {self.amount} DT"

    def get_absolute_url(self):
        """
        URL canonique de l'objet.
        Redirige vers la liste des transactions après création/modification.
        """
        return reverse('transaction_list')
    
    def is_expense(self):
        """Retourne True si c'est une dépense."""
        return self.type == 'expense'
    
    def is_income(self):
        """Retourne True si c'est un revenu."""
        return self.type == 'income'
    
    def get_category_display_with_emoji(self):
        """Retourne le nom de la catégorie avec son emoji."""
        return dict(self.CATEGORY_CHOICES).get(self.category, self.category)


# ==================== MODÈLE TODO (LISTE DE TÂCHES) ====================
class Todo(models.Model):
    """
    Modèle pour gérer une liste de tâches (to-do list).
    Permet aux utilisateurs de créer, organiser et suivre leurs tâches
    avec des priorités et des dates d'échéance.
    """
    
    # ==================== CHOIX POUR LES PRIORITÉS ====================
    PRIORITY_CHOICES = [
        ('low', '🟢 Faible'),      # Tâche peu urgente
        ('medium', '🟡 Moyenne'),  # Tâche d'importance normale
        ('high', '🔴 Haute'),      # Tâche urgente/importante
    ]
    
    # ==================== CHAMPS DE LA BASE DE DONNÉES ====================
    
    # Relation avec l'utilisateur propriétaire de la tâche
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name="Utilisateur",
        help_text="Utilisateur propriétaire de cette tâche"
    )
    
    # Titre de la tâche (obligatoire)
    title = models.CharField(
        max_length=200, 
        verbose_name="Titre",
        help_text="Titre court et descriptif de la tâche"
    )
    
    # Description détaillée (optionnelle)
    description = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Description",
        help_text="Description détaillée de la tâche (optionnelle)"
    )
    
    # Statut de completion de la tâche
    completed = models.BooleanField(
        default=False, 
        verbose_name="Terminé",
        help_text="Cochez si la tâche est terminée"
    )
    
    # Niveau de priorité de la tâche
    priority = models.CharField(
        max_length=10, 
        choices=PRIORITY_CHOICES, 
        default='medium', 
        verbose_name="Priorité",
        help_text="Niveau d'importance/urgence de la tâche"
    )
    
    # Date limite pour accomplir la tâche (optionnelle)
    due_date = models.DateField(
        blank=True, 
        null=True, 
        verbose_name="Date d'échéance",
        help_text="Date limite pour accomplir cette tâche (optionnelle)"
    )
    
    # Horodatage de création (automatique)
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    
    # Horodatage de dernière modification (automatique)
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )
    
    # ==================== MÉTADONNÉES DU MODÈLE ====================
    class Meta:
        # Ordre d'affichage : priorité haute d'abord, puis par date d'échéance, puis par création
        ordering = ['-priority', 'due_date', '-created_at']
        verbose_name = "Tâche"
        verbose_name_plural = "Tâches"
    
    # ==================== MÉTHODES DU MODÈLE ====================
    
    def __str__(self):
        """Représentation textuelle avec statut visuel."""
        status = "✓" if self.completed else "○"  # Coche si terminé, cercle vide sinon
        return f"{status} {self.title}"
    
    def is_overdue(self):
        """Retourne True si la tâche est en retard."""
        if self.due_date and not self.completed:
            return self.due_date < timezone.now().date()
        return False
    
    def get_priority_color(self):
        """Retourne une classe CSS selon la priorité."""
        colors = {
            'high': 'text-danger',     # Rouge pour haute priorité
            'medium': 'text-warning',  # Orange pour priorité moyenne
            'low': 'text-success'      # Vert pour faible priorité
        }
        return colors.get(self.priority, 'text-secondary')


# ==================== MODÈLE OBJECTIFS BUDGÉTAIRES ====================
class BudgetGoal(models.Model):
    """
    Modèle pour définir des objectifs budgétaires mensuels.
    Permet aux utilisateurs de fixer des objectifs de revenus et des limites de dépenses
    pour chaque mois, facilitant ainsi le suivi et la planification financière.
    """
    
    # ==================== CHAMPS DE LA BASE DE DONNÉES ====================
    
    # Relation avec l'utilisateur propriétaire de l'objectif
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name="Utilisateur",
        help_text="Utilisateur propriétaire de cet objectif budgétaire"
    )
    
    # Mois concerné par l'objectif (1-12)
    month = models.IntegerField(
        verbose_name="Mois (1-12)",
        help_text="Mois concerné par l'objectif (1=Janvier, 12=Décembre)"
    )
    
    # Année concernée par l'objectif
    year = models.IntegerField(
        verbose_name="Année",
        help_text="Année concernée par l'objectif budgétaire"
    )
    
    # Objectif de revenus pour le mois
    income_goal = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0, 
        verbose_name="Objectif de revenus (DT)",
        help_text="Montant de revenus visé pour ce mois"
    )
    
    # Limite de dépenses pour le mois
    expense_limit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0, 
        verbose_name="Limite de dépenses (DT)",
        help_text="Montant maximum de dépenses autorisé pour ce mois"
    )
    
    # Horodatage de création
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    
    # Horodatage de dernière modification
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )
    
    # ==================== MÉTADONNÉES DU MODÈLE ====================
    class Meta:
        # Trier par année et mois décroissants (plus récent en premier)
        ordering = ['-year', '-month']
        
        # Un utilisateur ne peut avoir qu'un seul objectif par mois/année
        unique_together = ['user', 'month', 'year']
        
        verbose_name = "Objectif budgétaire"
        verbose_name_plural = "Objectifs budgétaires"
    
    # ==================== MÉTHODES DU MODÈLE ====================
    
    def __str__(self):
        """Représentation textuelle avec le nom du mois en français."""
        month_names = {
            1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
            5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
            9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
        }
        month_name = month_names.get(self.month, f'Mois {self.month}')
        return f"Objectif {month_name} {self.year}"
    
    def get_month_name(self):
        """Retourne le nom du mois en français."""
        month_names = {
            1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
            5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
            9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
        }
        return month_names.get(self.month, f'Mois {self.month}')
    
    def calculate_savings_goal(self):
        """Calcule l'objectif d'épargne (revenus - dépenses)."""
        return self.income_goal - self.expense_limit


# ==================== MODÈLE PROFIL UTILISATEUR ====================
class UserProfile(models.Model):
    """
    Modèle pour étendre les informations du profil utilisateur.
    Ajoute des champs personnalisés comme la photo de profil, biographie,
    téléphone et date de naissance au modèle User de Django.
    
    Relation OneToOne avec User = chaque utilisateur a exactement un profil.
    """
    
    # ==================== CHAMPS DE LA BASE DE DONNÉES ====================
    
    # Relation OneToOne avec le modèle User de Django
    # related_name='profile' permet d'accéder au profil via user.profile
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name="Utilisateur",
        help_text="Utilisateur associé à ce profil"
    )
    
    # Photo de profil (avatar)
    avatar = models.ImageField(
        upload_to='avatars/',                    # Dossier de stockage dans MEDIA_ROOT
        blank=True,                              # Peut être vide dans les formulaires
        null=True,                               # Peut être NULL en base de données
        verbose_name="Photo de profil",
        help_text="Formats acceptés: JPG, PNG. Taille max: 5MB"
    )
    
    # Biographie/description personnelle
    bio = models.TextField(
        max_length=500,                          # Limite à 500 caractères
        blank=True,
        null=True,
        verbose_name="Biographie",
        help_text="Parlez-nous de vous (optionnel)"
    )
    
    # Numéro de téléphone
    phone = models.CharField(
        max_length=20,                           # Assez long pour les formats internationaux
        blank=True,
        null=True,
        verbose_name="Téléphone",
        help_text="Numéro de téléphone (optionnel)"
    )
    
    # Date de naissance
    birth_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date de naissance",
        help_text="Votre date de naissance (optionnelle)"
    )
    
    # Horodatages automatiques
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création du profil"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification du profil"
    )
    
    # ==================== MÉTADONNÉES DU MODÈLE ====================
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"
    
    # ==================== MÉTHODES DU MODÈLE ====================
    
    def __str__(self):
        """Représentation textuelle du profil."""
        return f"Profil de {self.user.username}"
    
    def save(self, *args, **kwargs):
        """
        Méthode de sauvegarde personnalisée.
        Redimensionne automatiquement l'avatar s'il est trop grand.
        """
        # Sauvegarder d'abord l'objet
        super().save(*args, **kwargs)
        
        # Redimensionner l'image si elle est trop grande (seulement si Pillow est disponible)
        if self.avatar and PIL_AVAILABLE:
            try:
                # Ouvrir l'image avec Pillow
                img = Image.open(self.avatar.path)
                
                # Redimensionner si l'image est plus grande que 300x300 pixels
                if img.height > 300 or img.width > 300:
                    output_size = (300, 300)           # Taille cible
                    img.thumbnail(output_size)         # Redimensionner en gardant les proportions
                    img.save(self.avatar.path)         # Sauvegarder par-dessus l'original
            except Exception as e:
                # En cas d'erreur (fichier corrompu, etc.), on continue sans redimensionner
                # Cela évite de bloquer la sauvegarde du profil
                pass
    
    def get_avatar_url(self):
        """
        Retourne l'URL de l'avatar ou une image par défaut.
        Utilisée dans les templates pour afficher la photo de profil.
        """
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url                     # URL de l'image uploadée
        return '/static/images/default-avatar.svg'     # Image par défaut si pas d'avatar
    
    def delete_avatar(self):
        """
        Supprime le fichier avatar du système de fichiers et de la base de données.
        Méthode sécurisée qui gère les erreurs de fichiers.
        """
        if self.avatar:
            try:
                # Supprimer le fichier physique s'il existe
                if hasattr(self.avatar, 'path') and os.path.isfile(self.avatar.path):
                    os.remove(self.avatar.path)
            except Exception as e:
                # En cas d'erreur (fichier déjà supprimé, permissions, etc.)
                # on continue quand même pour nettoyer la base de données
                pass
            finally:
                # Nettoyer la référence dans la base de données
                self.avatar.delete(save=False)         # Supprimer sans sauvegarder encore
                self.avatar = None                     # Remettre le champ à None
                self.save()                            # Sauvegarder les changements
    
    def get_age(self):
        """Calcule l'âge de l'utilisateur si la date de naissance est renseignée."""
        if self.birth_date:
            today = timezone.now().date()
            age = today.year - self.birth_date.year
            # Ajuster si l'anniversaire n'est pas encore passé cette année
            if today < self.birth_date.replace(year=today.year):
                age -= 1
            return age
        return None
    
    def has_complete_profile(self):
        """Retourne True si le profil est complet (tous les champs remplis)."""
        return all([
            self.user.first_name,
            self.user.last_name,
            self.user.email,
            self.bio,
            self.phone,
            self.birth_date
        ])


# ==================== SIGNAUX DJANGO ====================
# Les signaux permettent d'exécuter du code automatiquement lors d'événements
# Ici, on crée automatiquement un profil quand un utilisateur est créé

from django.db.models.signals import post_save  # Signal envoyé après sauvegarde
from django.dispatch import receiver             # Décorateur pour connecter les signaux

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal pour créer automatiquement un profil utilisateur lors de l'inscription.
    
    Paramètres:
    - sender: Le modèle qui a envoyé le signal (User)
    - instance: L'instance de User qui vient d'être sauvegardée
    - created: True si l'objet vient d'être créé, False si c'est une mise à jour
    - **kwargs: Autres paramètres du signal
    """
    if created:  # Seulement lors de la création d'un nouvel utilisateur
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Signal pour s'assurer qu'un profil existe toujours pour chaque utilisateur.
    
    Cette fonction de sécurité crée un profil si il n'en existe pas,
    utile pour les utilisateurs créés avant l'implémentation des profils.
    """
    if hasattr(instance, 'profile'):
        # Si le profil existe, le sauvegarder
        instance.profile.save()
    else:
        # Si le profil n'existe pas, le créer
        UserProfile.objects.create(user=instance)
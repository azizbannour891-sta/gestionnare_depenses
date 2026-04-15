# transactions/admin.py

# Import des modules Django pour l'administration
from django.contrib import admin  # Module d'administration de Django
from .models import Transaction, Todo, BudgetGoal  # Import des modèles


# Décorateur qui enregistre le modèle Transaction avec sa configuration d'admin personnalisée
@admin.register(Transaction)
# Définition de la classe de configuration pour l'interface d'admin des Transactions
class TransactionAdmin(admin.ModelAdmin):
    # ==================== CONFIGURATION DE L'AFFICHAGE DE LA LISTE ====================

    # list_display : Définit les colonnes affichées dans la liste des transactions
    list_display = [
        'description',  # Colonne 1 : Description de la transaction
        'amount',  # Colonne 2 : Montant de la transaction
        'type',  # Colonne 3 : Type (dépense/revenu)
        'category',  # Colonne 4 : Catégorie (nourriture, transport...)
        'date',  # Colonne 5 : Date de la transaction
        'user'  # Colonne 6 : Utilisateur propriétaire
    ]

    # ==================== CONFIGURATION DES FILTRES ====================

    # list_filter : Ajoute des filtres dans la sidebar pour filtrer la liste
    list_filter = [
        'type',  # Filtre par type (dépense/revenu)
        'category',  # Filtre par catégorie (nourriture, transport...)
        'date',  # Filtre par date (hier, cette semaine, ce mois...)
        'user'  # Filtre par utilisateur
    ]

    # ==================== CONFIGURATION DE LA RECHERCHE ====================

    # search_fields : Active la barre de recherche et définit les champs recherchables
    search_fields = [
        'description'  # Permet de rechercher dans les descriptions des transactions
    ]

    # ==================== CONFIGURATION DE LA NAVIGATION PAR DATE ====================

    # date_hierarchy : Ajoute une navigation hiérarchique par date au-dessus de la liste
    date_hierarchy = 'date'  # Permet de naviguer par année → mois → jour


@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'completed', 'priority', 'due_date', 'created_at']
    list_filter = ['completed', 'priority', 'created_at', 'due_date']
    search_fields = ['title', 'description']
    date_hierarchy = 'created_at'


@admin.register(BudgetGoal)
class BudgetGoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'month', 'year', 'income_goal', 'expense_limit', 'created_at']
    list_filter = ['year', 'month', 'created_at']
    search_fields = ['user__username']

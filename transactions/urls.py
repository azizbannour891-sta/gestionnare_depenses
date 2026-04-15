# transactions/urls.py

# Import des modules Django pour la configuration des URLs
from django.urls import path  # Fonction pour définir les routes URL
from . import views  # Import des vues depuis le module courant (dossier transactions)

# Liste des patterns d'URLs spécifiques à l'application transactions
# Ces URLs seront accessibles sous la racine du projet (incluses dans le urls.py principal)
urlpatterns = [
    # URL pour la liste des transactions (page d'accueil de l'application)
    # - Chemin : racine '' (http://127.0.0.1:8000/)
    # - Vue : views.transaction_list (fonction dans views.py)
    # - Nom : 'transaction_list' (utilisé dans les templates avec {% url %})
    path('', views.transaction_list, name='transaction_list'),

    # URL pour ajouter une nouvelle transaction
    # - Chemin : 'add/' (http://127.0.0.1:8000/add/)
    # - Vue : views.add_transaction (fonction dans views.py)
    # - Nom : 'add_transaction'
    path('add/', views.add_transaction, name='add_transaction'),

    # URL pour modifier une transaction existante
    # - Chemin : 'edit/<int:pk>/' (http://127.0.0.1:8000/edit/1/)
    # - <int:pk> : paramètre dynamique de type entier (primary key)
    # - pk sera passé comme argument à la vue edit_transaction
    # - Vue : views.edit_transaction (fonction dans views.py)
    # - Nom : 'edit_transaction'
    path('edit/<int:pk>/', views.edit_transaction, name='edit_transaction'),

    # URL pour supprimer une transaction
    # - Chemin : 'delete/<int:pk>/' (http://127.0.0.1:8000/delete/1/)
    # - <int:pk> : paramètre dynamique (primary key de la transaction à supprimer)
    # - Vue : views.delete_transaction (fonction dans views.py)
    # - Nom : 'delete_transaction'
    path('delete/<int:pk>/', views.delete_transaction, name='delete_transaction'),

    # URL pour le tableau de bord avec statistiques
    # - Chemin : 'dashboard/' (http://127.0.0.1:8000/dashboard/)
    # - Vue : views.dashboard (fonction dans views.py)
    # - Nom : 'dashboard'
    path('dashboard/', views.dashboard, name='dashboard'),

    # URL pour la consultation mensuelle des transactions
    # - Chemin : 'monthly/' (http://127.0.0.1:8000/monthly/)
    # - Vue : views.monthly_view (fonction dans views.py)
    # - Nom : 'monthly_view'
    path('monthly/', views.monthly_view, name='monthly_view'),

    # URLs pour la to-do list
    path('todos/', views.todo_list, name='todo_list'),
    path('todos/add/', views.add_todo, name='add_todo'),
    path('todos/toggle/<int:pk>/', views.toggle_todo, name='toggle_todo'),
    path('todos/delete/<int:pk>/', views.delete_todo, name='delete_todo'),

    # URLs pour les objectifs budgétaires
    path('budget-goals/', views.budget_goals, name='budget_goals'),
    path('budget-goals/add/', views.add_budget_goal, name='add_budget_goal'),
    path('budget-goals/delete/<int:pk>/', views.delete_budget_goal, name='delete_budget_goal'),

    # URLs pour les nouvelles fonctionnalités
    path('export-csv/', views.export_transactions_csv, name='export_csv'),
    path('trends/', views.trends_analysis, name='trends_analysis'),
    path('statistics/', views.advanced_statistics, name='advanced_statistics'),
    
    # URLs pour l'inscription et le profil
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
]

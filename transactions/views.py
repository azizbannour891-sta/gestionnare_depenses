# transactions/views.py
"""
Fichier des vues Django pour l'application de gestion des dépenses.

Ce fichier contient toutes les vues (fonctions de traitement des requêtes HTTP) 
pour l'application transactions. Les vues sont organisées par fonctionnalité :

1. GESTION DES TRANSACTIONS
   - Affichage, ajout, modification, suppression des transactions
   - Filtrage et recherche des transactions
   - Export CSV des données

2. TABLEAU DE BORD ET STATISTIQUES
   - Vue d'ensemble des finances
   - Analyse des tendances mensuelles
   - Statistiques avancées avec graphiques

3. CONSULTATION MENSUELLE
   - Vue détaillée par mois/année
   - Comparaison des revenus et dépenses

4. GESTION DES UTILISATEURS
   - Inscription avec photo de profil
   - Gestion du profil utilisateur
   - Changement de mot de passe

5. TO-DO LIST
   - Gestion des tâches personnelles
   - Suivi des priorités et échéances

6. OBJECTIFS BUDGÉTAIRES
   - Définition d'objectifs mensuels
   - Suivi des performances budgétaires

Toutes les vues nécessitant une authentification utilisent le décorateur @login_required.
Les messages d'information utilisent le système de messages Django pour informer l'utilisateur.
"""

# ==================== IMPORTS ====================

# Imports Django pour les vues et redirections
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required  # Décorateur pour protéger les vues
from django.contrib.auth import logout, login, update_session_auth_hash  # Fonctions d'authentification
from django.db.models import Sum, Count, Avg  # Fonctions d'agrégation pour les calculs
from django.db.models.functions import ExtractYear, ExtractMonth, TruncMonth  # Fonctions de date
from django.contrib import messages  # Système de messages pour l'utilisateur
from django.http import JsonResponse, HttpResponse  # Réponses HTTP spécialisées
from django.utils import timezone  # Gestion des fuseaux horaires
from datetime import datetime, date, timedelta  # Manipulation des dates
from calendar import month_name, monthrange  # Utilitaires pour les calendriers
import csv  # Export CSV

# Imports des modèles et formulaires de l'application
from .models import Transaction, Todo, BudgetGoal  # Modèles de données
from .forms import (TransactionForm, TodoForm, BudgetGoalForm, 
                   UserRegistrationForm, UserProfileForm, 
                   PasswordChangeCustomForm, UserProfileExtendedForm)  # Formulaires personnalisés
from django.contrib.auth.forms import PasswordChangeForm  # Formulaire Django pour mot de passe

# ==================== VUES POUR LES TRANSACTIONS ====================


@login_required
def transaction_list(request):
    """
    Vue principale pour afficher la liste des transactions de l'utilisateur.
    
    Fonctionnalités :
    - Affichage paginé des transactions
    - Filtrage par type (revenus/dépenses), catégorie et recherche textuelle
    - Calcul automatique des totaux et du solde
    - Tri chronologique (plus récentes en premier)
    
    Paramètres GET acceptés :
    - search : recherche dans les descriptions
    - type : filtrage par type (income/expense)
    - category : filtrage par catégorie
    
    Retourne :
    - Template avec la liste filtrée des transactions
    - Résumé financier (revenus, dépenses, solde)
    - Options de filtrage pour l'interface
    """
    # Récupérer toutes les transactions de l'utilisateur connecté
    transactions = Transaction.objects.filter(user=request.user)
    
    # ==================== GESTION DES FILTRES ====================
    
    # Récupération des paramètres de filtrage depuis l'URL
    search_query = request.GET.get('search', '')  # Recherche textuelle dans les descriptions
    filter_type = request.GET.get('type', '')     # Filtrage par type (income/expense)
    filter_category = request.GET.get('category', '')  # Filtrage par catégorie
    
    # Application des filtres si ils sont fournis
    if search_query:
        # Recherche insensible à la casse dans les descriptions
        transactions = transactions.filter(description__icontains=search_query)
    
    if filter_type:
        # Filtrage par type de transaction
        transactions = transactions.filter(type=filter_type)
    
    if filter_category:
        # Filtrage par catégorie de transaction
        transactions = transactions.filter(category=filter_category)
    
    # Tri des transactions par date décroissante (plus récentes en premier)
    # En cas d'égalité de date, tri par date de création
    transactions = transactions.order_by('-date', '-created_at')

    # ==================== CALCULS FINANCIERS ====================
    
    # Calculer les totaux sur TOUTES les transactions (pas seulement les filtrées)
    # Ceci permet d'avoir un résumé global même avec des filtres actifs
    all_transactions = Transaction.objects.filter(user=request.user)
    
    # Calcul du total des revenus
    total_income = all_transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calcul du total des dépenses
    total_expense = all_transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calcul du solde (revenus - dépenses)
    balance = total_income - total_expense

    # ==================== PRÉPARATION DU CONTEXTE ====================
    
    # Dictionnaire contenant toutes les données à passer au template
    context = {
        'transactions': transactions,           # Transactions filtrées pour l'affichage
        'total_income': total_income,          # Total des revenus
        'total_expense': total_expense,        # Total des dépenses
        'balance': balance,                    # Solde calculé
        'search_query': search_query,          # Valeur de recherche pour maintenir dans le formulaire
        'filter_type': filter_type,            # Type sélectionné pour maintenir dans le formulaire
        'filter_category': filter_category,    # Catégorie sélectionnée pour maintenir dans le formulaire
        'type_choices': Transaction.TYPE_CHOICES,      # Choix disponibles pour le type
        'category_choices': Transaction.CATEGORY_CHOICES,  # Choix disponibles pour les catégories
    }
    
    # Rendu du template avec le contexte
    return render(request, 'transactions/transaction_list.html', context)


@login_required
def add_transaction(request):
    """
    Vue pour ajouter une nouvelle transaction.
    
    Fonctionnalités :
    - Validation du formulaire de transaction
    - Vérification que le montant est positif
    - Pré-remplissage de la date si appelée depuis la vue mensuelle
    - Redirection intelligente après ajout
    - Association automatique à l'utilisateur connecté
    
    Paramètres GET/POST acceptés :
    - month, year : pour pré-remplir la date et rediriger vers la vue mensuelle
    - redirect_month, redirect_year : paramètres de redirection
    
    Validations :
    - Montant > 0 DT obligatoire
    - Description obligatoire pour les dépenses (géré dans le formulaire)
    - Tous les champs requis selon le modèle
    """
    
    # ==================== TRAITEMENT POST (SOUMISSION DU FORMULAIRE) ====================
    
    if request.method == 'POST':
        # Créer le formulaire avec les données soumises
        form = TransactionForm(request.POST)
        
        if form.is_valid():
            # Sauvegarder sans commit pour pouvoir modifier avant l'insertion en base
            transaction = form.save(commit=False)
            
            # Associer la transaction à l'utilisateur connecté
            # SÉCURITÉ : Empêche qu'un utilisateur crée des transactions pour un autre
            transaction.user = request.user

            # ==================== VALIDATION MÉTIER ====================
            
            # Vérification que le montant est strictement positif
            if transaction.amount <= 0:
                messages.error(request, "Le montant doit être supérieur à 0 DT.")
                return render(request, 'transactions/add_transaction.html', {'form': form})

            # Sauvegarder la transaction en base de données
            transaction.save()
            
            # Message de confirmation pour l'utilisateur
            messages.success(request, f"Transaction de {transaction.amount} DT ajoutée avec succès!")
            
            # ==================== REDIRECTION INTELLIGENTE ====================
            
            # Récupérer les paramètres de redirection (depuis GET ou POST)
            month = request.GET.get('month') or request.POST.get('redirect_month')
            year = request.GET.get('year') or request.POST.get('redirect_year')
            
            # Si appelée depuis la vue mensuelle, y retourner
            if month and year:
                return redirect(f'/monthly/?month={month}&year={year}')
            
            # Sinon, retourner à la liste des transactions
            return redirect('transaction_list')
    
    # ==================== TRAITEMENT GET (AFFICHAGE DU FORMULAIRE) ====================
    
    else:
        # Récupérer les paramètres pour pré-remplir le formulaire
        month = request.GET.get('month')
        year = request.GET.get('year')
        initial_data = {}
        
        # Pré-remplir la date si mois et année sont fournis
        if month and year:
            try:
                month_int = int(month)
                year_int = int(year)
                
                # Validation des valeurs
                if 1 <= month_int <= 12 and 2000 <= year_int <= 2100:
                    # Créer une date au premier jour du mois sélectionné
                    initial_date = date(year_int, month_int, 1)
                    initial_data['date'] = initial_date
                    
            except (ValueError, TypeError):
                # Ignorer les valeurs invalides
                pass
        
        # Créer le formulaire avec les données initiales
        form = TransactionForm(initial=initial_data)

    # ==================== RENDU DU TEMPLATE ====================
    
    return render(request, 'transactions/add_transaction.html', {
        'form': form,
        'selected_month': month,  # Pour maintenir la sélection dans l'interface
        'selected_year': year,    # Pour maintenir la sélection dans l'interface
    })


@login_required
def edit_transaction(request, pk):
    """
    Vue pour modifier une transaction existante.
    
    Fonctionnalités :
    - Récupération sécurisée de la transaction (vérification propriétaire)
    - Pré-remplissage du formulaire avec les données existantes
    - Validation des modifications
    - Vérification que le montant reste positif
    
    Paramètres :
    - pk : clé primaire de la transaction à modifier
    
    Sécurité :
    - Vérification que la transaction appartient à l'utilisateur connecté
    - Protection contre la modification de transactions d'autres utilisateurs
    
    Validations :
    - Mêmes validations que pour l'ajout (montant > 0, etc.)
    """
    
    # ==================== RÉCUPÉRATION SÉCURISÉE ====================
    
    # Récupérer la transaction OU retourner 404 si :
    # - La transaction n'existe pas (pk invalide)
    # - La transaction n'appartient pas à l'utilisateur connecté (sécurité)
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)

    # ==================== TRAITEMENT POST (MODIFICATION) ====================
    
    if request.method == 'POST':
        # Créer le formulaire avec les nouvelles données ET l'instance existante
        form = TransactionForm(request.POST, instance=transaction)
        
        if form.is_valid():
            # Sauvegarder sans commit pour validation supplémentaire
            updated_transaction = form.save(commit=False)

            # ==================== VALIDATION MÉTIER ====================
            
            # Vérification que le nouveau montant est positif
            if updated_transaction.amount <= 0:
                messages.error(request, "Le montant doit être supérieur à 0 DT.")
                return render(request, 'transactions/edit_transaction.html', {
                    'form': form,
                    'transaction': transaction  # Transaction originale pour l'affichage
                })

            # Sauvegarder les modifications en base
            updated_transaction.save()
            
            # Message de confirmation
            messages.success(request, f"Transaction de {updated_transaction.amount} DT modifiée avec succès!")
            
            # Redirection vers la liste des transactions
            return redirect('transaction_list')
    
    # ==================== TRAITEMENT GET (AFFICHAGE DU FORMULAIRE) ====================
    
    else:
        # Créer le formulaire pré-rempli avec les données de la transaction
        form = TransactionForm(instance=transaction)

    # ==================== RENDU DU TEMPLATE ====================
    
    return render(request, 'transactions/edit_transaction.html', {
        'form': form,                # Formulaire (vide ou avec erreurs)
        'transaction': transaction   # Transaction originale pour l'affichage
    })


@login_required
def delete_transaction(request, pk):
    """
    Vue pour supprimer une transaction.
    
    Fonctionnalités :
    - Suppression sécurisée avec vérification de propriété
    - Support des requêtes AJAX pour suppression via modal
    - Page de confirmation pour les requêtes classiques
    - Messages informatifs selon le type de transaction
    
    Paramètres :
    - pk : clé primaire de la transaction à supprimer
    
    Méthodes supportées :
    - GET : Affiche la page de confirmation
    - POST : Effectue la suppression
    
    Réponses :
    - AJAX : JSON avec statut et message
    - Classique : Redirection avec message flash
    
    Sécurité :
    - Vérification que la transaction appartient à l'utilisateur
    """
    
    # ==================== RÉCUPÉRATION SÉCURISÉE ====================
    
    # Récupérer la transaction avec vérification de propriété
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)

    # ==================== TRAITEMENT POST (SUPPRESSION) ====================
    
    if request.method == 'POST':
        # Sauvegarder les informations avant suppression pour les messages
        amount = transaction.amount
        type_str = "revenu" if transaction.type == 'income' else "dépense"
        
        # Supprimer la transaction de la base de données
        transaction.delete()

        # ==================== GESTION DES RÉPONSES ====================
        
        # Vérifier si c'est une requête AJAX (suppression via modal JavaScript)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            # Retourner une réponse JSON pour le JavaScript
            return JsonResponse({
                'success': True,
                'message': f'Transaction {type_str} de {amount} DT supprimée.',
                'id': pk  # ID pour permettre la suppression de l'élément DOM
            })

        # Pour les requêtes classiques, utiliser le système de messages Django
        messages.success(request, f'Transaction {type_str} de {amount} DT supprimée avec succès!')
        return redirect('transaction_list')

    # ==================== TRAITEMENT GET (PAGE DE CONFIRMATION) ====================
    
    # Afficher la page de confirmation avant suppression
    return render(request, 'transactions/delete_transaction.html', {
        'transaction': transaction
    })


# ==================== VUES POUR LE TABLEAU DE BORD ====================

@login_required
def dashboard(request):
    """
    Vue principale du tableau de bord financier.
    
    Fonctionnalités :
    - Vue d'ensemble des finances personnelles
    - Calcul automatique des totaux et du solde
    - Répartition des dépenses et revenus par catégorie avec pourcentages
    - Affichage des dernières transactions
    - Graphiques et statistiques visuelles
    
    Calculs effectués :
    - Total des revenus et dépenses
    - Solde global (revenus - dépenses)
    - Pourcentages par catégorie pour chaque type
    - Top 5 des dernières transactions
    
    Données pour graphiques :
    - Répartition par catégorie (camembert)
    - Évolution temporelle (si implémentée)
    """
    
    # ==================== RÉCUPÉRATION DES DONNÉES ====================
    
    # Récupérer toutes les transactions de l'utilisateur
    transactions = Transaction.objects.filter(user=request.user)

    # ==================== CALCULS FINANCIERS GLOBAUX ====================
    
    # Calcul du total des revenus
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calcul du total des dépenses
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calcul du solde (différence revenus - dépenses)
    balance = total_income - total_expense

    # ==================== ANALYSE PAR CATÉGORIE - DÉPENSES ====================
    
    # Grouper les dépenses par catégorie et calculer les totaux
    expenses_by_category = list(transactions.filter(type='expense').values(
        'category'  # Grouper par catégorie
    ).annotate(
        total=Sum('amount')  # Sommer les montants par catégorie
    ).order_by('-total'))  # Trier par montant décroissant
    
    # Calculer les pourcentages pour chaque catégorie de dépense
    for item in expenses_by_category:
        if total_expense > 0:
            # Calcul du pourcentage avec arrondi à 1 décimale
            item['percentage'] = round((float(item['total']) / float(total_expense)) * 100, 1)
        else:
            # Éviter la division par zéro
            item['percentage'] = 0

    # ==================== ANALYSE PAR CATÉGORIE - REVENUS ====================
    
    # Grouper les revenus par catégorie et calculer les totaux
    income_by_category = list(transactions.filter(type='income').values(
        'category'  # Grouper par catégorie
    ).annotate(
        total=Sum('amount')  # Sommer les montants par catégorie
    ).order_by('-total'))  # Trier par montant décroissant
    
    # Calculer les pourcentages pour chaque catégorie de revenu
    for item in income_by_category:
        if total_income > 0:
            # Calcul du pourcentage avec arrondi à 1 décimale
            item['percentage'] = round((float(item['total']) / float(total_income)) * 100, 1)
        else:
            # Éviter la division par zéro
            item['percentage'] = 0

    # ==================== TRANSACTIONS RÉCENTES ====================
    
    # Récupérer les 5 dernières transactions pour l'aperçu
    recent_transactions = transactions.order_by('-date', '-created_at')[:5]

    # ==================== PRÉPARATION DU CONTEXTE ====================
    
    context = {
        'total_income': total_income,                    # Total des revenus
        'total_expense': total_expense,                  # Total des dépenses
        'balance': balance,                              # Solde calculé
        'expenses_by_category': expenses_by_category,    # Dépenses par catégorie avec %
        'income_by_category': income_by_category,        # Revenus par catégorie avec %
        'recent_transactions': recent_transactions,      # 5 dernières transactions
        'category_choices': Transaction.CATEGORY_CHOICES, # Choix pour les légendes
    }
    
    return render(request, 'transactions/dashboard.html', context)


# Vue supplémentaire pour les statistiques détaillées
@login_required
def statistics(request):
    """Affiche des statistiques détaillées sur les transactions."""
    transactions = Transaction.objects.filter(user=request.user)

    # Statistiques mensuelles
    from django.db.models.functions import TruncMonth
    monthly_stats = transactions.annotate(
        month=TruncMonth('date')
    ).values('month', 'type').annotate(
        total=Sum('amount')
    ).order_by('-month')

    context = {
        'monthly_stats': monthly_stats,
        'total_transactions': transactions.count(),
    }
    return render(request, 'transactions/statistics.html', context)


@login_required
def monthly_view(request):
    """Affiche les dépenses et revenus pour un mois spécifique."""
    # Récupérer le mois et l'année depuis les paramètres GET
    current_date = timezone.now().date()
    selected_year = request.GET.get('year', current_date.year)
    selected_month = request.GET.get('month', current_date.month)
    
    try:
        selected_year = int(selected_year)
        selected_month = int(selected_month)
        
        # Validation des valeurs
        if not (1 <= selected_month <= 12):
            selected_month = current_date.month
        if selected_year < 2000 or selected_year > 2100:
            selected_year = current_date.year
            
    except (ValueError, TypeError):
        selected_year = current_date.year
        selected_month = current_date.month
    
    # Filtrer les transactions pour le mois et l'année sélectionnés
    # Utilisation d'une plage de dates pour éviter les problèmes de FieldError
    start_date = date(selected_year, selected_month, 1)
    # Calculer le dernier jour du mois
    last_day = monthrange(selected_year, selected_month)[1]
    end_date = date(selected_year, selected_month, last_day)
    
    transactions = Transaction.objects.filter(
        user=request.user,
        date__gte=start_date,
        date__lte=end_date
    ).order_by('-date', '-created_at')
    
    # Séparer les revenus et les dépenses
    incomes = transactions.filter(type='income')
    expenses = transactions.filter(type='expense')
    
    # Calculer les totaux
    total_income = incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense
    
    # Obtenir toutes les années disponibles pour le sélecteur
    available_years = Transaction.objects.filter(
        user=request.user
    ).annotate(
        year=ExtractYear('date')
    ).values_list('year', flat=True).distinct().order_by('-year')
    years_list = list(available_years)
    
    # Si aucune transaction, ajouter l'année actuelle
    if not years_list:
        years_list = [current_date.year]
    elif current_date.year not in years_list:
        years_list.insert(0, current_date.year)
    
    # Nom du mois en français
    month_names_fr = {
        1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
        5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
        9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
    }
    
    context = {
        'transactions': transactions,
        'incomes': incomes,
        'expenses': expenses,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'selected_year': selected_year,
        'selected_month': selected_month,
        'month_name': month_names_fr[selected_month],
        'years_list': years_list,
        'month_names_fr': month_names_fr,
        'current_date': current_date,
    }
    
    return render(request, 'transactions/monthly_view.html', context)


def logout_view(request):
    """Vue personnalisée pour la déconnexion qui redirige vers login."""
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')


# ==================== INSCRIPTION ET PROFIL ====================

def register(request):
    """Vue pour l'inscription d'un nouvel utilisateur."""
    if request.user.is_authenticated:
        return redirect('transaction_list')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Connecter automatiquement l'utilisateur après l'inscription
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! Votre compte a été créé avec succès.')
            return redirect('transaction_list')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'transactions/register.html', {'form': form})


@login_required
def profile(request):
    """Affiche et permet de modifier le profil utilisateur."""
    user = request.user
    
    # Statistiques de l'utilisateur
    transactions = Transaction.objects.filter(user=user)
    total_transactions = transactions.count()
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    todos_count = Todo.objects.filter(user=user).count()
    completed_todos = Todo.objects.filter(user=user, completed=True).count()
    
    context = {
        'user': user,
        'total_transactions': total_transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'todos_count': todos_count,
        'completed_todos': completed_todos,
    }
    
    return render(request, 'transactions/profile.html', context)


@login_required
def edit_profile(request):
    """Modifie les informations du profil utilisateur."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            # Vérifier si l'email a changé et s'il n'est pas déjà utilisé
            email = form.cleaned_data.get('email')
            if email != request.user.email:
                from django.contrib.auth.models import User
                if User.objects.filter(email=email).exclude(pk=request.user.pk).exists():
                    messages.error(request, 'Cette adresse email est déjà utilisée.')
                    return render(request, 'transactions/edit_profile.html', {'form': form})
            
            form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès.')
            return redirect('profile')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'transactions/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    """Change le mot de passe de l'utilisateur."""
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request, user)
            messages.success(request, 'Votre mot de passe a été modifié avec succès.')
            return redirect('profile')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = PasswordChangeForm(user=request.user)
    
    return render(request, 'transactions/change_password.html', {'form': form})


# ==================== VUES POUR LA TO-DO LIST ====================

@login_required
def todo_list(request):
    """Affiche la liste des tâches de l'utilisateur."""
    todos = Todo.objects.filter(user=request.user)
    
    # Filtres
    filter_status = request.GET.get('status', '')
    filter_priority = request.GET.get('priority', '')
    
    if filter_status == 'completed':
        todos = todos.filter(completed=True)
    elif filter_status == 'pending':
        todos = todos.filter(completed=False)
    
    if filter_priority:
        todos = todos.filter(priority=filter_priority)
    
    # Statistiques
    total_todos = Todo.objects.filter(user=request.user).count()
    completed_todos = Todo.objects.filter(user=request.user, completed=True).count()
    pending_todos = total_todos - completed_todos
    
    current_date = timezone.now().date()
    
    context = {
        'todos': todos,
        'total_todos': total_todos,
        'completed_todos': completed_todos,
        'pending_todos': pending_todos,
        'filter_status': filter_status,
        'filter_priority': filter_priority,
        'current_date': current_date,
    }
    return render(request, 'transactions/todo_list.html', context)


@login_required
def add_todo(request):
    """Ajoute une nouvelle tâche."""
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.user = request.user
            todo.save()
            messages.success(request, f'Tâche "{todo.title}" ajoutée avec succès!')
            return redirect('todo_list')
    else:
        form = TodoForm()
    
    return render(request, 'transactions/add_todo.html', {'form': form})


@login_required
def toggle_todo(request, pk):
    """Marque une tâche comme complétée ou non."""
    todo = get_object_or_404(Todo, pk=pk, user=request.user)
    todo.completed = not todo.completed
    todo.save()
    
    status = "complétée" if todo.completed else "réouverte"
    messages.success(request, f'Tâche "{todo.title}" {status}!')
    return redirect('todo_list')


@login_required
def delete_todo(request, pk):
    """Supprime une tâche."""
    todo = get_object_or_404(Todo, pk=pk, user=request.user)
    title = todo.title
    todo.delete()
    messages.success(request, f'Tâche "{title}" supprimée avec succès!')
    return redirect('todo_list')


# ==================== VUES POUR LES OBJECTIFS BUDGÉTAIRES ====================

@login_required
def budget_goals(request):
    """Affiche et gère les objectifs budgétaires."""
    goals = BudgetGoal.objects.filter(user=request.user).order_by('-year', '-month')
    
    # Objectif du mois actuel
    current_date = timezone.now().date()
    current_goal = BudgetGoal.objects.filter(
        user=request.user,
        month=current_date.month,
        year=current_date.year
    ).first()
    
    # Calculer les performances du mois actuel si objectif existe
    performance = None
    if current_goal:
        transactions = Transaction.objects.filter(
            user=request.user,
            date__year=current_date.year,
            date__month=current_date.month
        )
        actual_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
        actual_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
        
        income_goal_float = float(current_goal.income_goal)
        expense_limit_float = float(current_goal.expense_limit)
        actual_income_float = float(actual_income)
        actual_expense_float = float(actual_expense)
        
        performance = {
            'income_goal': income_goal_float,
            'expense_limit': expense_limit_float,
            'actual_income': actual_income_float,
            'actual_expense': actual_expense_float,
            'income_progress': min(100, (actual_income_float / income_goal_float * 100) if income_goal_float > 0 else 0),
            'expense_progress': min(100, (actual_expense_float / expense_limit_float * 100) if expense_limit_float > 0 else 0),
            'income_remaining': max(0, income_goal_float - actual_income_float),
            'expense_over': max(0, actual_expense_float - expense_limit_float),
        }
    
    month_names_fr = {
        1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
        5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
        9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
    }
    
    context = {
        'goals': goals,
        'current_goal': current_goal,
        'performance': performance,
        'current_date': current_date,
        'month_names_fr': month_names_fr,
    }
    return render(request, 'transactions/budget_goals.html', context)


@login_required
def add_budget_goal(request):
    """Ajoute ou modifie un objectif budgétaire."""
    current_date = timezone.now().date()
    
    if request.method == 'POST':
        form = BudgetGoalForm(request.POST)
        if form.is_valid():
            month = form.cleaned_data['month']
            year = form.cleaned_data['year']
            
            # Vérifier si un objectif existe déjà pour ce mois
            goal, created = BudgetGoal.objects.get_or_create(
                user=request.user,
                month=month,
                year=year,
                defaults={
                    'income_goal': form.cleaned_data['income_goal'],
                    'expense_limit': form.cleaned_data['expense_limit'],
                }
            )
            
            if not created:
                # Mettre à jour l'objectif existant
                goal.income_goal = form.cleaned_data['income_goal']
                goal.expense_limit = form.cleaned_data['expense_limit']
                goal.save()
                messages.success(request, f'Objectif budgétaire mis à jour pour {goal}!')
            else:
                messages.success(request, f'Objectif budgétaire créé pour {goal}!')
            
            return redirect('budget_goals')
        else:
            messages.error(request, 'Erreur dans le formulaire. Veuillez corriger les erreurs.')
    else:
        form = BudgetGoalForm(initial={
            'month': str(current_date.month),
            'year': current_date.year
        })
    
    return render(request, 'transactions/add_budget_goal.html', {'form': form})


@login_required
def delete_budget_goal(request, pk):
    """Supprime un objectif budgétaire."""
    goal = get_object_or_404(BudgetGoal, pk=pk, user=request.user)
    goal_str = str(goal)
    goal.delete()
    messages.success(request, f'Objectif "{goal_str}" supprimé avec succès!')
    return redirect('budget_goals')


# ==================== EXPORT CSV ====================

@login_required
def export_transactions_csv(request):
    """Exporte les transactions en format CSV."""
    transactions = Transaction.objects.filter(user=request.user).order_by('-date', '-created_at')
    
    # Créer la réponse HTTP avec le type CSV
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="transactions_{timezone.now().strftime("%Y%m%d")}.csv"'
    
    # Écrire le CSV avec BOM pour Excel
    response.write('\ufeff')  # BOM UTF-8 pour Excel
    writer = csv.writer(response, delimiter=';')
    
    # En-têtes
    writer.writerow(['Date', 'Type', 'Catégorie', 'Description', 'Montant (DT)', 'Date de création'])
    
    # Données
    for transaction in transactions:
        type_display = dict(Transaction.TYPE_CHOICES).get(transaction.type, transaction.type)
        category_display = dict(Transaction.CATEGORY_CHOICES).get(transaction.category, transaction.category)
        description = transaction.description if transaction.description else "Sans description"
        
        writer.writerow([
            transaction.date.strftime('%d/%m/%Y'),
            type_display,
            category_display,
            description,
            str(transaction.amount),
            transaction.created_at.strftime('%d/%m/%Y %H:%M')
        ])
    
    return response


# ==================== ANALYSE DE TENDANCES ====================

@login_required
def trends_analysis(request):
    """Analyse les tendances mensuelles des revenus et dépenses."""
    current_date = timezone.now().date()
    
    # Obtenir les 12 derniers mois
    months_data = []
    for i in range(11, -1, -1):
        month_date = current_date - timedelta(days=30 * i)
        month_start = date(month_date.year, month_date.month, 1)
        last_day = monthrange(month_date.year, month_date.month)[1]
        month_end = date(month_date.year, month_date.month, last_day)
        
        transactions = Transaction.objects.filter(
            user=request.user,
            date__gte=month_start,
            date__lte=month_end
        )
        
        income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
        expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
        balance = float(income) - float(expense)
        
        month_names_fr = {
            1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril',
            5: 'Mai', 6: 'Juin', 7: 'Juillet', 8: 'Août',
            9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
        }
        
        months_data.append({
            'month': month_names_fr[month_date.month],
            'year': month_date.year,
            'month_num': month_date.month,
            'income': float(income),
            'expense': float(expense),
            'balance': balance,
            'label': f"{month_names_fr[month_date.month]} {month_date.year}"
        })
    
    # Calculer les moyennes
    avg_income = sum(m['income'] for m in months_data) / len(months_data) if months_data else 0
    avg_expense = sum(m['expense'] for m in months_data) / len(months_data) if months_data else 0
    
    # Tendance (comparaison avec le mois précédent)
    trend = None
    if len(months_data) >= 2:
        current_month = months_data[-1]
        previous_month = months_data[-2]
        
        income_change = ((current_month['income'] - previous_month['income']) / previous_month['income'] * 100) if previous_month['income'] > 0 else 0
        expense_change = ((current_month['expense'] - previous_month['expense']) / previous_month['expense'] * 100) if previous_month['expense'] > 0 else 0
        
        trend = {
            'income_change': round(income_change, 1),
            'expense_change': round(expense_change, 1),
        }
    
    context = {
        'months_data': months_data,
        'avg_income': round(avg_income, 2),
        'avg_expense': round(avg_expense, 2),
        'trend': trend,
    }
    
    return render(request, 'transactions/trends_analysis.html', context)


# ==================== STATISTIQUES AVANCÉES ====================

@login_required
def advanced_statistics(request):
    """Affiche des statistiques avancées avec graphiques."""
    transactions = Transaction.objects.filter(user=request.user)
    
    # Statistiques générales
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = float(total_income) - float(total_expense)
    
    # Nombre de transactions
    total_transactions = transactions.count()
    income_count = transactions.filter(type='income').count()
    expense_count = transactions.filter(type='expense').count()
    
    # Montant moyen
    avg_income = transactions.filter(type='income').aggregate(Avg('amount'))['amount__avg'] or 0
    avg_expense = transactions.filter(type='expense').aggregate(Avg('amount'))['amount__avg'] or 0
    
    # Plus grande dépense et revenu
    largest_expense = transactions.filter(type='expense').order_by('-amount').first()
    largest_income = transactions.filter(type='income').order_by('-amount').first()
    
    # Dépenses par catégorie (top 5)
    expenses_by_category = list(transactions.filter(type='expense').values(
        'category'
    ).annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')[:5])
    
    for item in expenses_by_category:
        item['category_name'] = dict(Transaction.CATEGORY_CHOICES).get(item['category'], item['category'])
        item['percentage'] = round((float(item['total']) / float(total_expense)) * 100, 1) if total_expense > 0 else 0
    
    # Revenus par catégorie (top 5)
    income_by_category = list(transactions.filter(type='income').values(
        'category'
    ).annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')[:5])
    
    for item in income_by_category:
        item['category_name'] = dict(Transaction.CATEGORY_CHOICES).get(item['category'], item['category'])
        item['percentage'] = round((float(item['total']) / float(total_income)) * 100, 1) if total_income > 0 else 0
    
    # Données pour graphiques (6 derniers mois)
    current_date = timezone.now().date()
    chart_data = []
    for i in range(5, -1, -1):
        month_date = current_date - timedelta(days=30 * i)
        month_start = date(month_date.year, month_date.month, 1)
        last_day = monthrange(month_date.year, month_date.month)[1]
        month_end = date(month_date.year, month_date.month, last_day)
        
        month_transactions = transactions.filter(
            date__gte=month_start,
            date__lte=month_end
        )
        
        month_income = month_transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
        month_expense = month_transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
        
        month_names_fr = {
            1: 'Jan', 2: 'Fév', 3: 'Mar', 4: 'Avr',
            5: 'Mai', 6: 'Juin', 7: 'Juil', 8: 'Aoû',
            9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Déc'
        }
        
        chart_data.append({
            'label': f"{month_names_fr[month_date.month]} {month_date.year}",
            'income': float(month_income),
            'expense': float(month_expense),
        })
    
    context = {
        'total_income': float(total_income),
        'total_expense': float(total_expense),
        'balance': balance,
        'total_transactions': total_transactions,
        'income_count': income_count,
        'expense_count': expense_count,
        'avg_income': float(avg_income),
        'avg_expense': float(avg_expense),
        'largest_expense': largest_expense,
        'largest_income': largest_income,
        'expenses_by_category': expenses_by_category,
        'income_by_category': income_by_category,
        'chart_data': chart_data,
    }
    
    return render(request, 'transactions/advanced_statistics.html', context)


# ==================== INSCRIPTION ET PROFIL ====================

def register(request):
    """Vue pour l'inscription d'un nouvel utilisateur avec photo de profil."""
    if request.user.is_authenticated:
        return redirect('transaction_list')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            
            # Gérer la photo de profil si fournie
            avatar = form.cleaned_data.get('avatar')
            if avatar:
                # Le profil est créé automatiquement par le signal
                user.profile.avatar = avatar
                user.profile.save()
            
            username = form.cleaned_data.get('username')
            messages.success(request, f'Compte créé avec succès pour {username}! Vous pouvez maintenant vous connecter.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'transactions/register.html', {'form': form})


@login_required
def profile(request):
    """Affiche et permet de modifier le profil utilisateur avec photo."""
    # S'assurer que l'utilisateur a un profil
    if not hasattr(request.user, 'profile'):
        from .models import UserProfile
        UserProfile.objects.create(user=request.user)
    
    # Initialiser tous les formulaires par défaut
    profile_form = UserProfileForm(instance=request.user)
    extended_form = UserProfileExtendedForm(instance=request.user.profile)
    password_form = PasswordChangeForm(user=request.user)
    
    if request.method == 'POST':
        # Vérifier quel formulaire a été soumis
        if 'update_profile' in request.POST:
            # Mise à jour des informations personnelles (sans photo)
            profile_form = UserProfileForm(request.POST, instance=request.user)
            extended_form = UserProfileExtendedForm(request.POST, instance=request.user.profile)
            
            if profile_form.is_valid() and extended_form.is_valid():
                profile_form.save()
                extended_form.save()
                messages.success(request, 'Vos informations ont été mises à jour avec succès!')
                return redirect('profile')
            else:
                messages.error(request, 'Erreur lors de la mise à jour. Veuillez vérifier les informations.')
                
        elif 'update_photo' in request.POST:
            # Mise à jour de la photo uniquement
            extended_form = UserProfileExtendedForm(request.POST, request.FILES, instance=request.user.profile)
            
            if extended_form.is_valid():
                extended_form.save()
                messages.success(request, 'Votre photo de profil a été mise à jour avec succès!')
                return redirect('profile')
            else:
                messages.error(request, 'Erreur lors de la mise à jour de la photo. Veuillez vérifier le fichier.')
                
        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                # Mettre à jour la session pour éviter la déconnexion
                update_session_auth_hash(request, user)
                messages.success(request, 'Votre mot de passe a été changé avec succès!')
                return redirect('profile')
            else:
                messages.error(request, 'Erreur lors du changement de mot de passe. Veuillez vérifier vos informations.')
                
        elif 'delete_avatar' in request.POST:
            # Supprimer la photo de profil
            try:
                request.user.profile.delete_avatar()
                messages.success(request, 'Photo de profil supprimée avec succès!')
            except Exception as e:
                messages.error(request, 'Erreur lors de la suppression de la photo.')
            return redirect('profile')
    
    # Statistiques de l'utilisateur
    transactions = Transaction.objects.filter(user=request.user)
    total_transactions = transactions.count()
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    todos_count = Todo.objects.filter(user=request.user).count()
    completed_todos = Todo.objects.filter(user=request.user, completed=True).count()
    
    context = {
        'profile_form': profile_form,
        'extended_form': extended_form,
        'password_form': password_form,
        'total_transactions': total_transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'todos_count': todos_count,
        'completed_todos': completed_todos,
        'user': request.user,
    }
    return render(request, 'transactions/profile.html', context)

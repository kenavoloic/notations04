# gestion_groupes/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from .models import UserProfile
from .forms import UserGroupForm, UserCreateForm
from .decorators import group_required

def is_superuser(user):
    """Vérifie si l'utilisateur est superuser"""
    return user.is_superuser

def is_gestionnaire_groupes(user):
    """Vérifie si l'utilisateur est gestionnaire de groupes ou superuser"""
    return user.is_superuser or user.groups.filter(name='Gestionnaire de groupes').exists()

def user_has_group(user, group_name):
    """Vérifie si l'utilisateur appartient à un groupe donné"""
    if not user or not user.is_authenticated:
        return False
    return user.groups.filter(name=group_name).exists()

def can_manage_users(user):
    """Vérifie si l'utilisateur peut gérer d'autres utilisateurs"""
    return user.is_superuser or user_has_group(user, 'Gestionnaire de groupes')

def can_create_notations(user):
    """Vérifie si l'utilisateur peut créer des notations"""
    return user.is_superuser or user_has_group(user, 'Exploitation')

def can_view_statistics(user):
    """Vérifie si l'utilisateur peut voir les statistiques"""
    return (user.is_superuser or 
            user.groups.filter(name__in=['Direction', 'Ressources humaines', 'Exploitation']).exists())

@login_required
def tableau_bord(request):
    """Page d'accueil après connexion - redirige selon le groupe"""
    user = request.user
    
    # Superuser : accès à tout
    if user.is_superuser:
        context = {
            'titre': 'Administration Générale',
            'role': 'Superadministrateur',
            'acces': ['Gestion des utilisateurs', 'Gestion des groupes', 'Notation des conducteurs', 'Consultation complète'],
            'liens': [
                {'url': '/admin/', 'titre': 'Administration Django', 'description': 'Interface d\'administration complète'},
                {'url': '/gestion-groupes/', 'titre': 'Gestion des groupes', 'description': 'Gérer les utilisateurs et leurs groupes'},
                {'url': '/notation/nouvelle/', 'titre': 'Nouvelle notation', 'description': 'Créer une nouvelle notation'},
                {'url': '/notations/', 'titre': 'Toutes les notations', 'description': 'Consulter toutes les notations'},
            ]
        }
    
    # Gestionnaire de groupes
    elif user_has_group(user, 'Gestionnaire de groupes'):
        context = {
            'titre': 'Gestion des Groupes',
            'role': 'Gestionnaire de groupes',
            'acces': ['Affecter les utilisateurs aux groupes', 'Créer des utilisateurs'],
            'liens': [
                {'url': '/gestion-groupes/', 'titre': 'Gérer les utilisateurs', 'description': 'Affecter les utilisateurs aux groupes'},
                {'url': '/gestion-groupes/creer-utilisateur/', 'titre': 'Créer un utilisateur', 'description': 'Ajouter un nouvel utilisateur'},
            ]
        }
    
    # Groupe Exploitation
    elif user_has_group(user, 'Exploitation'):
        context = {
            'titre': 'Interface Exploitation',
            'role': 'Service Exploitation',
            'acces': ['Effectuer les notations des conducteurs'],
            'liens': [
                {'url': '/notation/nouvelle/', 'titre': 'Nouvelle notation', 'description': 'Créer une nouvelle notation de conducteur'},
                {'url': '/notations/', 'titre': 'Mes notations', 'description': 'Consulter les notations effectuées'},
                {'url': '/statistiques/', 'titre': 'Statistiques', 'description': 'Voir les statistiques générales'},
            ]
        }
    
    # Groupe RH
    elif user_has_group(user, 'Ressources humaines'):
        context = {
            'titre': 'Interface Ressources Humaines',
            'role': 'Service RH',
            'acces': ['Consulter la liste des conducteurs', 'Consulter les notations'],
            'liens': [
                {'url': '/notations/', 'titre': 'Consulter les notations', 'description': 'Voir toutes les notations des conducteurs'},
                {'url': '/statistiques/', 'titre': 'Statistiques', 'description': 'Consulter les statistiques'},
            ]
        }
    
    # Groupe Direction
    elif user_has_group(user, 'Direction'):
        context = {
            'titre': 'Interface Direction',
            'role': 'Direction',
            'acces': ['Consulter la liste des conducteurs', 'Consulter les notations', 'Accès aux statistiques'],
            'liens': [
                {'url': '/notations/', 'titre': 'Toutes les notations', 'description': 'Consulter toutes les notations'},
                {'url': '/statistiques/', 'titre': 'Statistiques complètes', 'description': 'Tableaux de bord et statistiques'},
            ]
        }
    
    # Utilisateur sans groupe
    else:
        context = {
            'titre': 'Accès en attente',
            'role': 'Utilisateur sans attribution',
            'acces': ['Aucun accès - Contactez l\'administrateur'],
            'liens': []
        }
    
    # Ajouter les informations de permission dans le contexte
    context.update({
        'can_manage_users': can_manage_users(user),
        'can_create_notations': can_create_notations(user),
        'can_view_statistics': can_view_statistics(user),
        'user_groups': [group.name for group in user.groups.all()],
        'is_gestionnaire': user_has_group(user, 'Gestionnaire de groupes'),
        'is_exploitation': user_has_group(user, 'Exploitation'),
        'is_rh': user_has_group(user, 'Ressources humaines'),
        'is_direction': user_has_group(user, 'Direction'),
    })
    
    return render(request, 'gestion_groupes/tableau_bord.html', context)

@user_passes_test(is_gestionnaire_groupes)
def gestion_utilisateurs(request):
    """Vue pour gérer les utilisateurs et leurs groupes"""
    utilisateurs = User.objects.all().order_by('last_name', 'first_name')
    groupes = Group.objects.all().order_by('name')
    
    # Créer les profils manquants
    for user in utilisateurs:
        UserProfile.objects.get_or_create(user=user)
    
    context = {
        'utilisateurs': utilisateurs,
        'groupes': groupes,
        'titre': 'Gestion des utilisateurs',
        'can_manage_users': can_manage_users(request.user),
    }
    return render(request, 'gestion_groupes/gestion_utilisateurs.html', context)

@user_passes_test(is_gestionnaire_groupes)
def modifier_groupes_utilisateur(request, user_id):
    """Modifier les groupes d'un utilisateur"""
    utilisateur = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserGroupForm(request.POST, instance=utilisateur)
        if form.is_valid():
            # Retirer l'utilisateur de tous les groupes
            utilisateur.groups.clear()
            
            # Ajouter aux nouveaux groupes sélectionnés
            groupes_selectionnes = form.cleaned_data['groupes']
            for groupe in groupes_selectionnes:
                utilisateur.groups.add(groupe)
            
            messages.success(request, f'Groupes mis à jour pour {utilisateur.get_full_name() or utilisateur.username}')
            return redirect('gestion_groupes:gestion_utilisateurs')
    else:
        form = UserGroupForm(instance=utilisateur)
    
    context = {
        'form': form,
        'utilisateur': utilisateur,
        'titre': f'Modifier les groupes - {utilisateur.get_full_name() or utilisateur.username}',
        'can_manage_users': can_manage_users(request.user),
    }
    return render(request, 'gestion_groupes/modifier_groupes.html', context)

@user_passes_test(is_gestionnaire_groupes)
def creer_utilisateur(request):
    """Créer un nouvel utilisateur"""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            
            # Créer le profil
            UserProfile.objects.create(
                user=utilisateur,
                telephone=form.cleaned_data.get('telephone', ''),
                poste=form.cleaned_data.get('poste', '')
            )
            
            # Ajouter aux groupes sélectionnés
            groupes_selectionnes = form.cleaned_data['groupes']
            for groupe in groupes_selectionnes:
                utilisateur.groups.add(groupe)
            
            messages.success(request, f'Utilisateur {utilisateur.get_full_name()} créé avec succès')
            return redirect('gestion_groupes:gestion_utilisateurs')
    else:
        form = UserCreateForm()
    
    context = {
        'form': form,
        'titre': 'Créer un nouvel utilisateur',
        'can_manage_users': can_manage_users(request.user),
    }
    return render(request, 'gestion_groupes/creer_utilisateur.html', context)

@user_passes_test(is_gestionnaire_groupes)
def supprimer_utilisateur(request, user_id):
    """Supprimer un utilisateur (sauf superusers)"""
    utilisateur = get_object_or_404(User, id=user_id)
    
    # Empêcher la suppression des superusers
    if utilisateur.is_superuser:
        messages.error(request, "Impossible de supprimer un superutilisateur")
        return redirect('gestion_groupes:gestion_utilisateurs')
    
    if request.method == 'POST':
        nom_utilisateur = utilisateur.get_full_name() or utilisateur.username
        utilisateur.delete()
        messages.success(request, f'Utilisateur {nom_utilisateur} supprimé')
        return redirect('gestion_groupes:gestion_utilisateurs')
    
    context = {
        'utilisateur': utilisateur,
        'titre': 'Confirmer la suppression',
        'can_manage_users': can_manage_users(request.user),
    }
    return render(request, 'gestion_groupes/confirmer_suppression.html', context)

def acces_refuse(request):
    """Page d'accès refusé"""
    context = {
        'titre': 'Accès refusé',
        'can_manage_users': can_manage_users(request.user) if request.user.is_authenticated else False,
    }
    return render(request, 'gestion_groupes/acces_refuse.html', context)

def logout_view(request):
    """Vue de déconnexion personnalisée"""
    if request.user.is_authenticated:
        username = request.user.get_full_name() or request.user.username
        auth_logout(request)
        messages.success(request, f"Au revoir {username} ! Vous êtes maintenant déconnecté.")
    return redirect('gestion_groupes:login')

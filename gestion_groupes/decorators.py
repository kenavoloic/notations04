from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def group_required(*group_names):
    """
    Décorateur pour vérifier qu'un utilisateur appartient à au moins un des groupes spécifiés
    ou qu'il est superuser
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated:
                if request.user.is_superuser:
                    return view_func(request, *args, **kwargs)
                
                user_groups = request.user.groups.values_list('name', flat=True)
                if any(group in user_groups for group in group_names):
                    return view_func(request, *args, **kwargs)
                
                # Utilisateur connecté mais pas dans les bons groupes
                messages.error(request, "Vous n'avez pas les permissions nécessaires pour accéder à cette page.")
                return redirect('gestion_groupes:acces_refuse')
            
            # Utilisateur non connecté -> redirection vers login
            return redirect('login')
        
        return _wrapped_view
    return decorator

def superuser_required(view_func):
    """Décorateur pour vérifier qu'un utilisateur est superuser"""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        
        messages.error(request, "Seuls les superutilisateurs peuvent accéder à cette page.")
        return redirect('gestion_groupes:acces_refuse')
    
    return _wrapped_view

def gestionnaire_or_superuser_required(view_func):
    """Décorateur pour vérifier qu'un utilisateur est gestionnaire de groupes ou superuser"""
    return group_required('Gestionnaire de groupes')(view_func)

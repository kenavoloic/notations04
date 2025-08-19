from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'gestion_groupes'

urlpatterns = [
    # Authentication
    path('login/', auth_views.LoginView.as_view(
        template_name='gestion_groupes/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    
    path('logout/', views.logout_view, name='logout'),
    
    # Pages principales
    path('', views.tableau_bord, name='tableau_bord'),
    path('acces-refuse/', views.acces_refuse, name='acces_refuse'),
    
    # Gestion des utilisateurs (gestionnaire de groupes + superuser)
    path('gestion-groupes/', views.gestion_utilisateurs, name='gestion_utilisateurs'),
    path('gestion-groupes/utilisateur/<int:user_id>/modifier/', 
         views.modifier_groupes_utilisateur, name='modifier_groupes_utilisateur'),
    path('gestion-groupes/creer-utilisateur/', 
         views.creer_utilisateur, name='creer_utilisateur'),
    path('gestion-groupes/utilisateur/<int:user_id>/supprimer/', 
         views.supprimer_utilisateur, name='supprimer_utilisateur'),
]

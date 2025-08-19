# suivi_conducteurs/urls.py
from django.urls import path
from . import views

app_name = 'suivi_conducteurs'

urlpatterns = [
    # Pages principales
    path('', views.accueil, name='accueil'),
    path('notation/nouvelle/', views.creer_notation, name='creer_notation'),
    path('notation/<int:notation_id>/', views.notation_detail, name='notation_detail'),
    path('notations/', views.liste_notations, name='liste_notations'),
    
    # Tableaux de bord
    path('conducteur/<int:conducteur_id>/', views.tableau_bord_conducteur, name='tableau_bord_conducteur'),
    path('statistiques/', views.statistiques_globales, name='statistiques'),
    
    # API
    path('api/conducteurs/', views.api_conducteurs, name='api_conducteurs'),
]


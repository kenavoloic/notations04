from django.db import models
from django.contrib.auth.models import User, Group
from django.db.models.signals import post_migrate
from django.dispatch import receiver

class UserProfile(models.Model):
    """Profil utilisateur étendu pour gérer les informations supplémentaires"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    telephone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    poste = models.CharField(max_length=100, blank=True, verbose_name="Poste")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Profil de {self.user.get_full_name() or self.user.username}"
    
    @property
    def nom_complet(self):
        return self.user.get_full_name() or self.user.username
    
    @property
    def groupes(self):
        return ", ".join([group.name for group in self.user.groups.all()])
    
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

def get_or_create_groups():
    """Créer les groupes par défaut"""
    groups_data = [
        {
            'name': 'Gestionnaire de groupes',
            'permissions': [
                'auth.add_user',
                'auth.change_user',
                'auth.view_user',
                'auth.add_group',
                'auth.change_group',
                'auth.view_group',
                'gestion_groupes.view_userprofile',
                'gestion_groupes.change_userprofile',
            ]
        },
        {
            'name': 'Exploitation',
            'permissions': [
                'suivi_conducteurs.add_notation',
                'suivi_conducteurs.change_notation',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.add_note',
                'suivi_conducteurs.change_note',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notateur',
                'suivi_conducteurs.view_criterenotation',
            ]
        },
        {
            'name': 'Ressources humaines',
            'permissions': [
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.view_societe',
            ]
        },
        {
            'name': 'Direction',
            'permissions': [
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.view_societe',
                'suivi_conducteurs.view_criterenotation',
                'suivi_conducteurs.view_notateur',
            ]
        }
    ]
    
    created_groups = []
    for group_data in groups_data:
        group, created = Group.objects.get_or_create(name=group_data['name'])
        if created:
            created_groups.append(group.name)
        
        # Ajouter les permissions (sera fait dans la migration)
        
    return created_groups

@receiver(post_migrate)
def create_default_groups(sender, **kwargs):
    """Signal pour créer les groupes après migration"""
    if sender.name == 'gestion_groupes':
        get_or_create_groups()

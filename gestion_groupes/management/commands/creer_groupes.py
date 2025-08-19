# gestion_groupes/management/commands/creer_groupes.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from django.db import transaction

class Command(BaseCommand):
    help = 'Crée les groupes par défaut avec leurs permissions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Supprime et recrée tous les groupes',
        )
        parser.add_argument(
            '--create-test-users',
            action='store_true',
            help='Crée des utilisateurs de test pour chaque groupe',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Suppression des groupes existants...')
            Group.objects.filter(
                name__in=[
                    'Gestionnaire de groupes',
                    'Exploitation', 
                    'Ressources humaines',
                    'Direction'
                ]
            ).delete()
        
        with transaction.atomic():
            self.create_groups_with_permissions()
        
        if options['create_test_users']:
            self.stdout.write('Création des utilisateurs de test...')
            self.create_test_users()
        
        self.stdout.write(
            self.style.SUCCESS('Groupes et permissions créés avec succès!')
        )

    def create_groups_with_permissions(self):
        """Créer les groupes avec leurs permissions spécifiques"""
        
        groups_permissions = {
            'Gestionnaire de groupes': [
                # Permissions sur les utilisateurs
                'auth.add_user',
                'auth.change_user',
                'auth.view_user',
                'auth.delete_user',
                
                # Permissions sur les groupes
                'auth.add_group',
                'auth.change_group',
                'auth.view_group',
                
                # Permissions sur les profils
                'gestion_groupes.add_userprofile',
                'gestion_groupes.change_userprofile',
                'gestion_groupes.view_userprofile',
            ],
            
            'Exploitation': [
                # Permissions sur les notations
                'suivi_conducteurs.add_notation',
                'suivi_conducteurs.change_notation',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.delete_notation',
                
                # Permissions sur les notes
                'suivi_conducteurs.add_note',
                'suivi_conducteurs.change_note',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.delete_note',
                
                # Consultations nécessaires
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notateur',
                'suivi_conducteurs.view_criterenotation',
                'suivi_conducteurs.view_societe',
                'suivi_conducteurs.view_service',
            ],
            
            'Ressources humaines': [
                # Consultations uniquement
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.view_societe',
                'suivi_conducteurs.view_criterenotation',
            ],
            
            'Direction': [
                # Consultations étendues
                'suivi_conducteurs.view_conducteur',
                'suivi_conducteurs.view_notation',
                'suivi_conducteurs.view_note',
                'suivi_conducteurs.view_societe',
                'suivi_conducteurs.view_criterenotation',
                'suivi_conducteurs.view_notateur',
                'suivi_conducteurs.view_service',
            ]
        }
        
        for group_name, permission_codenames in groups_permissions.items():
            # Créer ou récupérer le groupe
            group, created = Group.objects.get_or_create(name=group_name)
            
            if created:
                self.stdout.write(f'Groupe créé: {group_name}')
            else:
                self.stdout.write(f'Groupe existant: {group_name}')
            
            # Nettoyer les permissions existantes
            group.permissions.clear()
            
            # Ajouter les nouvelles permissions
            permissions_added = 0
            for permission_codename in permission_codenames:
                try:
                    app_label, codename = permission_codename.split('.')
                    permission = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=codename
                    )
                    group.permissions.add(permission)
                    permissions_added += 1
                    self.stdout.write(f'  ✓ Permission ajoutée: {permission_codename}')
                except Permission.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(f'  ⚠ Permission non trouvée: {permission_codename}')
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'  ✗ Erreur avec {permission_codename}: {e}')
                    )
            
            self.stdout.write(
                self.style.SUCCESS(f'Groupe {group_name} configuré avec {permissions_added} permissions')
            )

    def create_test_users(self):
        """Créer des utilisateurs de test pour chaque groupe"""
        from gestion_groupes.models import UserProfile
        
        test_users = [
            {
                'username': 'gestionnaire1',
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'email': 'gestionnaire@example.com',
                'password': 'password123',
                'groups': ['Gestionnaire de groupes'],
                'poste': 'Responsable RH',
                'telephone': '01 23 45 67 89'
            },
            {
                'username': 'exploitation1',
                'first_name': 'Marie',
                'last_name': 'Martin',
                'email': 'exploitation@example.com',
                'password': 'password123',
                'groups': ['Exploitation'],
                'poste': 'Chef d\'exploitation',
                'telephone': '01 23 45 67 90'
            },
            {
                'username': 'rh1',
                'first_name': 'Pierre',
                'last_name': 'Bernard',
                'email': 'rh@example.com',
                'password': 'password123',
                'groups': ['Ressources humaines'],
                'poste': 'Assistant RH',
                'telephone': '01 23 45 67 91'
            },
            {
                'username': 'direction1',
                'first_name': 'Sophie',
                'last_name': 'Moreau',
                'email': 'direction@example.com',
                'password': 'password123',
                'groups': ['Direction'],
                'poste': 'Directrice',
                'telephone': '01 23 45 67 92'
            }
        ]
        
        for user_data in test_users:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'email': user_data['email'],
                    'is_active': True,
                }
            )
            
            if created:
                user.set_password(user_data['password'])
                user.save()
                
                # Créer le profil
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'poste': user_data['poste'],
                        'telephone': user_data.get('telephone', '')
                    }
                )
                
                # Ajouter aux groupes
                for group_name in user_data['groups']:
                    try:
                        group = Group.objects.get(name=group_name)
                        user.groups.add(group)
                        self.stdout.write(f'  ✓ {user.username} ajouté au groupe {group_name}')
                    except Group.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(f'  ⚠ Groupe non trouvé: {group_name}')
                        )
                
                self.stdout.write(
                    self.style.SUCCESS(f'Utilisateur de test créé: {user.username}')
                )
            else:
                self.stdout.write(f'Utilisateur existant: {user.username}')
        
        # Afficher un résumé
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('RÉSUMÉ DES UTILISATEURS DE TEST:'))
        self.stdout.write('='*50)
        
        for user_data in test_users:
            self.stdout.write(f"👤 {user_data['username']} / {user_data['password']}")
            self.stdout.write(f"   📧 {user_data['email']}")
            self.stdout.write(f"   🏢 {user_data['groups'][0]}")
            self.stdout.write(f"   💼 {user_data['poste']}")
            self.stdout.write("")
        
        self.stdout.write("🔗 Connexion: http://127.0.0.1:8000/login/")
        self.stdout.write('='*50)

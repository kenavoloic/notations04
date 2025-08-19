# gestion_groupes/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil'
    fields = ['telephone', 'poste']

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'first_name', 'last_name', 'email', 'is_staff', 'get_groups', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    
    def get_groups(self, obj):
        return ", ".join([group.name for group in obj.groups.all()]) or "Aucun groupe"
    get_groups.short_description = 'Groupes'

# Ré-enregistrer UserAdmin
admin.site.unregister(User) # rend possible une personnalisation de l'interface admin
admin.site.register(User, UserAdmin)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'nom_complet', 'telephone', 'poste', 'groupes', 'date_creation']
    list_filter = ['user__groups', 'date_creation']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'telephone', 'poste']
    ordering = ['user__last_name', 'user__first_name']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

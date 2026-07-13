from django.contrib import admin
from .models import Faction, Attribute, Specialty, Agent, UserCharacter, Team

@admin.register(Faction)
class FactionAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name',)

@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ('name', 'rank', 'faction', 'attribute', 'specialty')
    list_filter = ('rank', 'faction', 'attribute', 'specialty')
    search_fields = ('name',)
    # Esto te permite cambiar el Rango o la Facción directamente desde la lista general:
    list_editable = ('rank', 'faction', 'attribute', 'specialty')

@admin.register(UserCharacter)
class UserCharacterAdmin(admin.ModelAdmin):
    list_display = ('user', 'agent', 'owned')
    list_filter = ('owned', 'user')
    search_fields = ('user__username', 'agent__name')

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('name', 'user__username')
    filter_horizontal = ('agents',)

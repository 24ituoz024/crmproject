from django.contrib import admin
from .models import Lead, Client, ClientNote
from .models import Task, Ticket

admin.site.register(Task)
admin.site.register(Ticket)


# =========================
# LEAD ADMIN
# =========================
@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'source', 'status', 'created_at')
    list_filter = ('status', 'source', 'created_at')
    search_fields = ('name', 'email', 'phone')
    ordering = ('-created_at',)


# =========================
# CLIENT NOTE INLINE
# =========================
class ClientNoteInline(admin.TabularInline):
    model = ClientNote
    extra = 1
    readonly_fields = ('created_at',)


# =========================
# CLIENT ADMIN
# =========================
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'company_name', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'company_name')
    ordering = ('-created_at',)
    inlines = [ClientNoteInline]


# =========================
# CLIENT NOTE ADMIN
# =========================
@admin.register(ClientNote)
class ClientNoteAdmin(admin.ModelAdmin):
    list_display = ('client', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('client__name', 'note')
    ordering = ('-created_at',)
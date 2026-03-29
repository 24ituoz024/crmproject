from django import forms
from .models import Lead
from .models import Ticket

class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ['name', 'email', 'phone', 'status']


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'description']

class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['status']
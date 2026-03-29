from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from .models import Lead, Client, ClientNote
from .models import Lead, Client, ClientNote, Task
from .forms import LeadForm
from django.views.generic import DetailView
from crm.models import ActivityLog 
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Ticket
from .forms import TicketForm, TicketUpdateForm
from django.views.generic import DetailView
from django.http import HttpResponse

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from .models import Lead, Client, Ticket

def project_report_pdf(request):
    # Response setup
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="project_report.pdf"'

    # Create document
    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title = Paragraph("CRM Project Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    # Summary section
    summary_data = [
        ["Metric", "Count"],
        ["Total Leads", Lead.objects.count()],
        ["New Leads", Lead.objects.filter(status="New").count()],
        ["Contacted Leads", Lead.objects.filter(status="Contacted").count()],
        ["Converted Leads", Lead.objects.filter(status="Converted").count()],
        ["Total Clients", Client.objects.count()],
        ["Total Tickets", Ticket.objects.count()],
    ]
    summary_table = Table(summary_data, hAlign='LEFT')
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4a90e2")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 30))

    # Recent Activities (example placeholder)
    activities = Paragraph("Recent Activities (last 5):", styles['Heading2'])
    elements.append(activities)
    elements.append(Spacer(1, 10))

    # You can loop through ActivityLog if you want
    # For now, just placeholder rows
    logs = ActivityLog.objects.order_by('-timestamp')[:5]

    activity_data = [["User", "Action", "Date"]]

    for log in logs:
      activity_data.append([
        log.user.username,
        log.action,
        log.timestamp.strftime("%Y-%m-%d")
    ]) 
    activity_table = Table(activity_data, hAlign='LEFT')
    activity_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    elements.append(activity_table)

    # Build PDF
    doc.build(elements)
    return response   
#  =========================
# DASHBOARD VIEW
# =========================
class DashboardView(LoginRequiredMixin, ListView):
    model = Lead
    template_name = 'crm/dashboard.html'
    context_object_name = 'leads'

    def get_queryset(self):
        # Show only active (not converted) leads on dashboard
        return Lead.objects.filter(is_converted=False)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['total_leads'] = Lead.objects.count()
        context['new_leads'] = Lead.objects.filter(status='New').count()
        context['contacted_leads'] = Lead.objects.filter(status='Contacted').count()
        context['converted_leads'] = Lead.objects.filter(status='Converted').count()
        context['activities'] = ActivityLog.objects.order_by('-timestamp')[:5]
        return context


# =========================
# LEAD LIST VIEW
# =========================
class LeadListView(LoginRequiredMixin, ListView):
    model = Lead
    template_name = 'crm/lead_list.html'
    context_object_name = 'leads'

    def get_queryset(self):
        # Hide converted leads
        return Lead.objects.filter(is_converted=False)


# =========================
# CREATE LEAD
# =========================
class LeadCreateView(LoginRequiredMixin, CreateView):
    model = Lead
    form_class = LeadForm
    template_name = 'crm/lead_form.html'
    success_url = reverse_lazy('lead_list')

    def form_valid(self, form):
        response = super().form_valid(form)

        ActivityLog.objects.create(
            user=self.request.user,
            action=f"Created Lead {self.object.name}"
        )

        return response


# =========================
# UPDATE LEAD
# =========================
class LeadUpdateView(LoginRequiredMixin, UpdateView):
    model = Lead
    form_class = LeadForm
    template_name = 'crm/lead_form.html'
    success_url = reverse_lazy('lead_list')


# =========================
# DELETE LEAD
# =========================
class LeadDeleteView(LoginRequiredMixin, DeleteView):
    model = Lead
    template_name = "crm/lead_confirm_delete.html"
    success_url = reverse_lazy('lead_list')


# =========================
# CONVERT LEAD TO CLIENT
# =========================
def convert_to_client(request, pk):
    lead = get_object_or_404(Lead, pk=pk)

    # Prevent double conversion
    if lead.is_converted:
        return redirect('lead_list')

    # Create client only if not exists
    Client.objects.get_or_create(
        email=lead.email,
        defaults={
            'name': lead.name,
            'phone': lead.phone,
            'status': 'Active'
        }
    )

    # Update lead properly
    lead.status = 'Converted'
    lead.is_converted = True
    lead.save()

    ActivityLog.objects.create(
         user=request.user,
        action=f"Converted Lead {lead.name} to Client"
)

    return redirect('lead_list') 
# =========================
# CLIENT LIST VIEW
# =========================
class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'crm/client_list.html'
    context_object_name = 'clients'



# =========================
# CLIENT DETAIL VIEW
# =========================
class ClientDetailView(LoginRequiredMixin, DetailView):
    model = Client
    template_name = 'crm/client_detail.html'
    context_object_name = 'client'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['notes'] = self.object.notes.all()
        context['tasks'] = self.object.tasks.all()
        return context
     
    def post(self, request, *args, **kwargs):
     self.object = self.get_object()

    # Handle Note Submission
     if 'note' in request.POST:
        note_text = request.POST.get('note')
        if note_text:
            ClientNote.objects.create(
                client=self.object,
                user=request.user,
                note=note_text
            )

            ActivityLog.objects.create(
                user=request.user,
                action=f"Added note for {self.object.name}"
            )

    # Handle Task Submission
     if 'task_title' in request.POST:
        title = request.POST.get('task_title')
        due_date = request.POST.get('due_date')

        if title and due_date:
            Task.objects.create(
                client=self.object,
                assigned_to=request.user,
                title=title,
                due_date=due_date
            )

            ActivityLog.objects.create(
                user=request.user,
                action=f"Created task {title}"
            )

    # Handle Task Completion
     if 'complete_task_id' in request.POST:
        task_id = request.POST.get('complete_task_id')
        task = Task.objects.get(id=task_id)
        task.status = 'Completed'
        task.save()

        ActivityLog.objects.create(
            user=request.user,
            action=f"Completed Task {task.title}"
        )

     return redirect('client_detail', pk=self.object.pk) 

# Ticket Views
# ------------------------

class TicketListView(LoginRequiredMixin, ListView):
    model = Ticket
    template_name = 'crm/ticket_list.html'
    context_object_name = 'tickets'

    def get_queryset(self):
        return Ticket.objects.filter(created_by=self.request.user)


class TicketCreateView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'crm/ticket_form.html'
    success_url = reverse_lazy('ticket_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user   # <-- use created_by
        response = super().form_valid(form)
        ActivityLog.objects.create(
            user=self.request.user,
            action=f"Created Ticket {form.instance.title}"
        )
        return response




class TicketUpdateView(UpdateView):
    model = Ticket
    form_class = TicketUpdateForm
    template_name = 'crm/ticket_form.html'
    success_url = reverse_lazy('ticket_list')

    def form_valid(self, form):
        # Save changes
        response = super().form_valid(form)

        # Log activity
        ActivityLog.objects.create(
            user=self.request.user,
            action=f"Updated Ticket {form.instance.title} (Status: {form.instance.status})"
        )

        return response


# Optional: Ticket Delete (if you have delete functionality)
from django.views.generic import DeleteView

class TicketDeleteView(DeleteView):
    model = Ticket
    template_name = 'crm/ticket_confirm_delete.html'
    success_url = reverse_lazy('ticket_list')

    def delete(self, request, *args, **kwargs):
        ticket = self.get_object()
        ActivityLog.objects.create(
            user=self.request.user,
            action=f"Deleted Ticket {ticket.title}"
        )
        return super().delete(request, *args, **kwargs)
    
class TicketDetailView(LoginRequiredMixin, DetailView):
    model = Ticket
    template_name = 'crm/ticket_detail.html'
    context_object_name = 'ticket'

    def get_queryset(self):
        # Only allow the logged-in user to see their own tickets
        return Ticket.objects.filter(created_by=self.request.user)    
    


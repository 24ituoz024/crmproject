from django.urls import path
from .views import (
    DashboardView,
    LeadListView,
    LeadCreateView,
    LeadUpdateView,
    LeadDeleteView,
    convert_to_client,
    ClientListView,
    ClientDetailView,
    TicketListView,
    TicketCreateView,
    TicketUpdateView,
    TicketDetailView,
    TicketDeleteView,
    project_report_pdf,
)

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),

    path('leads/', LeadListView.as_view(), name='lead_list'),
    path('leads/add/', LeadCreateView.as_view(), name='lead_add'),
    path('leads/<int:pk>/edit/', LeadUpdateView.as_view(), name='lead_edit'),
    path('leads/<int:pk>/delete/', LeadDeleteView.as_view(), name='lead_delete'),
    path('leads/<int:pk>/convert/', convert_to_client, name='lead_convert'),

    path('clients/', ClientListView.as_view(), name='client_list'),
    path('clients/<int:pk>/', ClientDetailView.as_view(), name='client_detail'),

  
    path('tickets/<int:pk>/', TicketDetailView.as_view(), name='ticket_detail'),
    path('tickets/<int:pk>/update/', TicketUpdateView.as_view(), name='ticket_update'),

    path('tickets/', TicketListView.as_view(), name='ticket_list'),
    path('tickets/add/', TicketCreateView.as_view(), name='ticket_add'),
    path('tickets/<int:pk>/delete/', TicketDeleteView.as_view(), name='ticket_delete'),
    path('report/pdf/', project_report_pdf, name='project_report_pdf'),
]

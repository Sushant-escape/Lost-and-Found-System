from django.urls import path

from . import views

urlpatterns = [
    path('', views.home_view, name='home'),

    # Auth (User.register / User.login)
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Lost_Items / Found_Item
    path('report/lost/', views.report_lost_view, name='report_lost'),
    path('report/found/', views.report_found_view, name='report_found'),
    path('items/', views.item_list_view, name='item_list'),
    path('items/<str:kind>/<int:pk>/', views.item_detail_view, name='item_detail'),

    # MatchEngine
    path('items/lost/<int:pk>/generate-matches/', views.generate_matches_view, name='generate_matches'),
    path('matches/<int:pk>/confirm/', views.confirm_match_view, name='confirm_match'),

    # Admin (manageReport / updateItemStatus / verifyClaim / generateCharts)
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-dashboard/<str:kind>/<int:pk>/status/', views.admin_update_status_view, name='admin_update_status'),
    path('admin-dashboard/matches/<int:pk>/verify/', views.admin_verify_claim_view, name='admin_verify_claim'),
]

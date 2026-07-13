"""
Views package - split by responsibility to mirror the diagram's methods:

    auth_views.py   -> User.register(), User.login()
    item_views.py    -> Lost_Items / Found_Item CRUD (+Reports / +Places)
    match_views.py     -> MatchEngine.findTextMatch/findImageMatch/sendNotification
    admin_views.py       -> Admin.manageReport/updateItemStatus/verifyClaim,
                             AdminReport.generateCharts()
"""

from .auth_views import register_view, login_view, logout_view, home_view, dashboard_view
from .item_views import report_lost_view, report_found_view, item_list_view, item_detail_view
from .match_views import generate_matches_view, confirm_match_view
from .admin_views import admin_dashboard_view, admin_update_status_view, admin_verify_claim_view

__all__ = [
    'register_view', 'login_view', 'logout_view', 'home_view', 'dashboard_view',
    'report_lost_view', 'report_found_view', 'item_list_view', 'item_detail_view',
    'generate_matches_view', 'confirm_match_view',
    'admin_dashboard_view', 'admin_update_status_view', 'admin_verify_claim_view',
]

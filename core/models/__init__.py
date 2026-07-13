"""
Models package for the Lost and Found System.

Each file here corresponds 1-to-1 with a class box in the UML diagram:

    user.py          -> User
    admin_profile.py -> Admin        (+manageReport, +updateItemStatus, +verifyClaim)
    lost_item.py      -> Lost_Items
    found_item.py     -> Found_Item
    match_engine.py   -> MatchEngine (+findTextMatch, +findImageMatch, +sendNotification)
    admin_report.py   -> Admin (the second "Admin/+statsData/+generateCharts" box in
                          the diagram is renamed AdminReport here to avoid a duplicate
                          class name; it represents the reporting/analytics side of Admin)
"""

from .user import User
from .admin_profile import Admin
from .lost_item import LostItem
from .found_item import FoundItem
from .match_engine import MatchEngine
from .admin_report import AdminReport

__all__ = [
    'User',
    'Admin',
    'LostItem',
    'FoundItem',
    'MatchEngine',
    'AdminReport',
]

"""
Admin
-----
Maps to the "Admin" class in the UML diagram (the box with
+manageReport(), +updateItemStatus(), +verifyClaim()).

An Admin is a specialised User (role='admin') given an extra profile
record holding the diagram's adminId / employeeId attributes.

Attributes (diagram)  -> Django field
    adminId : int       -> id (implicit primary key)
    employeeId : int     -> employee_id

Methods (diagram)     -> implementation
    manageReport()       -> manage_report()
    updateItemStatus()    -> update_item_status()
    verifyClaim()          -> verify_claim()

Association "+Manages" from Admin to the AdminReport class is modelled
as a reverse FK (AdminReport.generated_by -> Admin).
"""

from django.conf import settings
from django.db import models


class Admin(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='admin_profile',
    )
    employee_id = models.CharField(max_length=30, unique=True)

    class Meta:
        verbose_name = 'Admin'
        verbose_name_plural = 'Admins'

    def __str__(self):
        return f"Admin({self.user.username} / {self.employee_id})"

    # ---- +manageReport() -------------------------------------------------
    def manage_report(self):
        """
        Return every lost & found report currently awaiting admin action,
        i.e. everything that is not yet resolved/claimed.
        """
        from .lost_item import LostItem
        from .found_item import FoundItem

        return {
            'lost_items': LostItem.objects.exclude(status=LostItem.STATUS_CLAIMED),
            'found_items': FoundItem.objects.exclude(status=FoundItem.STATUS_CLAIMED),
        }

    # ---- +updateItemStatus() ---------------------------------------------
    def update_item_status(self, item, new_status):
        """
        Update the status of a LostItem or FoundItem instance
        (e.g. 'reported' -> 'matched' -> 'claimed').
        """
        item.status = new_status
        item.save(update_fields=['status'])
        return item

    # ---- +verifyClaim() ----------------------------------------------------
    def verify_claim(self, match_record):
        """
        Mark a MatchEngine match record as verified/confirmed by this admin,
        and cascade the 'claimed' status onto both linked items.
        """
        from .lost_item import LostItem
        from .found_item import FoundItem

        match_record.verified = True
        match_record.verified_by = self
        match_record.save(update_fields=['verified', 'verified_by'])

        self.update_item_status(match_record.lost_item, LostItem.STATUS_CLAIMED)
        self.update_item_status(match_record.found_item, FoundItem.STATUS_CLAIMED)
        return match_record

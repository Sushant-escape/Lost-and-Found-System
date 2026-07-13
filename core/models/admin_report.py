"""
AdminReport
-----------
Maps to the SECOND "Admin" box in the UML diagram - the one with
+statsData: text and +generateCharts(). Since a class diagram can't
have two classes named identically, this is implemented as its own
class, associated back to Admin via the "+Manages" link, and to
MatchEngine via the "+Generates" link.

Attributes (diagram)  -> Django field
    statsData : text     -> stats_data

Methods (diagram)     -> implementation
    generateCharts()       -> generate_charts()
"""

import json

from django.db import models


class AdminReport(models.Model):
    admin = models.ForeignKey(
        'core.Admin', on_delete=models.CASCADE, related_name='reports',  # +Manages
    )
    stats_data = models.TextField(blank=True)  # cached JSON snapshot of generate_charts()
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f"AdminReport #{self.pk} by {self.admin}"

    # ---- +generateCharts() ---------------------------------------------------
    def generate_charts(self):
        """
        Build the aggregate numbers the dashboard's charts are drawn from,
        cache them as JSON in stats_data, and return the dict for immediate
        use in a template (see admin_dashboard.html for Chart.js usage).
        """
        from .lost_item import LostItem
        from .found_item import FoundItem
        from .match_engine import MatchEngine

        data = {
            'total_lost': LostItem.objects.count(),
            'total_found': FoundItem.objects.count(),
            'total_matches': MatchEngine.objects.count(),
            'verified_matches': MatchEngine.objects.filter(verified=True).count(),
            'lost_by_status': {
                status: LostItem.objects.filter(status=status).count()
                for status, _ in LostItem.STATUS_CHOICES
            },
            'found_by_status': {
                status: FoundItem.objects.filter(status=status).count()
                for status, _ in FoundItem.STATUS_CHOICES
            },
        }

        self.stats_data = json.dumps(data)
        self.save(update_fields=['stats_data'])
        return data

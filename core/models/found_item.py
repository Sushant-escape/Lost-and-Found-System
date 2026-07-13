"""
Found_Item
----------
Maps to the "Found_Item" class in the UML diagram.

Attributes (diagram) -> Django field
    itemId : int       -> id (implicit primary key)
    name : String        -> name
    desc : String           -> description
    color : String            -> color
    date : Date                 -> date_found
    location : String             -> location

Association "+Places" (User 1 -> *1 Found_Item) -> placed_by FK.
Association to MatchEngine ("*")               -> reverse FK from MatchEngine.
"""

from django.conf import settings
from django.db import models


class FoundItem(models.Model):
    STATUS_REPORTED = 'reported'
    STATUS_MATCHED = 'matched'
    STATUS_CLAIMED = 'claimed'
    STATUS_CHOICES = [
        (STATUS_REPORTED, 'Reported'),
        (STATUS_MATCHED, 'Matched'),
        (STATUS_CLAIMED, 'Claimed'),
    ]

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=50, blank=True)
    date_found = models.DateField()
    location = models.CharField(max_length=150)
    image = models.ImageField(upload_to='found_items/', blank=True, null=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_REPORTED)

    placed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='found_items',   # +Places
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Found: {self.name} ({self.get_status_display()})"

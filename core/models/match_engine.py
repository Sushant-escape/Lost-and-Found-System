"""
MatchEngine
-----------
Maps to the "MatchEngine" class in the UML diagram.

Attributes (diagram) -> Django field
    matchScore : float  -> match_score

Methods (diagram)   -> implementation
    findTextMatch()      -> classmethod find_text_match()
    findImageMatch()      -> classmethod find_image_match()
    sendNotification()      -> instance method send_notification()

Each MatchEngine row is a generated candidate pairing between one
Lost_Items row and one Found_Item row ("+Generates" association coming
from the reporting/analytics side, and the "*"/"*" associations to
Lost_Items / Found_Item in the diagram).
"""

import difflib

from django.conf import settings
from django.core.mail import send_mail
from django.db import models


class MatchEngine(models.Model):
    lost_item = models.ForeignKey(
        'core.LostItem', on_delete=models.CASCADE, related_name='match_records',
    )
    found_item = models.ForeignKey(
        'core.FoundItem', on_delete=models.CASCADE, related_name='match_records',
    )
    match_score = models.FloatField(default=0.0)  # matchScore
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        'core.Admin', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='verified_matches',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-match_score']
        unique_together = ('lost_item', 'found_item')

    def __str__(self):
        return f"Match(lost={self.lost_item_id}, found={self.found_item_id}, score={self.match_score:.2f})"

    # ---- +findTextMatch() ---------------------------------------------------
    @classmethod
    def find_text_match(cls, lost_item, found_item):
        """
        Compare textual fields (name, description, color, location) between a
        lost item and a found item using difflib's SequenceMatcher, and
        return a similarity score between 0.0 and 1.0.
        """
        def sim(a, b):
            a, b = (a or '').lower().strip(), (b or '').lower().strip()
            if not a or not b:
                return 0.0
            return difflib.SequenceMatcher(None, a, b).ratio()

        weights = {
            'name': 0.4,
            'description': 0.2,
            'color': 0.2,
            'location': 0.2,
        }
        score = (
            weights['name'] * sim(lost_item.name, found_item.name)
            + weights['description'] * sim(lost_item.description, found_item.description)
            + weights['color'] * sim(lost_item.color, found_item.color)
            + weights['location'] * sim(lost_item.location, found_item.location)
        )
        return round(score, 4)

    # ---- +findImageMatch() ---------------------------------------------------
    @classmethod
    def find_image_match(cls, lost_item, found_item):
        """
        Lightweight image-similarity heuristic: if both items have an image
        uploaded, compare file sizes as a stand-in similarity signal (a real
        deployment would plug in a perceptual-hash or CNN embedding model
        here). Returns a score between 0.0 and 1.0.
        """
        if not lost_item.image or not found_item.image:
            return 0.0
        try:
            size_a = lost_item.image.size
            size_b = found_item.image.size
            if size_a == 0 or size_b == 0:
                return 0.0
            ratio = min(size_a, size_b) / max(size_a, size_b)
            return round(ratio, 4)
        except (ValueError, OSError):
            return 0.0

    # ---- combined scoring helper ---------------------------------------------
    @classmethod
    def generate_matches(cls, lost_item, threshold=0.35):
        """
        Run findTextMatch + findImageMatch against every open Found_Item and
        persist a MatchEngine row for any candidate above `threshold`.
        Returns the list of created/updated MatchEngine records, best first.
        """
        from .found_item import FoundItem

        candidates = FoundItem.objects.exclude(status=FoundItem.STATUS_CLAIMED)
        results = []
        for found_item in candidates:
            text_score = cls.find_text_match(lost_item, found_item)
            image_score = cls.find_image_match(lost_item, found_item)
            combined = round((text_score * 0.7) + (image_score * 0.3), 4)

            if combined >= threshold:
                record, _created = cls.objects.update_or_create(
                    lost_item=lost_item,
                    found_item=found_item,
                    defaults={'match_score': combined},
                )
                results.append(record)

        results.sort(key=lambda r: r.match_score, reverse=True)
        return results

    # ---- +sendNotification() ---------------------------------------------------
    def send_notification(self):
        """
        Notify both the user who reported the lost item and the user who
        placed the found item that a potential match was generated.
        Uses Django's console email backend in development (see settings.py).
        """
        subject = "Lost & Found: a possible match was found!"
        message = (
            f"A possible match (score {self.match_score:.0%}) was found between\n"
            f"your lost item '{self.lost_item.name}' and a found item "
            f"'{self.found_item.name}' reported at {self.found_item.location}.\n"
            f"Please log in to the Lost & Found System to review and confirm."
        )
        recipients = list({
            self.lost_item.reported_by.email,
            self.found_item.placed_by.email,
        } - {''})

        if recipients:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                recipients,
                fail_silently=True,
            )
        return recipients

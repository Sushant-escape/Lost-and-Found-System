from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404

from ..models import LostItem, MatchEngine


@login_required
def generate_matches_view(request, pk):
    """Manually (re)run MatchEngine.findTextMatch/findImageMatch for a lost item."""
    lost_item = get_object_or_404(LostItem, pk=pk)
    matches = MatchEngine.generate_matches(lost_item)
    for match in matches:
        match.send_notification()

    if matches:
        messages.success(request, f"Found {len(matches)} possible match(es).")
    else:
        messages.info(request, "No matches found yet. We'll keep checking as new items come in.")

    return redirect('item_detail', kind='lost', pk=pk)


@login_required
def confirm_match_view(request, pk):
    """A user confirms that a suggested match is indeed their item (pending admin verification)."""
    match = get_object_or_404(MatchEngine, pk=pk)
    messages.info(
        request,
        "Thanks for confirming! An admin will verify this claim shortly."
    )
    return redirect('item_detail', kind='lost', pk=match.lost_item_id)

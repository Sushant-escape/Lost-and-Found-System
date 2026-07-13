from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from ..forms import LostItemForm, FoundItemForm
from ..models import LostItem, FoundItem, MatchEngine


@login_required
def report_lost_view(request):
    """User +Reports a Lost_Items entry."""
    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            lost_item = form.save(commit=False)
            lost_item.reported_by = request.user
            lost_item.save()
            messages.success(request, "Lost item reported. We'll search for matches now.")

            matches = MatchEngine.generate_matches(lost_item)
            for match in matches:
                match.send_notification()

            return redirect('item_detail', kind='lost', pk=lost_item.pk)
    else:
        form = LostItemForm()
    return render(request, 'core/report_lost.html', {'form': form})


@login_required
def report_found_view(request):
    """User +Places a Found_Item entry."""
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            found_item = form.save(commit=False)
            found_item.placed_by = request.user
            found_item.save()
            messages.success(request, "Found item reported. Thank you for helping!")

            for lost_item in LostItem.objects.exclude(status=LostItem.STATUS_CLAIMED):
                matches = MatchEngine.generate_matches(lost_item)
                for match in matches:
                    if match.found_item_id == found_item.id:
                        match.send_notification()

            return redirect('item_detail', kind='found', pk=found_item.pk)
    else:
        form = FoundItemForm()
    return render(request, 'core/report_found.html', {'form': form})


def item_list_view(request):
    kind = request.GET.get('kind', 'lost')
    query = request.GET.get('q', '').strip()

    if kind == 'found':
        items = FoundItem.objects.all()
        if query:
            items = items.filter(name__icontains=query)
    else:
        kind = 'lost'
        items = LostItem.objects.all()
        if query:
            items = items.filter(name__icontains=query)

    return render(request, 'core/item_list.html', {
        'items': items,
        'kind': kind,
        'query': query,
    })


def item_detail_view(request, kind, pk):
    if kind == 'lost':
        item = get_object_or_404(LostItem, pk=pk)
        matches = item.match_records.select_related('found_item').all()
    else:
        item = get_object_or_404(FoundItem, pk=pk)
        matches = item.match_records.select_related('lost_item').all()

    return render(request, 'core/item_detail.html', {
        'item': item,
        'kind': kind,
        'matches': matches,
    })

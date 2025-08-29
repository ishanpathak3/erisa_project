from django.views.generic import ListView
from django.http import HttpResponse, Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count, Prefetch, Sum
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.db.models.functions import TruncMonth
from django.views.decorators.csrf import csrf_protect
import json
import re

from .models import Claim, ClaimDetail, Flag, Note
from .forms import SignUpForm


# Helper functions
def get_combined_activities(claim):
    """Combine notes and flags into a single chronologically ordered list"""
    activities = []

    for note in claim.notes.all():
        activities.append({
            'user': note.user,
            'text': note.text,
            'created_at': note.created_at,
            'is_active': True,
            'is_flag': False,
        })

    for flag in claim.flags.all():
        activities.append({
            'user': flag.user,
            'text': flag.reason,
            'created_at': flag.created_at,
            'is_active': flag.is_active,
            'is_flag': True,
        })

    # Sort by newest first
    activities.sort(key=lambda x: x['created_at'], reverse=True)
    return activities


def is_desktop_device(request):
    """Check if the request comes from a desktop device"""
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    mobile_regex = r"(iphone|ipod|android|blackberry|windows phone|mobile)"
    return not re.search(mobile_regex, user_agent)


# View classes
class ClaimListView(LoginRequiredMixin, ListView):
    login_url = 'login'
    model = Claim
    template_name = "claims/claim_list.html"
    context_object_name = "claims"
    paginate_by = 10

    def get_queryset(self):
        queryset = Claim.objects.prefetch_related(
            Prefetch(
                'flags',
                queryset=Flag.objects.filter(is_active=True),
                to_attr='active_flags'
            )
        ).annotate(
            active_flag_count=Count('flags', filter=Q(flags__is_active=True))
        ).order_by('-discharge_date')

        # Apply filters
        filters = self.get_filters()
        return self.apply_filters(queryset, filters)

    def get_filters(self):
        """Extract and return filter parameters from request"""
        return {
            'search': self.request.GET.get('search'),
            'status': self.request.GET.get('status'),
            'flag_status': self.request.GET.get('flag_status'),
            'insurer_name': self.request.GET.get('insurer_name'),
            'discharge_date': self.request.GET.get('discharge_date'),
            'min_billed_amount': self.request.GET.get('min_billed_amount'),
            'max_billed_amount': self.request.GET.get('max_billed_amount'),
            'min_paid_amount': self.request.GET.get('min_paid_amount'),
            'max_paid_amount': self.request.GET.get('max_paid_amount'),
        }

    def apply_filters(self, queryset, filters):
        """Apply filters to the queryset"""
        if filters['search']:
            queryset = queryset.filter(
                Q(patient_name__icontains=filters['search']) |
                Q(id__icontains=filters['search'])
            )

        if filters['status']:
            queryset = queryset.filter(status=filters['status'])

        if filters['flag_status'] == 'flagged':
            queryset = queryset.filter(active_flag_count__gt=0)
        elif filters['flag_status'] == 'unflagged':
            queryset = queryset.filter(active_flag_count=0)

        if filters['insurer_name']:
            queryset = queryset.filter(insurer_name=filters['insurer_name'])

        if filters['discharge_date']:
            queryset = queryset.filter(
                discharge_date=filters['discharge_date'])

        if filters['min_billed_amount']:
            queryset = queryset.filter(
                billed_amount__gte=filters['min_billed_amount'])

        if filters['max_billed_amount']:
            queryset = queryset.filter(
                billed_amount__lte=filters['max_billed_amount'])

        if filters['min_paid_amount']:
            queryset = queryset.filter(
                paid_amount__gte=filters['min_paid_amount'])

        if filters['max_paid_amount']:
            queryset = queryset.filter(
                paid_amount__lte=filters['max_paid_amount'])

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get distinct insurer names for dropdown
        context['insurer_options'] = Claim.objects.values_list(
            'insurer_name', flat=True).distinct().order_by('insurer_name')

        # Query string without page parameter for pagination
        get_copy = self.request.GET.copy()
        get_copy.pop('page', None)  # Remove page if it exists
        context['query_string'] = get_copy.urlencode()

        context['is_desktop'] = is_desktop_device(self.request)

        return context

    def render_to_response(self, context, **response_kwargs):
        # Check if this is an HTMX request
        if self.request.headers.get('HX-Request'):
            # Return just the table template for HTMX requests
            return render(self.request, "claims/claim_table.html", context)

        # Regular request - render full page
        return super().render_to_response(context, **response_kwargs)

# View functions


@login_required(login_url='login')
def claim_detail(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim_detail = get_object_or_404(ClaimDetail, claim=claim)
    claim.active_flags = claim.flags.filter(is_active=True)

    context = {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': get_combined_activities(claim),
        'cpt_codes_list': get_cpt_codes_list(claim_detail),
        'can_unflag': can_user_unflag(request.user, claim)
    }

    return render(request, 'claims/claim_detail.html', context)


def get_cpt_codes_list(claim_detail):
    """Extract CPT codes from claim detail"""
    if hasattr(claim_detail, 'cpt_codes') and claim_detail.cpt_codes:
        return [code.strip() for code in claim_detail.cpt_codes.split(',')]
    return []


def can_user_unflag(user, claim):
    """Check if user has permission to unflag a claim"""
    return user.is_staff or claim.flags.filter(user=user, is_active=True).exists()

@csrf_protect
@login_required(login_url='login')
def flag_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    reason = request.POST.get('reason', '').strip()

    if not reason:
        return HttpResponse("Reason is required", status=400)

    # Create new flag
    Flag.objects.create(
        claim=claim,
        user=request.user,
        reason=reason,
        is_active=True
    )

    return render_flag_response(request, claim)

@csrf_protect
@login_required(login_url='login')
def unflag_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim.flags.filter(is_active=True).update(is_active=False)
    return render_flag_response(request, claim)


def render_flag_response(request, claim):
    """Helper to render flag response template"""
    claim.active_flags = claim.flags.filter(is_active=True)
    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    context = {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': get_combined_activities(claim)
    }

    return render(request, 'claims/flag_response.html', context)

@csrf_protect
@login_required(login_url='login')
def add_note(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    note_text = request.POST.get('note_text', '').strip()

    if not note_text:
        return HttpResponse("Note text is required", status=400)

    # Create new note
    Note.objects.create(
        claim=claim,
        user=request.user,
        text=note_text
    )

    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    context = {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': get_combined_activities(claim)
    }

    return render(request, 'claims/note_response.html', context)


def close_modal(request):
    """Return empty content to close modal"""
    return HttpResponse("")


# Bonus Stuff for the challenge


# Authentication views
@csrf_protect
def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log in immediately after signup
            return redirect('claim-list')
    else:
        form = SignUpForm()

    return render(request, 'accounts/signup.html', {'form': form})


# Dashboard views
@login_required(login_url='login')
@staff_member_required
def dashboard_view(request):
    context = {
        "total_claims": Claim.objects.count(),
        "active_flags_count": Flag.objects.filter(is_active=True).count(),
        "total_billed": Claim.objects.aggregate(Sum("billed_amount"))["billed_amount__sum"] or 0,
        "total_paid": Claim.objects.aggregate(Sum("paid_amount"))["paid_amount__sum"] or 0,
        "active_flags": Flag.objects.filter(is_active=True)
        .select_related('claim')
        .order_by('-created_at')[:5],
    }

    # Calculate average underpayment
    context["avg_underpayment"] = (context["total_billed"] - context["total_paid"]) / \
        context["total_claims"] if context["total_claims"] else 0

    # Add insurer statistics
    insurer_stats = list(
        Claim.objects.values('insurer_name').annotate(
            count=Count('id')).order_by('-count')
    )
    context["insurer_labels"] = json.dumps(
        [i['insurer_name'] for i in insurer_stats])
    context["insurer_counts"] = json.dumps([i['count'] for i in insurer_stats])

    # Add timeline statistics
    timeline_stats = list(
        Claim.objects.annotate(month=TruncMonth('discharge_date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    context["timeline_labels"] = json.dumps(
        [i['month'].strftime('%Y-%m') for i in timeline_stats])
    context["timeline_counts"] = json.dumps(
        [i['count'] for i in timeline_stats])

    return render(request, "accounts/dashboard.html", context)


# Error handlers
def custom_404(request, exception):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)


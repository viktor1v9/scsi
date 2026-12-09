from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.utils import timezone
from django.views.generic import TemplateView

from claims.models import Claim
from clients.models import Client
from commissions.models import Commission, CommissionSplit
from crm.models import Deal
from policies.models import Policy
from proposals.models import Proposal


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        brokerage = self.request.current_brokerage
        if brokerage is None:
            context.update(self._empty_context())
            return context

        active_clients = Client.objects.for_brokerage(brokerage).filter(status=Client.Status.ACTIVE)
        proposal_qs = Proposal.objects.for_brokerage(brokerage)
        policy_qs = Policy.objects.for_brokerage(brokerage)
        claim_qs = Claim.objects.for_brokerage(brokerage)
        deal_qs = Deal.objects.for_brokerage(brokerage)
        commission_qs = Commission.objects.for_brokerage(brokerage)
        split_qs = CommissionSplit.objects.for_brokerage(brokerage)

        active_policies = policy_qs.filter(status=Policy.Status.ACTIVE)
        open_proposals = proposal_qs.exclude(
            status__in=[Proposal.Status.CONVERTED, Proposal.Status.REJECTED, Proposal.Status.CANCELLED]
        )
        open_claims = claim_qs.exclude(status__in=[Claim.Status.CLOSED, Claim.Status.CANCELLED])
        open_deals = deal_qs.filter(status=Deal.Status.OPEN)

        gross_commissions = self._sum(commission_qs, 'gross_amount')
        split_amount = self._sum(split_qs, 'amount')
        brokerage_amount = self._sum(commission_qs, 'brokerage_amount')

        today = timezone.localdate()
        expiring_until = today + timedelta(days=30)

        context.update(
            {
                'metric_cards': [
                    {'label': 'Clientes ativos', 'value': active_clients.count(), 'icon': 'feather-users', 'color': 'bg-primary'},
                    {'label': 'Propostas abertas', 'value': open_proposals.count(), 'icon': 'feather-at-sign', 'color': 'bg-info'},
                    {'label': 'Apolices ativas', 'value': active_policies.count(), 'icon': 'feather-briefcase', 'color': 'bg-success'},
                    {'label': 'Sinistros em aberto', 'value': open_claims.count(), 'icon': 'feather-alert-circle', 'color': 'bg-warning'},
                ],
                'financial_cards': [
                    {'label': 'Premio ativo', 'value': self._sum(active_policies, 'premium_amount'), 'icon': 'feather-trending-up'},
                    {'label': 'Comissao bruta', 'value': gross_commissions, 'icon': 'feather-dollar-sign'},
                    {'label': 'Repasses', 'value': split_amount, 'icon': 'feather-share-2'},
                    {'label': 'Retida corretora', 'value': brokerage_amount, 'icon': 'feather-pocket'},
                ],
                'open_deals_count': open_deals.count(),
                'proposal_status_chart': self._proposal_status_chart(proposal_qs),
                'policy_line_chart': self._policy_line_chart(policy_qs),
                'deal_funnel_chart': self._deal_funnel_chart(deal_qs),
                'expiring_policies': active_policies.filter(end_date__gte=today, end_date__lte=expiring_until)
                .select_related('client', 'insurance_line')
                .order_by('end_date')[:8],
                'expiring_until': expiring_until,
            }
        )
        return context

    def _empty_context(self):
        return {
            'metric_cards': [],
            'financial_cards': [],
            'open_deals_count': 0,
            'proposal_status_chart': {'labels': [], 'values': []},
            'policy_line_chart': {'labels': [], 'values': []},
            'deal_funnel_chart': {'labels': [], 'values': []},
            'expiring_policies': [],
            'expiring_until': timezone.localdate() + timedelta(days=30),
        }

    def _sum(self, queryset, field_name):
        return queryset.aggregate(total=Sum(field_name))['total'] or Decimal('0')

    def _proposal_status_chart(self, proposal_qs):
        totals = {row['status']: row['total'] for row in proposal_qs.values('status').annotate(total=Count('id'))}
        return {
            'labels': [label for value, label in Proposal.Status.choices],
            'values': [totals.get(value, 0) for value, label in Proposal.Status.choices],
        }

    def _policy_line_chart(self, policy_qs):
        rows = policy_qs.values('insurance_line__name').annotate(total=Count('id')).order_by('insurance_line__name')
        return {
            'labels': [row['insurance_line__name'] or 'Sem ramo' for row in rows],
            'values': [row['total'] for row in rows],
        }

    def _deal_funnel_chart(self, deal_qs):
        rows = (
            deal_qs.values('stage__name', 'stage__position')
            .annotate(total=Count('id'))
            .order_by('stage__position', 'stage__name')
        )
        return {
            'labels': [row['stage__name'] or 'Sem etapa' for row in rows],
            'values': [row['total'] for row in rows],
        }

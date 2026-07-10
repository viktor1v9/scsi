from django.db.models import Count, Sum
from django.utils import timezone

from claims.models import Claim
from clients.models import Client
from commissions.models import Commission, CommissionSplit
from crm.models import Deal
from policies.models import Policy, Renewal
from proposals.models import Proposal


def search_clients(brokerage, query='', limit=5):
    queryset = Client.objects.for_brokerage(brokerage).order_by('name')
    if query:
        queryset = queryset.filter(name__icontains=query)
    return [f'{client.name} ({client.get_status_display()})' for client in queryset[:limit]]


def get_client_summary(brokerage, query=''):
    clients = search_clients(brokerage, query=query, limit=3)
    return 'Clientes encontrados: ' + ('; '.join(clients) if clients else 'nenhum')


def search_policies(brokerage, query='', limit=5):
    queryset = Policy.objects.for_brokerage(brokerage).select_related('client', 'insurance_line').order_by('-created_at')
    if query:
        queryset = queryset.filter(client__name__icontains=query)
    return [
        f'{policy.policy_number} - {policy.client.name} - {policy.get_status_display()} - vence em {policy.end_date or "sem vencimento"}'
        for policy in queryset[:limit]
    ]


def search_claims(brokerage, query='', limit=5):
    queryset = Claim.objects.for_brokerage(brokerage).select_related('policy').order_by('-opened_at')
    if query:
        queryset = queryset.filter(policy__client__name__icontains=query)
    return [f'{claim.claim_number} - {claim.policy.policy_number} - {claim.get_status_display()}' for claim in queryset[:limit]]


def search_proposals(brokerage, query='', limit=5):
    queryset = Proposal.objects.for_brokerage(brokerage).select_related('client', 'insurer').order_by('-created_at')
    if query:
        queryset = queryset.filter(client__name__icontains=query)
    return [
        f'Proposta #{proposal.pk} - {proposal.client.name} - {proposal.insurer.name} - {proposal.get_status_display()}'
        for proposal in queryset[:limit]
    ]


def get_commission_report(brokerage):
    commissions = Commission.objects.for_brokerage(brokerage)
    splits = CommissionSplit.objects.for_brokerage(brokerage)
    gross = commissions.aggregate(total=Sum('gross_amount'))['total'] or 0
    brokerage_amount = commissions.aggregate(total=Sum('brokerage_amount'))['total'] or 0
    split_amount = splits.aggregate(total=Sum('amount'))['total'] or 0
    return f'Comissoes: bruta {gross}, retida corretora {brokerage_amount}, repasses {split_amount}.'


def get_renewals(brokerage, limit=5):
    today = timezone.localdate()
    queryset = Renewal.objects.for_brokerage(brokerage).select_related('policy').filter(due_date__gte=today).order_by('due_date')
    return [f'{renewal.policy.policy_number} - {renewal.get_status_display()} - vence {renewal.due_date}' for renewal in queryset[:limit]]


def get_pipeline_metrics(brokerage):
    rows = Deal.objects.for_brokerage(brokerage).values('stage__name').annotate(total=Count('id')).order_by('stage__position')
    if not rows:
        return 'CRM sem negociacoes cadastradas.'
    return 'Funil CRM: ' + '; '.join(f'{row["stage__name"]}: {row["total"]}' for row in rows)


def build_chat_tool_context(brokerage, message):
    query = message[:80]
    sections = [
        get_client_summary(brokerage, query=query),
        'Propostas recentes: ' + ('; '.join(search_proposals(brokerage, query=query)) or 'nenhuma'),
        'Apolices recentes: ' + ('; '.join(search_policies(brokerage, query=query)) or 'nenhuma'),
        'Sinistros recentes: ' + ('; '.join(search_claims(brokerage, query=query)) or 'nenhum'),
        get_commission_report(brokerage),
        'Renovacoes proximas: ' + ('; '.join(get_renewals(brokerage)) or 'nenhuma'),
        get_pipeline_metrics(brokerage),
    ]
    return '\n'.join(f'- {section}' for section in sections)

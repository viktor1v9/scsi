from claims.models import Claim
from clients.models import Client
from crm.models import Deal
from policies.models import Policy
from proposals.models import Proposal


def build_client_context(client):
    return '\n'.join(
        [
            f'Nome: {client.name}',
            f'Tipo: {client.get_type_display()}',
            f'Status: {client.get_status_display()}',
            f'Email: {client.email or "nao informado"}',
            f'Telefone: {client.phone or "nao informado"}',
            f'Propostas: {client.proposals.count()}',
            f'Apolices: {client.policies.count()}',
        ]
    )


def build_proposal_context(proposal):
    items = '; '.join(item.description for item in proposal.covered_items.all()) or 'nenhum item coberto'
    return '\n'.join(
        [
            f'Cliente: {proposal.client.name}',
            f'Seguradora: {proposal.insurer.name}',
            f'Ramo: {proposal.insurance_line.name}',
            f'Status: {proposal.get_status_display()}',
            f'Premio: {proposal.premium_amount}',
            f'Comissao estimada: {proposal.commission_amount}',
            f'Inicio proposto: {proposal.proposed_start_date or "nao informado"}',
            f'Fim proposto: {proposal.proposed_end_date or "nao informado"}',
            f'Itens cobertos: {items}',
            f'Observacoes: {proposal.observations or "sem observacoes"}',
        ]
    )


def build_policy_context(policy):
    items = '; '.join(item.description for item in policy.covered_items.all()) or 'nenhum item coberto'
    return '\n'.join(
        [
            f'Apolice: {policy.policy_number}',
            f'Cliente: {policy.client.name}',
            f'Seguradora: {policy.insurer.name}',
            f'Ramo: {policy.insurance_line.name}',
            f'Status: {policy.get_status_display()}',
            f'Inicio: {policy.start_date or "nao informado"}',
            f'Fim: {policy.end_date or "nao informado"}',
            f'Premio: {policy.premium_amount}',
            f'Comissao: {policy.commission_amount}',
            f'Itens cobertos: {items}',
            f'Sinistros vinculados: {policy.claims.count()}',
        ]
    )


def build_claim_context(claim):
    return '\n'.join(
        [
            f'Sinistro: {claim.claim_number}',
            f'Apolice: {claim.policy.policy_number}',
            f'Item coberto: {claim.covered_item.description}',
            f'Status: {claim.get_status_display()}',
            f'Abertura: {claim.opened_at}',
            f'Data do evento: {claim.event_date or "nao informada"}',
            f'Valor estimado: {claim.estimated_amount}',
            f'Valor indenizado: {claim.indemnified_amount}',
            f'Descricao: {claim.description}',
        ]
    )


def build_deal_context(deal):
    return '\n'.join(
        [
            f'Negociacao: {deal.title}',
            f'Cliente: {deal.client.name}',
            f'Pipeline: {deal.stage.pipeline.name}',
            f'Etapa: {deal.stage.name}',
            f'Status: {deal.get_status_display()}',
            f'Valor: {deal.value}',
        ]
    )


ENTITY_CONFIG = {
    'client': {
        'model': Client,
        'label': 'cliente',
        'builder': build_client_context,
        'redirect_name': 'client_detail',
        'select_related': [],
        'prefetch_related': [],
    },
    'proposal': {
        'model': Proposal,
        'label': 'proposta',
        'builder': build_proposal_context,
        'redirect_name': 'proposal_detail',
        'select_related': ['client', 'insurer', 'insurance_line'],
        'prefetch_related': ['covered_items'],
    },
    'policy': {
        'model': Policy,
        'label': 'apolice',
        'builder': build_policy_context,
        'redirect_name': 'policy_detail',
        'select_related': ['client', 'insurer', 'insurance_line'],
        'prefetch_related': ['covered_items'],
    },
    'claim': {
        'model': Claim,
        'label': 'sinistro',
        'builder': build_claim_context,
        'redirect_name': 'claim_detail',
        'select_related': ['policy', 'covered_item'],
        'prefetch_related': [],
    },
    'deal': {
        'model': Deal,
        'label': 'negociacao',
        'builder': build_deal_context,
        'redirect_name': 'deal_detail',
        'select_related': ['client', 'stage__pipeline'],
        'prefetch_related': [],
    },
}


def get_entity_config(entity_type):
    return ENTITY_CONFIG[entity_type]

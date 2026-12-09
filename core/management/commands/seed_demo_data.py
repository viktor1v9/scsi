from datetime import timedelta
from decimal import Decimal
from secrets import token_urlsafe

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_slug
from django.db import transaction
from django.utils import timezone

from accounts.models import BrokerageMembership, User
from brokerages.models import Brokerage
from claims.models import Claim
from clients.models import Client
from commissions.models import Agent, Commission, CommissionSplit, Producer
from crm.models import Deal
from crm.services import create_default_pipeline
from insurance_lines.models import Coverage, InsuranceLine
from insurers.models import Insurer
from policies.models import Endorsement, Policy, Renewal
from policies.services import generate_policy_from_proposal
from proposals.models import Proposal, ProposalCoveredItem
from reports.models import ReportExport
from reports.services import generate_report_export

DEMO_CNPJ = '00.000.000/0000-99'
DEMO_ROLES = (BrokerageMembership.Role.OWNER, BrokerageMembership.Role.ADMIN, BrokerageMembership.Role.MANAGER)
CENT = Decimal('0.01')

CLIENT_SCENARIOS = (
    ('Aurora Nunes', Client.ClientType.PERSON, Client.Status.ACTIVE, '111.111.111-11'),
    ('Rafael Cedro', Client.ClientType.PERSON, Client.Status.ACTIVE, '222.222.222-22'),
    ('Lia Vale', Client.ClientType.PERSON, Client.Status.ACTIVE, '333.333.333-33'),
    ('Marina Lago', Client.ClientType.PERSON, Client.Status.PROSPECT, '444.444.444-44'),
    ('Renato Prado', Client.ClientType.PERSON, Client.Status.INACTIVE, '555.555.555-55'),
    ('Helena Flores', Client.ClientType.PERSON, Client.Status.ACTIVE, '666.666.666-66'),
    ('Oficina Horizonte', Client.ClientType.COMPANY, Client.Status.ACTIVE, '00.000.000/0000-01'),
    ('Ateliê Ipê', Client.ClientType.COMPANY, Client.Status.ACTIVE, '00.000.000/0000-02'),
    ('Comercial Maré', Client.ClientType.COMPANY, Client.Status.PROSPECT, '00.000.000/0000-03'),
    ('Frota Serra', Client.ClientType.COMPANY, Client.Status.ACTIVE, '00.000.000/0000-04'),
)

CATALOG = (
    ('Auto', ProposalCoveredItem.ItemType.VEHICLE, 'Colisão e roubo', 'Veículo de passeio'),
    ('Vida', ProposalCoveredItem.ItemType.PERSON, 'Morte e invalidez', 'Pessoa segurada'),
    ('Residencial', ProposalCoveredItem.ItemType.PROPERTY, 'Incêndio e danos elétricos', 'Residência'),
    ('Viagem', ProposalCoveredItem.ItemType.TRAVEL, 'Assistência médica em viagem', 'Viagem nacional'),
    ('Frota', ProposalCoveredItem.ItemType.FLEET, 'Colisão e assistência para frotas', 'Veículos comerciais'),
)

POLICY_SCENARIOS = (
    (Policy.Status.ACTIVE, -350, 15),
    (Policy.Status.ACTIVE, -90, 275),
    (Policy.Status.EXPIRED, -390, -25),
    (Policy.Status.PENDING, 10, 45),
    (Policy.Status.CANCELLED, -60, 305),
)


def create_validated(model, brokerage, **fields):
    record = model(brokerage=brokerage, **fields)
    record.full_clean()
    record.save()
    return record


def create_clients(brokerage):
    return [
        create_validated(
            Client, brokerage, name=f'{name} (demo {brokerage.slug})', type=client_type,
            status=status, document=document, email=f'c{index}.{brokerage.slug}@example.invalid',
            ai_summary='Resumo fictício: cliente acompanha as datas de renovação da carteira.' if index == 1 else '',
        )
        for index, (name, client_type, status, document) in enumerate(CLIENT_SCENARIOS, start=1)
    ]


def create_catalog(brokerage):
    insurers = [
        create_validated(
            Insurer, brokerage, name=f'Seguradora Fictícia {name}', cnpj=f'00.000.000/0000-{index}',
            contact_email=f'seguradora{index}@example.invalid',
        )
        for index, name in enumerate(('Mirante', 'Bosque', 'Alvorada'), start=11)
    ]
    lines = []
    for line_name, item_type, coverage_name, item_description in CATALOG:
        line = create_validated(InsuranceLine, brokerage, name=line_name)
        create_validated(Coverage, brokerage, insurance_line=line, name=coverage_name)
        lines.append((line, item_type, item_description))
    return insurers, lines


def create_proposals_and_policies(brokerage, owner, clients, today):
    insurers, lines = create_catalog(brokerage)
    scenarios = [
        (Proposal.Status.APPROVED, policy_status, start, end)
        for policy_status, start, end in POLICY_SCENARIOS
    ]
    scenarios.extend(
        (status, None, 10, 375)
        for status in Proposal.Status.values if status != Proposal.Status.CONVERTED
    )
    proposals, policies = [], []
    for index, (status, policy_status, start, end) in enumerate(scenarios):
        line, item_type, item_description = lines[index % len(lines)]
        client = clients[index % len(clients)]
        premium = Decimal(1240 + 275 * index)
        proposal = create_validated(
            Proposal, brokerage, client=client, insurer=insurers[index % len(insurers)],
            insurance_line=line, status=status, premium_amount=premium,
            commission_amount=(premium * Decimal('0.14')).quantize(CENT),
            proposed_start_date=today + timedelta(days=start), proposed_end_date=today + timedelta(days=end),
            observations='Cotação de demonstração com valores e bens fictícios.',
        )
        create_validated(
            ProposalCoveredItem, brokerage, proposal=proposal, item_type=item_type,
            description=f'{item_description} de demonstração', metadata={'referencia': f'DEMO-{index + 1:02d}'},
        )
        if index == 0:
            create_validated(
                ProposalCoveredItem, brokerage, proposal=proposal, item_type=item_type,
                description='Segundo veículo de demonstração', metadata={'referencia': 'DEMO-01B'},
            )
        if policy_status:
            policy = generate_policy_from_proposal(brokerage=brokerage, proposal=proposal, user=owner)
            if policy.status != policy_status:
                policy.status = policy_status
                policy.save(update_fields=['status', 'updated_at'])
            policies.append(policy)
            proposal.status = Proposal.Status.CONVERTED
        proposals.append(proposal)
    return proposals, policies


def create_claims_and_renewals(brokerage, policies, now):
    scenarios = (
        (0, Claim.Status.OPEN, 'Colisão leve registrada para vistoria.'),
        (1, Claim.Status.ANALYZING, 'Documentação do evento em análise.'),
        (0, Claim.Status.APPROVED, 'Reparo aprovado após vistoria.'),
        (2, Claim.Status.PAID, 'Danos elétricos indenizados durante a vigência.'),
        (2, Claim.Status.CLOSED, 'Reparo concluído e atendimento encerrado.'),
    )
    today = timezone.localdate(now)
    for index, (policy_index, status, description) in enumerate(scenarios, start=1):
        policy = policies[policy_index]
        event_date = min(today - timedelta(days=index * 4), policy.end_date)
        create_validated(
            Claim, brokerage, policy=policy, covered_item=policy.covered_items.first(),
            claim_number=f'SIN-DEMO-{index:03d}', status=status, description=description,
            event_date=event_date, opened_at=now - timedelta(days=(today - event_date).days - 1),
            estimated_amount=Decimal(850 + index * 225),
            indemnified_amount=Decimal(650 + index * 200) if status in (Claim.Status.PAID, Claim.Status.CLOSED) else 0,
        )
    create_validated(
        Endorsement, brokerage, policy=policies[0], type=Endorsement.Type.COVERAGE_CHANGE,
        status=Endorsement.Status.APPLIED, effective_date=today - timedelta(days=20),
        description='Ajuste fictício na cobertura de assistência.',
    )
    create_validated(Renewal, brokerage, policy=policies[0], due_date=policies[0].end_date)
    create_validated(
        Renewal, brokerage, policy=policies[2], due_date=policies[2].end_date,
        status=Renewal.Status.NEGOTIATING, notes='Negociação de renovação após o vencimento.',
    )


def create_commissions(brokerage, proposals, policies):
    agent = create_validated(
        Agent, brokerage, name='Agente Demo Cedro', type=Agent.AgentType.PERSON,
        document='777.777.777-77', default_commission_rate=Decimal('30.00'),
    )
    producer = create_validated(
        Producer, brokerage, name='Produtora Demo Aurora', agent=agent,
        document='888.888.888-88', default_commission_rate=Decimal('25.00'),
    )
    direct_producer = create_validated(
        Producer, brokerage, name='Produtor Demo Horizonte',
        document='999.999.999-99', default_commission_rate=Decimal('25.00'),
    )
    approved = next(proposal for proposal in proposals if proposal.status == Proposal.Status.APPROVED)
    references = (
        (approved, None, Commission.Status.ESTIMATED),
        (None, policies[0], Commission.Status.RECEIVED),
        (None, policies[1], Commission.Status.PAID),
    )
    for proposal, policy, status in references:
        source = policy or proposal
        commission = create_validated(
            Commission, brokerage, proposal=proposal, policy=policy,
            premium_amount=source.premium_amount, commission_rate=Decimal('14.00'), status=status,
        )
        if status != Commission.Status.ESTIMATED:
            create_validated(
                CommissionSplit, brokerage, commission=commission, recipient_type=CommissionSplit.RecipientType.AGENT,
                agent=agent, rate=agent.default_commission_rate,
            )
        recipient = direct_producer if status == Commission.Status.PAID else producer
        create_validated(
            CommissionSplit, brokerage, commission=commission, recipient_type=CommissionSplit.RecipientType.PRODUCER,
            producer=recipient, rate=recipient.default_commission_rate,
        )
        commission.recalculate_brokerage_amount()


def create_deals(brokerage, proposals):
    pipeline = create_default_pipeline(brokerage=brokerage)
    closed_stages = {'Fechado ganho': Deal.Status.WON, 'Fechado perdido': Deal.Status.LOST}
    for stage in pipeline.stages.for_brokerage(brokerage):
        for index in range(max(1, 5 - stage.position)):
            proposal = proposals[(stage.position + index - 1) % len(proposals)]
            create_validated(
                Deal, brokerage, stage=stage, client=proposal.client, proposal=proposal,
                title=f'{stage.name} · {proposal.client.name}', value=proposal.premium_amount,
                status=closed_stages.get(stage.name, Deal.Status.OPEN),
            )


class Command(BaseCommand):
    help = 'Cria uma corretora de demonstração com dados fictícios isolados por tenant.'

    def add_arguments(self, parser):
        parser.add_argument('--slug', default='scsi-demo', help='Identificador da corretora de demonstração.')

    def handle(self, *args, **options):
        slug = options['slug'].lower()
        try:
            validate_slug(slug)
        except ValidationError as error:
            raise CommandError('Informe um slug com letras ASCII, números, hífen ou sublinhado.') from error
        if not slug or len(slug) > 56:
            raise CommandError('Informe um slug de 1 a 56 caracteres para compor os e-mails fictícios.')

        emails = {role: f'{role}.{slug}@example.invalid' for role in DEMO_ROLES}
        password = token_urlsafe(18)
        completed_export = None
        try:
            with transaction.atomic():
                brokerage, created = Brokerage.objects.get_or_create(
                    slug=slug,
                    defaults={'name': f'Corretora Demo {slug}', 'legal_name': f'Corretora Fictícia {slug}', 'cnpj': DEMO_CNPJ},
                )
                if not created:
                    is_demo = brokerage.cnpj == DEMO_CNPJ and brokerage.memberships.filter(
                        user__email=emails[BrokerageMembership.Role.OWNER], role=BrokerageMembership.Role.OWNER,
                    ).exists()
                    if not is_demo:
                        raise CommandError('O slug pertence a uma corretora que não foi identificada como demo.')
                    self.stdout.write(f'A corretora demo {slug} já existe. Os dados foram preservados.')
                    return

                if User.objects.filter(email__in=emails.values()).exists():
                    raise CommandError('Um e-mail reservado para a demo já está em uso. Informe outro slug.')
                for role, email in emails.items():
                    user = User.objects.create_user(email=email, password=password, first_name='Demo', last_name=role.label)
                    BrokerageMembership.objects.create(brokerage=brokerage, user=user, role=role)
                    if role == BrokerageMembership.Role.OWNER:
                        owner = user

                now = timezone.now()
                clients = create_clients(brokerage)
                proposals, policies = create_proposals_and_policies(brokerage, owner, clients, timezone.localdate(now))
                create_claims_and_renewals(brokerage, policies, now)
                create_commissions(brokerage, proposals, policies)
                create_deals(brokerage, proposals)

                ReportExport.objects.create(
                    brokerage=brokerage, user=owner, report_type=ReportExport.ReportType.PROPOSALS,
                    format=ReportExport.Format.PDF, status=ReportExport.Status.PENDING,
                )
                ReportExport.objects.create(
                    brokerage=brokerage, user=owner, report_type=ReportExport.ReportType.CLAIMS,
                    format=ReportExport.Format.PDF, status=ReportExport.Status.FAILED,
                    error_message='Falha simulada para demonstração do histórico.',
                )
                completed_export = ReportExport.objects.create(
                    brokerage=brokerage, user=owner, report_type=ReportExport.ReportType.COMMISSIONS,
                    format=ReportExport.Format.CSV,
                )
                generate_report_export(completed_export)
        except Exception as error:
            if completed_export and completed_export.file:
                completed_export.file.delete(save=False)
            if isinstance(error, OSError):
                raise CommandError('Falha no armazenamento durante a criação dos dados de demonstração.') from error
            raise

        self.stdout.write(self.style.SUCCESS(f'Corretora demo criada com o slug {slug}.'))
        for role, email in emails.items():
            self.stdout.write(f'{role.label}: {email}')
        self.stdout.write(f'Senha inicial das três contas demo: {password}')

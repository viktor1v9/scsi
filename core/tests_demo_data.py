from datetime import timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from accounts.models import BrokerageMembership
from brokerages.models import Brokerage
from claims.models import Claim
from clients.models import Client
from commissions.models import Commission, CommissionSplit
from crm.models import Deal, PipelineStage
from policies.models import Policy
from proposals.models import Proposal
from reports.models import ReportExport


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class SeedDemoDataTests(TestCase):
    def setUp(self):
        self.media = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=self.media))

    def seed(self, slug):
        output = StringIO()
        call_command('seed_demo_data', slug=slug, stdout=output)
        return output.getvalue()

    def test_seed_populates_a_tenant_with_valid_demo_scenarios(self):
        self.seed('sprint22-demo')
        brokerage = Brokerage.objects.get(slug='sprint22-demo')
        self.assertSetEqual(
            set(brokerage.memberships.values_list('role', flat=True)),
            {BrokerageMembership.Role.OWNER, BrokerageMembership.Role.ADMIN, BrokerageMembership.Role.MANAGER},
        )
        self.assertFalse(brokerage.memberships.filter(user__is_staff=True).exists())
        clients = Client.objects.for_brokerage(brokerage)
        self.assertSetEqual(set(clients.values_list('type', flat=True)), set(Client.ClientType.values))
        self.assertTrue(clients.filter(ai_summary='').exists())
        self.assertTrue(clients.exclude(ai_summary='').exists())
        proposals = Proposal.objects.for_brokerage(brokerage)
        self.assertSetEqual(set(proposals.values_list('status', flat=True)), set(Proposal.Status.values))
        self.assertFalse(proposals.exclude(client__brokerage=brokerage).exists())

        today = timezone.localdate()
        policies = Policy.objects.for_brokerage(brokerage)
        self.assertTrue(policies.filter(status=Policy.Status.ACTIVE, end_date__range=(today, today + timedelta(days=30))).exists())
        self.assertTrue(policies.filter(status=Policy.Status.EXPIRED, end_date__lt=today).exists())
        claims = Claim.objects.for_brokerage(brokerage)
        self.assertTrue({Claim.Status.OPEN, Claim.Status.ANALYZING, Claim.Status.CLOSED}.issubset(claims.values_list('status', flat=True)))
        for claim in claims.select_related('covered_item'):
            self.assertEqual(claim.policy_id, claim.covered_item.policy_id)
            self.assertEqual(brokerage.pk, claim.covered_item.brokerage_id)

        commissions = Commission.objects.for_brokerage(brokerage)
        self.assertTrue({Commission.Status.ESTIMATED, Commission.Status.RECEIVED, Commission.Status.PAID}.issubset(commissions.values_list('status', flat=True)))
        self.assertTrue(CommissionSplit.objects.for_brokerage(brokerage).exists())
        for commission in commissions.prefetch_related('splits'):
            self.assertEqual(commission.gross_amount, commission.brokerage_amount + sum(split.amount for split in commission.splits.all()))
            self.assertGreaterEqual(commission.brokerage_amount, 0)
        self.assertSetEqual(
            set(PipelineStage.objects.for_brokerage(brokerage).values_list('pk', flat=True)),
            set(Deal.objects.for_brokerage(brokerage).values_list('stage_id', flat=True)),
        )
        exports = ReportExport.objects.for_brokerage(brokerage)
        self.assertSetEqual(set(exports.values_list('status', flat=True)), {
            ReportExport.Status.PENDING, ReportExport.Status.COMPLETED, ReportExport.Status.FAILED,
        })
        export = exports.get(status=ReportExport.Status.COMPLETED)
        with export.file.open('rb') as report_file:
            self.assertGreater(len(report_file.read()), 0)

    def test_rerun_preserves_demo_edits_and_other_tenants(self):
        self.seed('first-demo')
        first = Brokerage.objects.get(slug='first-demo')
        client = Client.objects.for_brokerage(first).first()
        client.name = 'Nome ajustado para a demonstração'
        client.save(update_fields=['name'])
        first_proposal_ids = set(Proposal.objects.for_brokerage(first).values_list('pk', flat=True))

        self.seed('second-demo')
        self.seed('first-demo')

        client.refresh_from_db()
        second = Brokerage.objects.get(slug='second-demo')
        self.assertEqual(client.name, 'Nome ajustado para a demonstração')
        self.assertSetEqual(first_proposal_ids, set(Proposal.objects.for_brokerage(first).values_list('pk', flat=True)))
        self.assertFalse(Proposal.objects.for_brokerage(second).exclude(client__brokerage=second).exists())
        self.assertEqual(ReportExport.objects.for_brokerage(first).count(), 3)

    def test_refuses_an_existing_non_demo_tenant(self):
        brokerage = Brokerage.objects.create(slug='existing', name='Carteira existente')
        with self.assertRaises(CommandError):
            self.seed('existing')

        self.assertFalse(Client.objects.for_brokerage(brokerage).exists())
        self.assertFalse(brokerage.memberships.exists())

    def test_failure_rolls_back_the_tenant_and_removes_the_created_report(self):
        def fail_after_writing(export):
            export.file.save('partial.csv', ContentFile(b'partial'), save=False)
            raise OSError('Falha de armazenamento simulada')

        with patch('core.management.commands.seed_demo_data.generate_report_export', side_effect=fail_after_writing):
            with self.assertRaises(CommandError):
                self.seed('failed-demo')

        self.assertFalse(Brokerage.objects.filter(slug='failed-demo').exists())
        self.assertFalse(list(Path(self.media).rglob('*.csv')))

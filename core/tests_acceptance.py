from django.test import TestCase
from django.urls import reverse

from accounts.models import BrokerageMembership, User
from brokerages.models import Brokerage
from clients.models import Client


class DashboardAcceptanceTests(TestCase):
    def test_client_metric_counts_only_active_clients_in_current_brokerage(self):
        brokerage = Brokerage.objects.create(name='Corretora Aceite A', slug='aceite-a')
        another_brokerage = Brokerage.objects.create(name='Corretora Aceite B', slug='aceite-b')
        user = User.objects.create_user(email='aceite-a@example.invalid')
        BrokerageMembership.objects.create(
            brokerage=brokerage, user=user, role=BrokerageMembership.Role.OWNER
        )
        for index, (tenant, status) in enumerate(
            (
                (brokerage, Client.Status.ACTIVE),
                (brokerage, Client.Status.INACTIVE),
                (brokerage, Client.Status.PROSPECT),
                (another_brokerage, Client.Status.ACTIVE),
            )
        ):
            Client.objects.create(
                brokerage=tenant,
                type=Client.ClientType.PERSON,
                name=f'Cliente sintético {index}',
                document=f'TESTE-{index}',
                status=status,
            )
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        metrics = {metric['label']: metric['value'] for metric in response.context['metric_cards']}
        self.assertEqual(metrics['Clientes ativos'], 1)

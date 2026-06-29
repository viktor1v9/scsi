from django.db import models


class TenantQuerySet(models.QuerySet):
    def for_brokerage(self, brokerage):
        return self.filter(brokerage=brokerage)


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
    def for_brokerage(self, brokerage):
        return self.get_queryset().for_brokerage(brokerage)


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantOwnedModel(TimeStampedModel):
    brokerage = models.ForeignKey(
        'brokerages.Brokerage',
        on_delete=models.PROTECT,
        related_name='%(app_label)s_%(class)s_set',
    )

    objects = TenantManager()

    class Meta:
        abstract = True

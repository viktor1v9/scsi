from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from base.models import TimeStampedModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('O email deve ser informado.')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser deve possuir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser deve possuir is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email


class BrokerageMembership(TimeStampedModel):
    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        ADMIN = 'admin', 'Admin'
        MANAGER = 'manager', 'Manager'
        AGENT = 'agent', 'Agent'
        PRODUCER = 'producer', 'Producer'
        OPERATOR = 'operator', 'Operator'
        VIEWER = 'viewer', 'Viewer'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='brokerage_memberships',
    )
    brokerage = models.ForeignKey(
        'brokerages.Brokerage',
        on_delete=models.CASCADE,
        related_name='memberships',
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['brokerage__name', 'user__email']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'brokerage'],
                name='unique_user_brokerage_membership',
            ),
        ]
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['brokerage', 'is_active']),
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f'{self.user.email} - {self.brokerage.name} ({self.role})'

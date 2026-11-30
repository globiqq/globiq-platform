"""Synthetic migration fixtures. This app is never installed by the product."""
from django.db import models


class Organization(models.Model):
    id = models.CharField(max_length=20, primary_key=True)


class Document(models.Model):
    id = models.CharField(max_length=20, primary_key=True)
    org = models.ForeignKey(Organization, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["org", "id"], name="wp_m2_01_document_tenant_key",
        )]


class Version(models.Model):
    document_id = models.CharField(max_length=20)
    org = models.ForeignKey(Organization, on_delete=models.PROTECT)
    number = models.PositiveIntegerField()
    payload = models.TextField()

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["document_id", "number"], name="wp_m2_01_version_key",
        )]


class Membership(models.Model):
    member = models.CharField(max_length=20)
    org = models.ForeignKey(Organization, on_delete=models.PROTECT)
    status = models.CharField(max_length=10)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["member"], condition=models.Q(status="ACTIVE"),
            name="wp_m2_01_one_active_membership",
        )]

from django.db import models
from django.db.models import F
from django.db.models.functions import Upper


class AccessAttempt(models.Model):
    """ Access Attempt log """

    user_agent = models.CharField(max_length=255,)
    ip_address = models.GenericIPAddressField(verbose_name="IP Address", null=True,)
    username = models.CharField(max_length=255, null=True,)
    http_accept = models.CharField(verbose_name="HTTP Accept", max_length=1025,)
    path_info = models.CharField(verbose_name="Path", max_length=255,)
    attempt_time = models.DateTimeField(auto_now_add=True,)
    login_valid = models.BooleanField(default=False,)

    class Meta:
        ordering = ["-attempt_time"]
        indexes = [
            # The admin's default ordering, cleanup_django_defender, and
            # failure counts over a time window.
            models.Index(fields=["attempt_time"], name="defender_attempt_time_idx"),
            # Attempts from one IP, or by one username in any case, newest
            # first, and the attempt counts in
            # data.get_approx_account_lockouts_from_login_attempts. Username
            # lookups are case-insensitive (username__iexact compares
            # UPPER(username)), like the lowercased Redis keys.
            models.Index(fields=["ip_address", "attempt_time"], name="defender_ip_time_idx"),
            models.Index(Upper("username"), F("attempt_time"), name="defender_username_time_idx"),
        ]

    def __str__(self):
        """ unicode value for this model """
        return "{} @ {} | {}".format(
            self.username, self.attempt_time, self.login_valid
        )

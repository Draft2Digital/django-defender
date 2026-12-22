from django.db import migrations, models
from django.db.models import F
from django.db.models.functions import Upper


class AddIndexConcurrentlyOnPostgres(migrations.AddIndex):
    """AddIndex that builds the index with CREATE INDEX CONCURRENTLY on
    PostgreSQL, so a large access attempt table isn't locked against the
    inserts every login makes while the index builds. Other databases get
    a plain CREATE INDEX."""

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        if schema_editor.connection.vendor == "postgresql":
            schema_editor.add_index(model, self.index, concurrently=True)
        else:
            schema_editor.add_index(model, self.index)

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        model = from_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        if schema_editor.connection.vendor == "postgresql":
            schema_editor.remove_index(model, self.index, concurrently=True)
        else:
            schema_editor.remove_index(model, self.index)


class Migration(migrations.Migration):
    # CREATE INDEX CONCURRENTLY can't run inside a transaction.
    atomic = False

    dependencies = [
        ("defender", "0001_initial"),
    ]

    operations = [
        AddIndexConcurrentlyOnPostgres(
            model_name="accessattempt",
            index=models.Index(fields=["attempt_time"], name="defender_attempt_time_idx"),
        ),
        AddIndexConcurrentlyOnPostgres(
            model_name="accessattempt",
            index=models.Index(fields=["ip_address", "attempt_time"], name="defender_ip_time_idx"),
        ),
        AddIndexConcurrentlyOnPostgres(
            model_name="accessattempt",
            index=models.Index(Upper("username"), F("attempt_time"), name="defender_username_time_idx"),
        ),
    ]

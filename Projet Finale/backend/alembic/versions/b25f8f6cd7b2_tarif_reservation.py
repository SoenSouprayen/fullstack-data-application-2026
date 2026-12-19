"""Conserve le tarif journalier au moment de la réservation."""

import sqlalchemy as sa
from alembic import op

revision = "b25f8f6cd7b2"
down_revision = "f32ca140d3b1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("reservations", sa.Column("tarif_jour", sa.Numeric(8, 2)))
    op.execute(
        "UPDATE reservations SET tarif_jour = items.tarif_jour "
        "FROM items WHERE reservations.item_id = items.id"
    )
    op.alter_column("reservations", "tarif_jour", nullable=False)
    op.create_check_constraint("reservations_tarif_jour_check", "reservations", "tarif_jour > 0")


def downgrade():
    op.drop_column("reservations", "tarif_jour")

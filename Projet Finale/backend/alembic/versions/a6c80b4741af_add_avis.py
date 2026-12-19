"""Ajoute les avis des emprunteurs."""

from alembic import op
import sqlalchemy as sa

revision = "a6c80b4741af"
down_revision = "5ad602492a42"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "avis",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), primary_key=True),
        sa.Column("reservation_id", sa.Integer(), nullable=False),
        sa.Column("note", sa.Integer(), nullable=False),
        sa.Column("commentaire", sa.String(1000)),
        sa.ForeignKeyConstraint(
            ["reservation_id"], ["reservations.id"], name="avis_reservation_fkey", ondelete="CASCADE"
        ),
        sa.UniqueConstraint("reservation_id", name="avis_reservation_key"),
        sa.CheckConstraint("note BETWEEN 1 AND 5", name="avis_note_check"),
    )


def downgrade() -> None:
    op.drop_table("avis")

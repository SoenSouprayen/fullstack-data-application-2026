"""Classe les annonces existantes dans Autres."""

import sqlalchemy as sa
from alembic import op

revision = "f32ca140d3b1"
down_revision = "a6c80b4741af"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "items", sa.Column("categorie", sa.String(40), nullable=False, server_default="Autres")
    )
    op.create_check_constraint(
        "items_categorie_check",
        "items",
        "categorie IN ('Informatique', 'Électronique', 'Audiovisuel', "
        "'Outillage', 'Matériel de laboratoire', 'Autres')",
    )


def downgrade():
    op.drop_column("items", "categorie")

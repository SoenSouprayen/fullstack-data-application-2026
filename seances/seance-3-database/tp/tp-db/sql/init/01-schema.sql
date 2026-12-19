-- Une contrainte nommée permet de comprendre précisément une erreur.
CREATE TABLE users (
    id INTEGER GENERATED ALWAYS AS IDENTITY CONSTRAINT users_pkey PRIMARY KEY,
    email VARCHAR(255) NOT NULL CONSTRAINT users_email_key UNIQUE,
    password_hash TEXT NOT NULL,
    display_name VARCHAR(80) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE items (
    id INTEGER GENERATED ALWAYS AS IDENTITY CONSTRAINT items_pkey PRIMARY KEY,
    owner_id INTEGER NOT NULL CONSTRAINT items_owner_id_fkey REFERENCES users(id) ON DELETE CASCADE,
    titre VARCHAR(120) NOT NULL,
    description TEXT,
    -- NUMERIC évite les approximations d'un nombre flottant pour un prix.
    tarif_jour NUMERIC(10,2) NOT NULL CONSTRAINT items_tarif_jour_check CHECK (tarif_jour > 0),
    disponible BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE reservations (
    id INTEGER GENERATED ALWAYS AS IDENTITY CONSTRAINT reservations_pkey PRIMARY KEY,
    item_id INTEGER NOT NULL CONSTRAINT reservations_item_id_fkey REFERENCES items(id) ON DELETE CASCADE,
    -- Pas de ON DELETE ajouté : le comportement par défaut est NO ACTION.
    borrower_id INTEGER NOT NULL CONSTRAINT reservations_borrower_id_fkey REFERENCES users(id),
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    statut TEXT NOT NULL DEFAULT 'active'
        CONSTRAINT reservations_statut_check CHECK (statut IN ('active', 'annulee', 'terminee')),
    CONSTRAINT reservations_dates_check CHECK (date_fin > date_debut)
);

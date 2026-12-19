CREATE EXTENSION IF NOT EXISTS btree_gist;

-- La date de fin est exclue, deux prêts peuvent donc être jointifs.
ALTER TABLE reservations ADD CONSTRAINT reservations_no_overlap
    EXCLUDE USING gist (item_id WITH =, daterange(date_debut, date_fin, '[)') WITH &&)
    WHERE (statut = 'active');

ALTER TABLE reservations ADD CONSTRAINT reservations_id_statut_key UNIQUE (id, statut);

CREATE TABLE avis (
    id INTEGER GENERATED ALWAYS AS IDENTITY CONSTRAINT avis_pkey PRIMARY KEY,
    reservation_id INTEGER NOT NULL CONSTRAINT avis_reservation_id_key UNIQUE,
    statut TEXT NOT NULL DEFAULT 'terminee' CONSTRAINT avis_statut_check CHECK (statut = 'terminee'),
    note INTEGER NOT NULL CONSTRAINT avis_note_check CHECK (note BETWEEN 1 AND 5),
    commentaire TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT avis_reservation_id_fkey FOREIGN KEY (reservation_id, statut)
        REFERENCES reservations(id, statut) ON DELETE RESTRICT
);

CREATE TABLE tags (
    id INTEGER GENERATED ALWAYS AS IDENTITY CONSTRAINT tags_pkey PRIMARY KEY,
    libelle TEXT NOT NULL CONSTRAINT tags_libelle_key UNIQUE,
    CONSTRAINT tags_libelle_lower_check CHECK (libelle = lower(libelle) AND btrim(libelle) <> '')
);

CREATE TABLE item_tags (
    item_id INTEGER NOT NULL CONSTRAINT item_tags_item_id_fkey REFERENCES items(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL CONSTRAINT item_tags_tag_id_fkey REFERENCES tags(id) ON DELETE CASCADE,
    CONSTRAINT item_tags_pkey PRIMARY KEY (item_id, tag_id)
);

CREATE INDEX items_owner_id_idx ON items(owner_id);
CREATE INDEX reservations_item_id_idx ON reservations(item_id);
CREATE INDEX reservations_borrower_id_idx ON reservations(borrower_id);
CREATE INDEX item_tags_tag_id_idx ON item_tags(tag_id);

CREATE TABLE IF NOT EXISTS transactions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            DATE        NOT NULL,
    libelle         TEXT        NOT NULL,
    montant         REAL        NOT NULL,
    type            TEXT        CHECK(type IN ('recette', 'charge')),
    categorie       TEXT,
    source_fichier  TEXT,
    created_at      TIMESTAMP   DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rapports (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    periode     TEXT    NOT NULL UNIQUE,
    chemin_pdf  TEXT,
    envoye_le   TIMESTAMP,
    statut      TEXT    DEFAULT 'pending'
);

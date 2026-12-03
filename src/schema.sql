CREATE TABLE movies(id INTEGER PRIMARY KEY, title TEXT NOT NULL UNIQUE);
CREATE TABLE halls(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, capacity INTEGER NOT NULL CHECK(capacity > 0));
CREATE TABLE shows(id INTEGER PRIMARY KEY, movie_id INTEGER NOT NULL REFERENCES movies,
    hall_id INTEGER NOT NULL REFERENCES halls, starts TEXT NOT NULL, price INTEGER NOT NULL CHECK(price > 0),
    UNIQUE(hall_id, starts));
CREATE TABLE users(id INTEGER PRIMARY KEY, login TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin','cashier','viewer')));
CREATE TABLE tickets(id INTEGER PRIMARY KEY, show_id INTEGER NOT NULL REFERENCES shows,
    user_id INTEGER NOT NULL REFERENCES users, seat INTEGER NOT NULL CHECK(seat > 0),
    paid INTEGER NOT NULL, returned INTEGER NOT NULL DEFAULT 0 CHECK(returned IN (0,1)));
CREATE UNIQUE INDEX occupied ON tickets(show_id,seat) WHERE returned=0;
INSERT INTO movies(title) VALUES ('Солярис'),('Карнавальная ночь');
INSERT INTO halls(name,capacity) VALUES ('Большой',30),('Малый',12);
INSERT INTO shows(movie_id,hall_id,starts,price) VALUES
    (1,1,'2026-12-15 18:00',350),(2,2,'2026-12-15 19:30',250);

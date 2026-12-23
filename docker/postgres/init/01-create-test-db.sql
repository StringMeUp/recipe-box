-- Runs once, on the first start of an empty Postgres volume.
-- Backend tests use this database and never touch `recipes`.
CREATE DATABASE recipes_test OWNER app;

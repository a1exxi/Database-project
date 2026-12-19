-- Полная пересборка базы данных cinema (запускать подключившись к БД postgres)
\set ON_ERROR_STOP on

DROP DATABASE IF EXISTS cinema WITH (FORCE);
CREATE DATABASE cinema ENCODING 'UTF8' LOCALE_PROVIDER icu ICU_LOCALE 'ru-RU' TEMPLATE template0;

\connect cinema
ALTER DATABASE cinema SET TIME ZONE 'Asia/Yekaterinburg';
SET TIME ZONE 'Asia/Yekaterinburg';

\ir 01_schema.sql
\ir 02_functions.sql
\ir 03_seed.sql

-- DDL (структура базы)
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    age INT NOT NULL,
    city TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT now(),
    CONSTRAINT employees_unique UNIQUE(name, age, city, role)
);

-- SEED (начальные данные) — 12 записей
INSERT INTO employees (name, age, city, role) VALUES
('Beka', 29, 'Shymkent', 'Developer'),
('Dana', 31, 'Almaty', 'Designer'),
('Erlan', 40, 'Taraz', 'Dev-ops'),
('Gulnar', 27, 'Almaty', 'QA'),
('Ilyas', 35, 'Aktobe', 'Team Lead'),
('Jamilya', 22, 'Astana', 'Intern'),
('Kuat', 28, 'Karaganda', 'Support')
ON CONFLICT DO NOTHING;

INSERT INTO age_categories (name, min_age, max_age) VALUES
('ранній вік', 1, 3),
('молодший вік', 3, 4),
('середній вік', 4, 5),
('старший вік', 5, 7);

INSERT INTO groups (name, age_category_id, room, capacity) VALUES
('Сонечко', 1, '101', 15),
('Зайчики', 2, '102', 20),
('Ромашка', 3, '201', 20),
('Барвінок', 3, '202', 20),
('Калинка', 4, '203', 20),
('Веселка', 4, '204', 20);

INSERT INTO meal_rates (age_category_id, daily_rate, valid_from) VALUES
(1, 42.00, '2025-09-01'),
(1, 46.00, '2026-09-01'),
(2, 52.00, '2025-09-01'),
(2, 57.00, '2026-09-01'),
(3, 52.00, '2025-09-01'),
(3, 57.00, '2026-09-01'),
(4, 52.00, '2025-09-01'),
(4, 57.00, '2026-09-01');

INSERT INTO positions (title, base_salary) VALUES
('Завідувач', 18500.00),
('Вихователь-методист', 15200.00),
('Вихователь', 13800.00),
('Помічник вихователя', 9500.00),
('Бухгалтер', 14500.00),
('Сестра медична', 12000.00),
('Музичний керівник', 12800.00),
('Кухар', 11000.00);

INSERT INTO staff (last_name, first_name, patronymic, position_id, phone, email, hire_date) VALUES
('Ковальчук', 'Олена', 'Вікторівна', 1, '+380501110001', 'kovalchuk@veselka.ua', '2020-08-15'),
('Кириленко', 'Наталія', 'Ігорівна', 3, '+380501110002', 'kyrylenko@veselka.ua', '2021-09-01'),
('Бєляєва', 'Ірина', 'Сергіївна', 5, '+380501110003', 'belyaieva@veselka.ua', '2021-03-10');

INSERT INTO staff (last_name, first_name, patronymic, position_id, phone, email, hire_date)
SELECT
    (ARRAY['Мельник','Шевченко','Бойко','Ткаченко','Кравченко','Олійник','Лисенко','Савченко','Романюк','Петренко'])[1 + (i % 10)],
    (ARRAY['Марія','Оксана','Тетяна','Світлана','Юлія','Галина','Людмила','Інна','Вікторія','Анна'])[1 + ((i * 3) % 10)],
    'Петрівна',
    3 + (i % 6),
    '+38050111' || LPAD((i + 10)::TEXT, 4, '0'),
    'staff' || i || '@veselka.ua',
    DATE '2022-09-01'
FROM generate_series(1, 21) AS i;

INSERT INTO group_staff (group_id, staff_id, role) VALUES
(1, 2, 'вихователь'), (1, 4, 'помічник вихователя'),
(2, 5, 'вихователь'), (2, 6, 'помічник вихователя'),
(3, 7, 'вихователь'), (3, 8, 'помічник вихователя'),
(4, 9, 'вихователь'), (4, 10, 'помічник вихователя'),
(5, 11, 'вихователь'), (5, 12, 'помічник вихователя'),
(6, 13, 'вихователь'), (6, 14, 'помічник вихователя');

INSERT INTO app_users (login, password_hash, role, staff_id) VALUES
('admin', 'pbkdf2_sha256$600000$0102030405060708090a0b0c0d0e0f10$wP/J2aI7xR3c9N1vL6mK8tY4zB5qW2eU0oP9sD7fG1h=', 'адміністратор', 1),
('kyrylenko', 'pbkdf2_sha256$600000$1112131415161718191a1b1c1d1e1f20$kL9mN8bV7cX6zA5sD4fG3hJ2kL1pO0iU9yT8rE7wQ6a=', 'вихователь', 2),
('buh_belyaieva', 'pbkdf2_sha256$600000$2122232425262728292a2b2c2d2e2f30$qW1eR2tY3uI4oP5aS6dF7gH8jK9lZ0xC1vB2nM3mN4b=', 'бухгалтер', 3);

DO $$
DECLARE
    v_surnames TEXT[] := ARRAY['Бондаренко','Гаврилюк','Гончаренко','Захарченко','Коваленко','Кравченко','Марченко','Мельник','Петренко','Поліщук','Пономаренко','Савченко','Шевченко','Лисенко','Левченко','Литвиненко','Олійник','Романюк','Вовк','Костенко'];
    v_boys TEXT[] := ARRAY['Олександр','Ярослав','Артем','Михайло','Остап','Назар','Богдан','Захар','Роман','Святослав'];
    v_girls TEXT[] := ARRAY['Анна','Вероніка','Ярина','Марія','Злата','Єва','Катерина','Поліна','Мілана','Дарина','Вікторія','Аліса','Софія'];
    v_grp INT;
    v_cnt INT;
    v_bdate DATE;
    v_gender CHAR(1);
    v_fname TEXT;
    v_lname TEXT;
    v_cid INT;
    v_pid INT;
    i INT;
    g INT;
    v_idx INT := 0;
BEGIN
    FOR g IN 1..6 LOOP
        v_cnt := CASE g WHEN 1 THEN 13 WHEN 2 THEN 17 WHEN 3 THEN 18 WHEN 4 THEN 16 WHEN 5 THEN 19 ELSE 18 END;
        FOR i IN 1..v_cnt LOOP
            v_idx := v_idx + 1;
            v_gender := CASE WHEN v_idx % 2 = 0 THEN 'ж' ELSE 'ч' END;
            v_lname := v_surnames[1 + ((v_idx * 7) % array_length(v_surnames, 1))];
            v_fname := CASE WHEN v_gender = 'ч'
                THEN v_boys[1 + (v_idx % array_length(v_boys, 1))]
                ELSE v_girls[1 + (v_idx % array_length(v_girls, 1))] END;
            v_bdate := CASE g
                WHEN 1 THEN DATE '2024-05-15'
                WHEN 2 THEN DATE '2023-04-10'
                WHEN 3 THEN DATE '2022-05-20'
                WHEN 4 THEN DATE '2022-06-15'
                WHEN 5 THEN DATE '2021-03-12'
                ELSE DATE '2021-02-18'
            END;

            INSERT INTO children (last_name, first_name, patronymic, birth_date, gender, group_id, enrollment_date, address)
            VALUES (v_lname, v_fname, 'Іванівна', v_bdate, v_gender, g, DATE '2026-08-25', 'м. Львів, вул. Садова, ' || v_idx)
            RETURNING id INTO v_cid;

            INSERT INTO parents (last_name, first_name, patronymic, phone, email, workplace)
            VALUES (v_lname, 'Леся', 'Олегівна', '+38050' || LPAD((4000000 + v_idx * 13)::TEXT, 7, '0'), 'parent' || v_idx || '@gmail.com', 'ТОВ «ЛьвівСервіс»')
            RETURNING id INTO v_pid;

            INSERT INTO child_parent (child_id, parent_id, relation) VALUES (v_cid, v_pid, 'мати');

            IF v_idx <= 72 THEN
                INSERT INTO parents (last_name, first_name, patronymic, phone, email, workplace)
                VALUES (v_lname, 'Тарас', 'Іванович', '+38067' || LPAD((5000000 + v_idx * 17)::TEXT, 7, '0'), 'dad' || v_idx || '@gmail.com', 'ПП «ЗахідБуд»')
                RETURNING id INTO v_pid;
                INSERT INTO child_parent (child_id, parent_id, relation) VALUES (v_cid, v_pid, 'батько');
            END IF;
        END LOOP;
    END LOOP;
END $$;

INSERT INTO attendance (child_id, day, status, note)
SELECT
    c.id,
    d::DATE,
    CASE
        WHEN (c.id + EXTRACT(DOY FROM d)::INT) % 9 = 0 THEN 'хворіє'
        WHEN (c.id + EXTRACT(DOY FROM d)::INT) % 13 = 0 THEN 'відсутній'
        ELSE 'присутній'
    END,
    CASE WHEN (c.id + EXTRACT(DOY FROM d)::INT) % 9 = 0 THEN 'довідка' ELSE NULL END
FROM children c
CROSS JOIN generate_series(DATE '2026-09-01', DATE '2026-11-30', INTERVAL '1 day') AS d
WHERE EXTRACT(ISODOW FROM d) NOT IN (6, 7)
  AND d::DATE <> DATE '2026-10-14';

INSERT INTO payments (child_id, period, amount, paid_at, method)
SELECT
    c.id,
    p::DATE,
    fn_monthly_fee(c.id, p::DATE),
    p + INTERVAL '10 days',
    'картка'
FROM children c
CROSS JOIN (VALUES (DATE '2026-09-01'), (DATE '2026-10-01'), (DATE '2026-11-01')) AS m(p)
WHERE fn_monthly_fee(c.id, p::DATE) > 0
  AND NOT (p::DATE = DATE '2026-11-01' AND c.id > 66);
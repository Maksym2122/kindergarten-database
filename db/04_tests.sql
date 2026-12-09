BEGIN;

CREATE TEMP TABLE test_results (
    id SERIAL PRIMARY KEY,
    name TEXT,
    result TEXT
);

CREATE OR REPLACE FUNCTION pg_temp.expect_error(p_name TEXT, p_sql TEXT, p_expected TEXT)
RETURNS VOID LANGUAGE plpgsql AS $$
BEGIN
    EXECUTE p_sql;
    INSERT INTO test_results (name, result) VALUES (p_name, 'FAIL (no error)');
EXCEPTION WHEN OTHERS THEN
    IF SQLERRM ILIKE '%' || p_expected || '%' OR SQLSTATE = p_expected THEN
        INSERT INTO test_results (name, result) VALUES (p_name, 'PASS');
    ELSE
        INSERT INTO test_results (name, result) VALUES (p_name, 'FAIL (' || SQLERRM || ')');
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp.expect_true(p_name TEXT, p_cond BOOLEAN)
RETURNS VOID LANGUAGE plpgsql AS $$
BEGIN
    IF COALESCE(p_cond, FALSE) THEN
        INSERT INTO test_results (name, result) VALUES (p_name, 'PASS');
    ELSE
        INSERT INTO test_results (name, result) VALUES (p_name, 'FAIL');
    END IF;
END;
$$;

SELECT pg_temp.expect_error(
    'CHECK: стать лише ч/ж',
    $$INSERT INTO children (last_name, first_name, birth_date, gender, group_id) VALUES ('Тест','Ян','2024-01-01','x',1)$$,
    'children_gender_check'
);

SELECT pg_temp.expect_error(
    'UNIQUE: телефон батьків',
    $$INSERT INTO parents (last_name, first_name, phone) SELECT 'Дубль','Тест', phone FROM parents LIMIT 1$$,
    'parents_phone_key'
);

SELECT pg_temp.expect_error(
    'FOREIGN KEY: неіснуюча група',
    $$INSERT INTO children (last_name, first_name, birth_date, gender, group_id) VALUES ('Тест','Ян','2024-01-01','ч',999)$$,
    'children_group_id_fkey'
);

SELECT pg_temp.expect_error(
    'UNIQUE: одна відмітка на день',
    $$INSERT INTO attendance (child_id, day, status) VALUES (1, '2026-09-01', 'присутній')$$,
    'attendance_child_id_day_key'
);

SELECT pg_temp.expect_error(
    'Тригер: вік не відповідає групі',
    $$INSERT INTO children (last_name, first_name, birth_date, gender, group_id, enrollment_date) VALUES ('Тестова','Ліна','2024-03-01','ж',5,'2026-12-01')$$,
    'Вік дитини'
);

SELECT pg_temp.expect_error(
    'Тригер: місткість групи',
    $$INSERT INTO children (last_name, first_name, birth_date, gender, group_id, enrollment_date) VALUES
      ('Т1','А','2024-06-01','ч',1,'2026-12-01'),
      ('Т2','Б','2024-06-01','ч',1,'2026-12-01'),
      ('Т3','В','2024-06-01','ч',1,'2026-12-01')$$,
    'Групу заповнено'
);

SELECT pg_temp.expect_error(
    'Тригер: відмітка у вихідний',
    $$INSERT INTO attendance (child_id, day, status) VALUES (1, '2026-12-05', 'присутній')$$,
    'вихідний день'
);

SELECT pg_temp.expect_true(
    'v_group_occupancy: дітей + вільно = місткість',
    NOT EXISTS (SELECT 1 FROM v_group_occupancy WHERE children_count + free_places <> capacity)
);

SELECT pg_temp.expect_true(
    'fn_monthly_fee: дні × ставка',
    (SELECT fn_monthly_fee(30, '2026-10-01') = present_days * 57.00
     FROM v_monthly_attendance WHERE child_id = 30 AND period = '2026-10-01')
);

SELECT pg_temp.expect_true(
    'fn_debts: борг = нараховано - сплачено',
    NOT EXISTS (SELECT 1 FROM fn_debts('2026-11-01') WHERE debt <= 0 OR debt <> accrued - paid)
);

SELECT pg_temp.expect_true(
    'v_monthly_attendance: 21 робочий день у жовтні',
    NOT EXISTS (
        SELECT 1 FROM v_monthly_attendance
        WHERE period = '2026-10-01' AND (present_days + sick_days + absent_days) <> 21
    )
);

SELECT id AS "№", name AS "Перевірка", result AS "Результат" FROM test_results ORDER BY id;

ROLLBACK;
CREATE TABLE age_categories (
    id      SMALLSERIAL PRIMARY KEY,
    name    VARCHAR(50) NOT NULL UNIQUE,
    min_age SMALLINT    NOT NULL CHECK (min_age >= 1),
    max_age SMALLINT    NOT NULL CHECK (max_age > min_age)
);

CREATE TABLE groups (
    id              SERIAL      PRIMARY KEY,
    name            VARCHAR(50) NOT NULL UNIQUE,
    age_category_id SMALLINT    NOT NULL REFERENCES age_categories(id),
    room            VARCHAR(10) NOT NULL,
    capacity        SMALLINT    NOT NULL CHECK (capacity BETWEEN 1 AND 20)
);

CREATE TABLE positions (
    id          SMALLSERIAL   PRIMARY KEY,
    title       VARCHAR(80)   NOT NULL UNIQUE,
    base_salary NUMERIC(10,2) NOT NULL CHECK (base_salary > 0)
);

CREATE TABLE staff (
    id          SERIAL      PRIMARY KEY,
    last_name   VARCHAR(50) NOT NULL,
    first_name  VARCHAR(50) NOT NULL,
    patronymic  VARCHAR(50),
    position_id SMALLINT    NOT NULL REFERENCES positions(id),
    phone       VARCHAR(20) NOT NULL,
    email       VARCHAR(100),
    hire_date   DATE        NOT NULL DEFAULT CURRENT_DATE,
    is_active   BOOLEAN     NOT NULL DEFAULT TRUE
);

CREATE TABLE group_staff (
    group_id INT         NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
    staff_id INT         NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    role     VARCHAR(30) NOT NULL CHECK (role IN ('вихователь', 'помічник вихователя')),
    PRIMARY KEY (group_id, staff_id)
);

CREATE TABLE children (
    id              SERIAL       PRIMARY KEY,
    last_name       VARCHAR(50)  NOT NULL,
    first_name      VARCHAR(50)  NOT NULL,
    patronymic      VARCHAR(50),
    birth_date      DATE         NOT NULL CHECK (birth_date > DATE '2015-01-01'),
    gender          CHAR(1)      NOT NULL CHECK (gender IN ('ч', 'ж')),
    group_id        INT          REFERENCES groups(id) ON DELETE SET NULL,
    enrollment_date DATE         NOT NULL DEFAULT CURRENT_DATE,
    leave_date      DATE,
    address         VARCHAR(200),
    CHECK (leave_date IS NULL OR leave_date >= enrollment_date)
);

CREATE TABLE parents (
    id         SERIAL       PRIMARY KEY,
    last_name  VARCHAR(50)  NOT NULL,
    first_name VARCHAR(50)  NOT NULL,
    patronymic VARCHAR(50),
    phone      VARCHAR(20)  NOT NULL UNIQUE,
    email      VARCHAR(100),
    workplace  VARCHAR(150)
);

CREATE TABLE child_parent (
    child_id  INT         NOT NULL REFERENCES children(id) ON DELETE CASCADE,
    parent_id INT         NOT NULL REFERENCES parents(id) ON DELETE CASCADE,
    relation  VARCHAR(20) NOT NULL CHECK (relation IN ('мати', 'батько', 'опікун')),
    PRIMARY KEY (child_id, parent_id)
);

CREATE TABLE attendance (
    id       BIGSERIAL    PRIMARY KEY,
    child_id INT          NOT NULL REFERENCES children(id) ON DELETE CASCADE,
    day      DATE         NOT NULL,
    status   VARCHAR(12)  NOT NULL CHECK (status IN ('присутній', 'хворіє', 'відсутній')),
    note     VARCHAR(200),
    UNIQUE (child_id, day)
);

CREATE TABLE meal_rates (
    id              SERIAL       PRIMARY KEY,
    age_category_id SMALLINT     NOT NULL REFERENCES age_categories(id),
    daily_rate      NUMERIC(8,2) NOT NULL CHECK (daily_rate > 0),
    valid_from      DATE         NOT NULL,
    UNIQUE (age_category_id, valid_from)
);

CREATE TABLE payments (
    id       SERIAL        PRIMARY KEY,
    child_id INT           NOT NULL REFERENCES children(id) ON DELETE CASCADE,
    period   DATE          NOT NULL CHECK (EXTRACT(DAY FROM period) = 1),
    amount   NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    paid_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    method   VARCHAR(20)   NOT NULL DEFAULT 'картка'
);

CREATE TABLE app_users (
    id            SERIAL       PRIMARY KEY,
    login         VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(20)  NOT NULL CHECK (role IN ('адміністратор', 'вихователь', 'бухгалтер')),
    staff_id      INT          UNIQUE REFERENCES staff(id) ON DELETE SET NULL,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_children_group ON children(group_id);
CREATE INDEX idx_children_name ON children(last_name, first_name);
CREATE INDEX idx_attendance_day ON attendance(day);
CREATE INDEX idx_payments_child_per ON payments(child_id, period);
CREATE INDEX idx_staff_pos ON staff(position_id);
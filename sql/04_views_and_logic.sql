-- 04. Көріністер және брондау уақытының тұтастығын сақтайтын логика.

BEGIN;

-- Бизнес-міндет: берілген аралыққа қолжетімді компьютерлерді параметрлер арқылы табу.
CREATE OR REPLACE FUNCTION find_available_pcs(
    p_start_time timestamptz,
    p_end_time timestamptz,
    p_zone_id integer DEFAULT NULL
)
RETURNS TABLE (pc_id integer, pc_code varchar, zone_name varchar)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    IF p_start_time IS NULL OR p_end_time IS NULL OR p_end_time <= p_start_time THEN
        RAISE EXCEPTION 'Уақыт аралығы дұрыс көрсетілмеген';
    END IF;

    RETURN QUERY
    SELECT p.pc_id, p.pc_code, z.zone_name
    FROM pcs p
    JOIN zones z ON z.zone_id = p.zone_id
    WHERE p.status = 'available'
      AND (p_zone_id IS NULL OR p.zone_id = p_zone_id)
      AND NOT EXISTS (
          SELECT 1 FROM bookings b
          WHERE b.pc_id = p.pc_id AND b.status <> 'cancelled'
            AND b.start_time < p_end_time AND b.end_time > p_start_time
      )
    ORDER BY z.zone_name, p.pc_code;
END;
$$;

-- Бизнес-міндет: осы сәтте бос компьютерлерді көрініс арқылы жылдам көру.
CREATE OR REPLACE VIEW v_available_pcs AS
SELECT p.pc_id, p.pc_code, z.zone_name
FROM pcs p
JOIN zones z ON z.zone_id = p.zone_id
WHERE p.status = 'available'
  AND NOT EXISTS (
      SELECT 1 FROM bookings b
      WHERE b.pc_id = p.pc_id AND b.status <> 'cancelled'
        AND b.start_time <= CURRENT_TIMESTAMP AND b.end_time > CURRENT_TIMESTAMP
  );

-- Бизнес-міндет: сақталған теңгерімді төлемдер мен шығындардың есептелген қалдығымен салыстыру.
CREATE OR REPLACE VIEW v_client_finances AS
WITH top_ups AS (
    SELECT client_id, SUM(amount) AS amount FROM payments GROUP BY client_id
), booking_costs AS (
    SELECT client_id, SUM(total_amount) AS amount
    FROM bookings WHERE status <> 'cancelled' GROUP BY client_id
), bar_costs AS (
    SELECT client_id, SUM(total_amount) AS amount
    FROM bar_orders WHERE status = 'fulfilled' GROUP BY client_id
)
SELECT c.client_id, c.full_name,
       COALESCE(t.amount, 0) AS total_top_ups,
       COALESCE(b.amount, 0) AS booking_expense,
       COALESCE(o.amount, 0) AS bar_expense,
       COALESCE(t.amount, 0) - COALESCE(b.amount, 0) - COALESCE(o.amount, 0) AS calculated_balance,
       c.balance AS stored_balance,
       c.balance - (COALESCE(t.amount, 0) - COALESCE(b.amount, 0) - COALESCE(o.amount, 0)) AS balance_difference
FROM clients c
LEFT JOIN top_ups t ON t.client_id = c.client_id
LEFT JOIN booking_costs b ON b.client_id = c.client_id
LEFT JOIN bar_costs o ON o.client_id = c.client_id;

-- Бизнес-міндет: жаңа немесе өзгертілген брондаудың аймағын, ұзақтығын және уақыт қиылысын тексеру.
-- Компьютер жолын бұғаттау бір компьютерге қатар түсетін брондау әрекеттерін реттейді.
CREATE OR REPLACE FUNCTION validate_booking() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    v_zone_id integer;
    v_pc_status varchar(16);
    v_tariff_zone_id integer;
    v_duration_minutes integer;
BEGIN
    SELECT p.zone_id, p.status INTO v_zone_id, v_pc_status
    FROM pcs p WHERE p.pc_id = NEW.pc_id FOR UPDATE;

    SELECT t.zone_id, t.duration_minutes INTO v_tariff_zone_id, v_duration_minutes
    FROM tariffs t WHERE t.tariff_id = NEW.tariff_id;

    IF v_zone_id IS DISTINCT FROM v_tariff_zone_id THEN
        RAISE EXCEPTION 'Тариф аймағы компьютер аймағына сәйкес келмейді';
    END IF;
    IF EXTRACT(EPOCH FROM NEW.end_time - NEW.start_time) <> v_duration_minutes * 60 THEN
        RAISE EXCEPTION 'Брондау ұзақтығы тарифке сәйкес келмейді';
    END IF;

    IF NEW.status <> 'cancelled' THEN
        IF v_pc_status <> 'available' THEN
            RAISE EXCEPTION 'Компьютер қолжетімсіз';
        END IF;
        IF EXISTS (
            SELECT 1 FROM bookings b
            WHERE b.pc_id = NEW.pc_id AND b.booking_id IS DISTINCT FROM NEW.booking_id
              AND b.status <> 'cancelled'
              AND b.start_time < NEW.end_time AND b.end_time > NEW.start_time
        ) THEN
            RAISE EXCEPTION 'Бұл компьютердің уақыт аралығы басқа брондаумен қиылысады';
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER bookings_validate_trigger
BEFORE INSERT OR UPDATE OF pc_id, tariff_id, start_time, end_time, status
ON bookings FOR EACH ROW EXECUTE FUNCTION validate_booking();

COMMIT;

-- Тексеру мысалдары: бос компьютерлер және теңгерім айырмасы.
SELECT * FROM v_available_pcs ORDER BY zone_name, pc_code;
SELECT * FROM v_client_finances WHERE balance_difference <> 0;

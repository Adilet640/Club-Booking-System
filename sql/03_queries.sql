-- 03. Қолданбалы және талдамалық сұраулар. Сұрауларды ретімен орындауға болады.

-- 1. Бизнес-міндет: соңғы 30 күндегі ойын аймақтарының нақты жүктемесін және аяқталған сессиялардан түскен табысты есептеу.
-- Жүктеме өткен уақыт бөлігі бойынша есептеледі; болашақ брондаулар мен тоқтатылған сессиялар кірмейді.
SELECT z.zone_name,
       COUNT(DISTINCT p.pc_id) AS pc_count,
       COALESCE(ROUND(SUM(EXTRACT(EPOCH FROM
           LEAST(b.end_time, CURRENT_TIMESTAMP) - GREATEST(b.start_time, CURRENT_TIMESTAMP - INTERVAL '30 days'))
           / 60) FILTER (WHERE b.booking_id IS NOT NULL) / (z.capacity * 30 * 24 * 60) * 100, 2), 0) AS utilization_percent,
       COALESCE(SUM(b.total_amount) FILTER (WHERE b.status = 'completed'), 0) AS booking_revenue
FROM zones z
JOIN pcs p ON p.zone_id = z.zone_id
LEFT JOIN bookings b ON b.pc_id = p.pc_id
    AND b.status IN ('active', 'completed')
    AND b.start_time < CURRENT_TIMESTAMP
    AND b.end_time > CURRENT_TIMESTAMP - INTERVAL '30 days'
GROUP BY z.zone_id, z.zone_name, z.capacity
ORDER BY booking_revenue DESC, z.zone_name;

-- 2. Бизнес-міндет: аяқталған брондаулар саны мен табысы бойынша тарифтер рейтингін құру.
SELECT t.tariff_name, z.zone_name,
       COUNT(b.booking_id) AS completed_count,
       COALESCE(SUM(b.total_amount), 0) AS revenue
FROM tariffs t
JOIN zones z ON z.zone_id = t.zone_id
LEFT JOIN bookings b ON b.tariff_id = t.tariff_id AND b.status = 'completed'
GROUP BY t.tariff_id, t.tariff_name, z.zone_name
ORDER BY revenue DESC, completed_count DESC, t.tariff_name;

-- 3. Бизнес-міндет: әр клиенттің компьютерге және барға жұмсаған жалпы шығынын жеке көрсету.
-- Брондалған және белсенді сессиялардың ақысы алдын ала ұсталды деп есептеледі.
WITH booking_costs AS (
    SELECT client_id, SUM(total_amount) AS amount
    FROM bookings WHERE status <> 'cancelled' GROUP BY client_id
), bar_costs AS (
    SELECT client_id, SUM(total_amount) AS amount
    FROM bar_orders WHERE status = 'fulfilled' GROUP BY client_id
)
SELECT c.full_name,
       COALESCE(bc.amount, 0) AS pc_expense,
       COALESCE(bo.amount, 0) AS bar_expense,
       COALESCE(bc.amount, 0) + COALESCE(bo.amount, 0) AS total_expense,
       c.balance
FROM clients c
LEFT JOIN booking_costs bc ON bc.client_id = c.client_id
LEFT JOIN bar_costs bo ON bo.client_id = c.client_id
ORDER BY total_expense DESC, c.full_name;

-- 4. Бизнес-міндет: келесі бір сағат ішінде бос болатын компьютерлерді анықтау.
-- Уақыт аралықтары [басы, соңы) түрінде қаралады: түйісетін брондаулар қиылыспайды.
WITH requested_interval AS (
    SELECT CURRENT_TIMESTAMP AS start_time, CURRENT_TIMESTAMP + INTERVAL '1 hour' AS end_time
)
SELECT p.pc_code, z.zone_name, p.cpu_model, p.gpu_model
FROM pcs p
JOIN zones z ON z.zone_id = p.zone_id
CROSS JOIN requested_interval r
WHERE p.status = 'available'
  AND NOT EXISTS (
      SELECT 1 FROM bookings b
      WHERE b.pc_id = p.pc_id AND b.status <> 'cancelled'
        AND b.start_time < r.end_time AND b.end_time > r.start_time
  )
ORDER BY z.zone_name, p.pc_code;

-- 5. Бизнес-міндет: теңгерімі аз клиенттердің болашақ брондауларын сүзу.
SELECT c.full_name, c.phone, c.balance, p.pc_code, b.start_time, b.total_amount
FROM bookings b
JOIN clients c ON c.client_id = b.client_id
JOIN pcs p ON p.pc_id = b.pc_id
WHERE b.status = 'booked' AND b.start_time > CURRENT_TIMESTAMP AND c.balance < 12000
ORDER BY b.start_time;

-- 6. Бизнес-міндет: компьютерді жөндеуге уақытша ауыстыруды көрсету.
-- Бұл оқу мысалы ROLLBACK арқылы бастапқы деректерді сақтайды.
BEGIN;
UPDATE pcs SET status = 'maintenance'
WHERE pc_code = 'DUO-04' AND status = 'available'
RETURNING pc_id, pc_code, status;
ROLLBACK;

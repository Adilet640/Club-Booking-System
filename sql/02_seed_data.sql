-- 02. Оқу мақсатындағы деректер. Уақыттар іске қосу сәтіне қатысты есептеледі.
-- Клиент балансы: толықтырулар сомасы минус брондау және орындалған бар тапсырыстары.

BEGIN;

INSERT INTO zones (zone_id, zone_name, description, capacity) VALUES
    (1, 'Standard', 'Күнделікті ойынға арналған негізгі аймақ', 6),
    (2, 'VIP', 'Жоғары өнімді жеке ойын аймағы', 4),
    (3, 'Bootcamp', 'Командалық жаттығуға арналған аймақ', 4),
    (4, 'Duo', 'Екі адамдық ойынға арналған аймақ', 4);

INSERT INTO pcs (pc_id, zone_id, pc_code, cpu_model, gpu_model, ram_gb, status) VALUES
    (1, 1, 'STD-01', 'Intel Core i5-13400F', 'GeForce RTX 4060', 16, 'available'),
    (2, 1, 'STD-02', 'Intel Core i5-13400F', 'GeForce RTX 4060', 16, 'available'),
    (3, 1, 'STD-03', 'Intel Core i5-13400F', 'GeForce RTX 4060', 16, 'available'),
    (4, 1, 'STD-04', 'AMD Ryzen 5 7600', 'GeForce RTX 4060', 16, 'available'),
    (5, 1, 'STD-05', 'AMD Ryzen 5 7600', 'GeForce RTX 4060', 16, 'available'),
    (6, 1, 'STD-06', 'AMD Ryzen 5 7600', 'GeForce RTX 4060', 16, 'maintenance'),
    (7, 2, 'VIP-01', 'Intel Core i7-14700K', 'GeForce RTX 4070 Ti', 32, 'available'),
    (8, 2, 'VIP-02', 'Intel Core i7-14700K', 'GeForce RTX 4070 Ti', 32, 'available'),
    (9, 2, 'VIP-03', 'AMD Ryzen 7 7800X3D', 'GeForce RTX 4080', 32, 'available'),
    (10, 2, 'VIP-04', 'AMD Ryzen 7 7800X3D', 'GeForce RTX 4080', 32, 'available'),
    (11, 3, 'BCT-01', 'Intel Core i7-13700F', 'GeForce RTX 4070', 32, 'available'),
    (12, 3, 'BCT-02', 'Intel Core i7-13700F', 'GeForce RTX 4070', 32, 'available'),
    (13, 3, 'BCT-03', 'Intel Core i7-13700F', 'GeForce RTX 4070', 32, 'available'),
    (14, 3, 'BCT-04', 'Intel Core i7-13700F', 'GeForce RTX 4070', 32, 'available'),
    (15, 4, 'DUO-01', 'AMD Ryzen 7 7700', 'GeForce RTX 4070', 32, 'available'),
    (16, 4, 'DUO-02', 'AMD Ryzen 7 7700', 'GeForce RTX 4070', 32, 'available'),
    (17, 4, 'DUO-03', 'AMD Ryzen 7 7700', 'GeForce RTX 4070', 32, 'available'),
    (18, 4, 'DUO-04', 'AMD Ryzen 7 7700', 'GeForce RTX 4070', 32, 'available');

INSERT INTO tariffs (tariff_id, zone_id, tariff_name, duration_minutes, price) VALUES
    (1, 1, 'Standard 1 сағат', 60, 1000),
    (2, 1, 'Standard 3 сағат', 180, 2700),
    (3, 2, 'VIP 1 сағат', 60, 1800),
    (4, 2, 'VIP 3 сағат', 180, 5000),
    (5, 3, 'Bootcamp 1 сағат', 60, 1400),
    (6, 3, 'Bootcamp 3 сағат', 180, 3900),
    (7, 4, 'Duo 1 сағат', 60, 2200),
    (8, 4, 'Duo 3 сағат', 180, 6000);

INSERT INTO clients (client_id, full_name, phone, registered_at, balance) VALUES
    (1, 'Айдана Сәрсенова', '+77010000001', CURRENT_TIMESTAMP - INTERVAL '30 days', 11700),
    (2, 'Нұрсұлтан Әлиев', '+77010000002', CURRENT_TIMESTAMP - INTERVAL '28 days', 11700),
    (3, 'Әйгерім Қасымова', '+77010000003', CURRENT_TIMESTAMP - INTERVAL '25 days', 8300),
    (4, 'Диас Омаров', '+77010000004', CURRENT_TIMESTAMP - INTERVAL '22 days', 9400),
    (5, 'Мәдина Жақыпова', '+77010000005', CURRENT_TIMESTAMP - INTERVAL '20 days', 6600),
    (6, 'Арман Төлегенов', '+77010000006', CURRENT_TIMESTAMP - INTERVAL '18 days', 4400),
    (7, 'Әлия Бекенова', '+77010000007', CURRENT_TIMESTAMP - INTERVAL '16 days', 6200),
    (8, 'Ерлан Сейітов', '+77010000008', CURRENT_TIMESTAMP - INTERVAL '14 days', 5550);

-- Төленген брондаулар және ақы алынбаған тоқтатылған брондау.
INSERT INTO bookings (booking_id, client_id, pc_id, tariff_id, start_time, end_time, status, total_amount) VALUES
    (1, 1, 1, 1, CURRENT_TIMESTAMP - INTERVAL '6 days', CURRENT_TIMESTAMP - INTERVAL '6 days' + INTERVAL '1 hour', 'completed', 1000),
    (2, 2, 7, 3, CURRENT_TIMESTAMP - INTERVAL '5 days', CURRENT_TIMESTAMP - INTERVAL '5 days' + INTERVAL '1 hour', 'completed', 1800),
    (3, 3, 11, 5, CURRENT_TIMESTAMP - INTERVAL '4 days', CURRENT_TIMESTAMP - INTERVAL '4 days' + INTERVAL '1 hour', 'completed', 1400),
    (4, 4, 15, 7, CURRENT_TIMESTAMP - INTERVAL '3 days', CURRENT_TIMESTAMP - INTERVAL '3 days' + INTERVAL '1 hour', 'completed', 2200),
    (5, 5, 2, 2, CURRENT_TIMESTAMP - INTERVAL '2 days', CURRENT_TIMESTAMP - INTERVAL '2 days' + INTERVAL '3 hours', 'completed', 2700),
    (6, 6, 8, 4, CURRENT_TIMESTAMP - INTERVAL '1 day', CURRENT_TIMESTAMP - INTERVAL '1 day' + INTERVAL '3 hours', 'completed', 5000),
    (7, 7, 12, 5, CURRENT_TIMESTAMP - INTERVAL '1 day', CURRENT_TIMESTAMP - INTERVAL '1 day' + INTERVAL '1 hour', 'completed', 1400),
    (8, 1, 3, 1, CURRENT_TIMESTAMP - INTERVAL '30 minutes', CURRENT_TIMESTAMP + INTERVAL '30 minutes', 'active', 1000),
    (9, 2, 9, 4, CURRENT_TIMESTAMP + INTERVAL '2 hours', CURRENT_TIMESTAMP + INTERVAL '5 hours', 'booked', 5000),
    (10, 3, 13, 5, CURRENT_TIMESTAMP - INTERVAL '20 minutes', CURRENT_TIMESTAMP + INTERVAL '40 minutes', 'active', 1400),
    (11, 4, 16, 7, CURRENT_TIMESTAMP + INTERVAL '3 hours', CURRENT_TIMESTAMP + INTERVAL '4 hours', 'booked', 2200),
    (12, 8, 4, 1, CURRENT_TIMESTAMP + INTERVAL '1 day', CURRENT_TIMESTAMP + INTERVAL '1 day 1 hour', 'cancelled', 0),
    (13, 8, 5, 1, CURRENT_TIMESTAMP - INTERVAL '8 hours', CURRENT_TIMESTAMP - INTERVAL '7 hours', 'completed', 1000);

-- Төлемдер тек клиент теңгерімін толықтыруды тіркейді; шығын брондау мен бар кестелерінде сақталады.
INSERT INTO payments (payment_id, client_id, amount, payment_method, paid_at, reference_code) VALUES
    (1, 1, 10000, 'card', CURRENT_TIMESTAMP - INTERVAL '10 days', 'TOP-0001'),
    (2, 1, 5000, 'qr', CURRENT_TIMESTAMP - INTERVAL '2 days', 'TOP-0002'),
    (3, 2, 20000, 'card', CURRENT_TIMESTAMP - INTERVAL '9 days', 'TOP-0003'),
    (4, 3, 12000, 'qr', CURRENT_TIMESTAMP - INTERVAL '8 days', 'TOP-0004'),
    (5, 4, 15000, 'cash', CURRENT_TIMESTAMP - INTERVAL '7 days', 'TOP-0005'),
    (6, 5, 10000, 'card', CURRENT_TIMESTAMP - INTERVAL '6 days', 'TOP-0006'),
    (7, 6, 10000, 'qr', CURRENT_TIMESTAMP - INTERVAL '5 days', 'TOP-0007'),
    (8, 7, 8000, 'cash', CURRENT_TIMESTAMP - INTERVAL '4 days', 'TOP-0008'),
    (9, 8, 7000, 'card', CURRENT_TIMESTAMP - INTERVAL '3 days', 'TOP-0009');

INSERT INTO bar_orders (bar_order_id, client_id, item_name, quantity, unit_price, status, ordered_at) VALUES
    (1, 1, 'Кофе', 2, 400, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '6 days'),
    (2, 1, 'Су', 2, 250, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '1 hour'),
    (3, 2, 'Сэндвич', 1, 1500, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '5 days'),
    (4, 3, 'Энергетикалық сусын', 1, 900, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '4 days'),
    (5, 4, 'Пицца тілімі', 2, 600, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '3 days'),
    (6, 5, 'Шай', 2, 350, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '2 days'),
    (7, 6, 'Су', 2, 300, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '1 day'),
    (8, 7, 'Шоколад', 1, 400, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '1 day'),
    (9, 8, 'Шай', 1, 450, 'fulfilled', CURRENT_TIMESTAMP - INTERVAL '8 hours'),
    (10, 8, 'Сэндвич', 1, 1500, 'cancelled', CURRENT_TIMESTAMP - INTERVAL '7 hours');

-- Айқын Негізгі кілт PK мәндерінен кейін сәйкестендіргіш тізбектерін келесі жазбаға жылжыту.
SELECT setval(pg_get_serial_sequence('zones', 'zone_id'), (SELECT max(zone_id) FROM zones));
SELECT setval(pg_get_serial_sequence('pcs', 'pc_id'), (SELECT max(pc_id) FROM pcs));
SELECT setval(pg_get_serial_sequence('tariffs', 'tariff_id'), (SELECT max(tariff_id) FROM tariffs));
SELECT setval(pg_get_serial_sequence('clients', 'client_id'), (SELECT max(client_id) FROM clients));
SELECT setval(pg_get_serial_sequence('bookings', 'booking_id'), (SELECT max(booking_id) FROM bookings));
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'), (SELECT max(payment_id) FROM payments));
SELECT setval(pg_get_serial_sequence('bar_orders', 'bar_order_id'), (SELECT max(bar_order_id) FROM bar_orders));

COMMIT;

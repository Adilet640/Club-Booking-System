# pgAdmin 4 және Render

## Бір деректер қорына қосылу

1. Render қызметінің **Environment** бөлімінен `DATABASE_URL` мәнін алыңыз. Оны жарияламаңыз.
2. Жол түрі: `postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE?sslmode=require`. Құпиясөздегі `%xx` таңбаларын URL пішімінен ашыңыз. Neon үшін `PORT` әдетте `5432`.
3. pgAdmin 4 ішінен **Register → Server** таңдаңыз. **General → Name**: `Club Booking Neon`.
4. **Connection** қойындысына Host, Port, Maintenance database, Username және Password өрістерін URL құрамынан енгізіңіз. **SSL → SSL mode** мәні `Require` болсын. Сақтаңыз.
5. **Query Tool** ішінде `SELECT * FROM bookings ORDER BY booking_id DESC LIMIT 20;` орындаңыз. Сайттағы жаңа бронь осы кестеде көрінеді. Клиенттерді көру: `SELECT client_id, full_name, phone FROM clients ORDER BY client_id DESC;`.

## Render

`club-booking-system` қызметінің **Environment** бөлімінде төмендегі құпия айнымалыларды орнатыңыз:

- `DATABASE_URL`: Neon қосылу жолы.
- `ADMIN_USER`: әкімші логині (мысалы, `admin`).
- `ADMIN_PASSWORD`: ұзын кездейсоқ құпиясөз.
- `SESSION_SECRET`: кемінде 32 кездейсоқ байттан алынған бөлек мән.

`NODE_ENV=production` мәнін сақтаңыз. Айнымалыларды кодқа немесе ZIP мұрағатына енгізбеңіз. `main` тармағын GitHub-қа жіберген соң Render автоматты орналастыруын тексеріңіз; қажет болса **Manual Deploy → Deploy latest commit** таңдаңыз. `/api/health` `{"status":"ok"}` қайтаруы тиіс. Клиент беті `/`, әкімші беті `/admin`.

Клиент броні алдын ала төлемсіз, `total_amount=0` күйінде тіркеледі; төлем клубта жүргізіледі. Телефон бойынша бронь қарау SMS арқылы расталмайды, сондықтан бұл оқу жобасындағы мүмкіндікті нақты клиент деректеріне қолданбас бұрын телефонды растауды қосу керек.

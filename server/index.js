const express = require('express');
const path = require('path');
const pool = require('./db');
const initDb = require('./init-db');
const auth = require('./auth');
const publicApi = require('./public-api');

const app = express();
app.use(express.json());
app.get('/admin', (_req,res)=>res.sendFile(path.join(__dirname,'../public/admin.html')));
app.use(express.static(path.join(__dirname, '../public'), { index: 'index.html' }));
app.use('/api/public', publicApi);
const route = express.Router();
route.post('/auth/login', auth.login);
route.post('/auth/logout', auth.logout);
route.get('/auth/session', auth.session);
route.use((req, res, next) => req.path === '/health' ? next() : auth.requireAdmin(req, res, next));
const statuses = ['booked', 'active', 'completed', 'cancelled'];
const pcStatuses = ['available', 'maintenance', 'retired'];
const methods = ['cash', 'card', 'qr'];
const bad = (message, status = 400) => Object.assign(new Error(message), { status });
const id = v => Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : null;
const money = v => Number.isFinite(Number(v)) && Number(v) > 0 ? Number(v) : null;
const must = (v, message) => { if (!v) throw bad(message); return v; };

route.get('/health', async (_req, res, next) => {
  try { await pool.query('SELECT 1'); res.json({ status: 'ok' }); } catch (e) { next(e); }
});
route.get('/zones', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT z.*, COUNT(p.pc_id)::integer AS pc_count FROM zones z LEFT JOIN pcs p USING (zone_id) GROUP BY z.zone_id ORDER BY z.zone_id')).rows); } catch (e) { next(e); }
});
route.get('/pcs', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT p.*, z.zone_name, EXISTS (SELECT 1 FROM v_available_pcs v WHERE v.pc_id = p.pc_id) AS free_now FROM pcs p JOIN zones z USING (zone_id) ORDER BY z.zone_id, p.pc_code')).rows); } catch (e) { next(e); }
});
route.patch('/pcs/:id/status', async (req, res, next) => {
  const client = await pool.connect();
  try {
    must(pcStatuses.includes(req.body.status), 'Компьютер күйі дұрыс емес');
    await client.query('BEGIN');
    const pc = await client.query('SELECT pc_id FROM pcs WHERE pc_id=$1 FOR UPDATE', [must(id(req.params.id), 'Компьютер нөмірі дұрыс емес')]);
    must(pc.rowCount, 'Компьютер табылмады');
    if (req.body.status !== 'available') {
      const conflict = await client.query("SELECT 1 FROM bookings WHERE pc_id=$1 AND status IN ('booked','active') AND end_time>now() LIMIT 1", [req.params.id]);
      if (conflict.rowCount) throw bad('Компьютерде алдағы немесе белсенді брондау бар', 409);
    }
    const result = await client.query('UPDATE pcs SET status=$1 WHERE pc_id=$2 RETURNING *', [req.body.status, req.params.id]);
    await client.query('COMMIT'); res.json(result.rows[0]);
  } catch (e) { await client.query('ROLLBACK'); next(e); } finally { client.release(); }
});
route.get('/tariffs', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT t.*, z.zone_name FROM tariffs t JOIN zones z USING (zone_id) ORDER BY z.zone_id, t.duration_minutes')).rows); } catch (e) { next(e); }
});
route.get('/clients', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT c.*, f.total_top_ups, f.booking_expense, f.bar_expense, f.calculated_balance, f.balance_difference FROM clients c JOIN v_client_finances f USING (client_id) ORDER BY c.client_id')).rows); } catch (e) { next(e); }
});
route.post('/clients', async (req, res, next) => {
  try {
    const name = must(String(req.body.full_name || '').trim(), 'Клиенттің аты-жөнін енгізіңіз');
    const phone = must(String(req.body.phone || '').trim(), 'Телефон нөмірін енгізіңіз');
    res.status(201).json((await pool.query('INSERT INTO clients (full_name, phone) VALUES ($1,$2) RETURNING *', [name, phone])).rows[0]);
  } catch (e) { next(e); }
});
route.get('/bookings', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT b.*, c.full_name, p.pc_code, z.zone_name, t.tariff_name FROM bookings b JOIN clients c USING (client_id) JOIN pcs p USING (pc_id) JOIN zones z ON z.zone_id=p.zone_id JOIN tariffs t USING (tariff_id) ORDER BY b.start_time DESC')).rows); } catch (e) { next(e); }
});
route.get('/available-pcs', async (req, res, next) => {
  try {
    const start = new Date(req.query.start_time), end = new Date(req.query.end_time);
    must(!isNaN(start) && !isNaN(end) && end > start, 'Уақыт аралығы дұрыс емес');
    const zone = req.query.zone_id ? must(id(req.query.zone_id), 'Аймақ дұрыс емес') : null;
    res.json((await pool.query('SELECT * FROM find_available_pcs($1,$2,$3)', [start, end, zone])).rows);
  } catch (e) { next(e); }
});
route.post('/bookings', async (req, res, next) => {
  const client = await pool.connect();
  try {
    const clientId = must(id(req.body.client_id), 'Клиентті таңдаңыз');
    const pcId = must(id(req.body.pc_id), 'Компьютерді таңдаңыз');
    const tariffId = must(id(req.body.tariff_id), 'Тарифті таңдаңыз');
    const start = new Date(req.body.start_time);
    must(!isNaN(start) && start > new Date(), 'Басталу уақыты болашақта болуы тиіс');
    await client.query('BEGIN');
    const tariff = (await client.query('SELECT duration_minutes, price, is_active FROM tariffs WHERE tariff_id=$1', [tariffId])).rows[0];
    must(tariff?.is_active, 'Тариф қолжетімсіз');
    const end = new Date(start.getTime() + tariff.duration_minutes * 60000);
    const row = (await client.query("INSERT INTO bookings (client_id,pc_id,tariff_id,start_time,end_time,status,total_amount) VALUES ($1,$2,$3,$4,$5,'booked',$6) RETURNING *", [clientId, pcId, tariffId, start, end, tariff.price])).rows[0];
    const charged = await client.query('UPDATE clients SET balance=balance-$1 WHERE client_id=$2 AND balance >= $1 RETURNING client_id', [tariff.price, clientId]);
    must(charged.rowCount, 'Клиент теңгерімі жеткіліксіз');
    await client.query('COMMIT'); res.status(201).json(row);
  } catch (e) { await client.query('ROLLBACK'); next(e); } finally { client.release(); }
});
route.patch('/bookings/:id/status', async (req, res, next) => {
  const client = await pool.connect();
  try {
    const bookingId = must(id(req.params.id), 'Брондау нөмірі дұрыс емес');
    const nextStatus = must(statuses.includes(req.body.status) && req.body.status, 'Брондау күйі дұрыс емес');
    await client.query('BEGIN');
    const current = (await client.query('SELECT * FROM bookings WHERE booking_id=$1 FOR UPDATE', [bookingId])).rows[0];
    must(current, 'Брондау табылмады');
    const allowed = { booked: ['active', 'cancelled'], active: ['completed', 'cancelled'], completed: [], cancelled: [] };
    must(allowed[current.status].includes(nextStatus), 'Брондау күйін бұлай өзгертуге болмайды');
    if (nextStatus === 'active') must(new Date(current.end_time) > new Date(), 'Бұл брондаудың уақыты өтті');
    const result = (await client.query("UPDATE bookings SET status=$1::varchar, total_amount=CASE WHEN $1::varchar='cancelled' THEN 0 ELSE total_amount END WHERE booking_id=$2 RETURNING *", [nextStatus, bookingId])).rows[0];
    if (nextStatus === 'cancelled') await client.query('UPDATE clients SET balance=balance+$1 WHERE client_id=$2', [current.total_amount, current.client_id]);
    await client.query('COMMIT'); res.json(result);
  } catch (e) { await client.query('ROLLBACK'); next(e); } finally { client.release(); }
});
route.post('/payments', async (req, res, next) => {
  const client = await pool.connect();
  try {
    const clientId = must(id(req.body.client_id), 'Клиентті таңдаңыз');
    const amount = must(money(req.body.amount), 'Төлем сомасы оң болуы тиіс');
    must(methods.includes(req.body.payment_method), 'Төлем түрі дұрыс емес');
    await client.query('BEGIN');
    const payment = (await client.query('INSERT INTO payments (client_id,amount,payment_method) VALUES ($1,$2,$3) RETURNING *', [clientId, amount, req.body.payment_method])).rows[0];
    await client.query('UPDATE clients SET balance=balance+$1 WHERE client_id=$2', [amount, clientId]);
    await client.query('COMMIT'); res.status(201).json(payment);
  } catch (e) { await client.query('ROLLBACK'); next(e); } finally { client.release(); }
});
route.get('/payments', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT p.*, c.full_name FROM payments p JOIN clients c USING (client_id) ORDER BY p.paid_at DESC')).rows); } catch (e) { next(e); }
});
route.post('/bar-orders', async (req, res, next) => {
  const client = await pool.connect();
  try {
    const clientId = must(id(req.body.client_id), 'Клиентті таңдаңыз');
    const item = must(String(req.body.item_name || '').trim(), 'Тауар атауын енгізіңіз');
    const quantity = must(id(req.body.quantity), 'Саны оң болуы тиіс');
    const price = must(money(req.body.unit_price), 'Бағасы оң болуы тиіс');
    const amount = Math.round(quantity * price * 100) / 100;
    await client.query('BEGIN');
    const row = (await client.query("INSERT INTO bar_orders (client_id,item_name,quantity,unit_price,status) VALUES ($1,$2,$3,$4,'fulfilled') RETURNING *", [clientId, item, quantity, price])).rows[0];
    const charged = await client.query('UPDATE clients SET balance=balance-$1 WHERE client_id=$2 AND balance >= $1 RETURNING client_id', [amount, clientId]);
    must(charged.rowCount, 'Клиент теңгерімі жеткіліксіз');
    await client.query('COMMIT'); res.status(201).json(row);
  } catch (e) { await client.query('ROLLBACK'); next(e); } finally { client.release(); }
});
route.get('/bar-orders', async (_req, res, next) => {
  try { res.json((await pool.query('SELECT o.*, c.full_name FROM bar_orders o JOIN clients c USING (client_id) ORDER BY o.ordered_at DESC')).rows); } catch (e) { next(e); }
});
route.get(['/reports', '/analytics'], async (_req, res, next) => {
  try {
    const [zones, tariffs, clients, lowBalance] = await Promise.all([
      pool.query(`SELECT z.zone_name,
        COUNT(DISTINCT p.pc_id)::integer AS pc_count,
        COUNT(b.booking_id) FILTER (WHERE b.status='completed')::integer AS completed_count,
        COALESCE(ROUND(SUM(EXTRACT(EPOCH FROM
          LEAST(b.end_time, CURRENT_TIMESTAMP) - GREATEST(b.start_time, CURRENT_TIMESTAMP - INTERVAL '30 days'))
          / 60) FILTER (WHERE b.booking_id IS NOT NULL) / (z.capacity * 30 * 24 * 60) * 100, 2), 0) AS utilization_percent,
        COALESCE(SUM(b.total_amount) FILTER (WHERE b.status='completed'),0) AS revenue
        FROM zones z JOIN pcs p USING(zone_id)
        LEFT JOIN bookings b ON b.pc_id=p.pc_id AND b.status IN ('active','completed')
          AND b.start_time<CURRENT_TIMESTAMP AND b.end_time>CURRENT_TIMESTAMP-INTERVAL '30 days'
        GROUP BY z.zone_id,z.zone_name,z.capacity ORDER BY revenue DESC`),
      pool.query("SELECT t.tariff_name, z.zone_name, COUNT(b.booking_id)::integer AS completed_count, COALESCE(SUM(b.total_amount),0) AS revenue FROM tariffs t JOIN zones z USING(zone_id) LEFT JOIN bookings b ON b.tariff_id=t.tariff_id AND b.status='completed' GROUP BY t.tariff_id,z.zone_name ORDER BY revenue DESC"),
      pool.query("SELECT full_name, booking_expense, bar_expense, booking_expense+bar_expense AS total_expense, stored_balance FROM v_client_finances ORDER BY total_expense DESC LIMIT 8"),
      pool.query("SELECT c.full_name,c.balance,p.pc_code,b.start_time,b.total_amount FROM bookings b JOIN clients c USING(client_id) JOIN pcs p USING(pc_id) WHERE b.status='booked' AND b.start_time>now() AND c.balance<12000 ORDER BY b.start_time")
    ]);
    res.json({ zones: zones.rows, tariffs: tariffs.rows, clients: clients.rows, low_balance: lowBalance.rows });
  } catch (e) { next(e); }
});
app.use('/api', route);
app.use((err, _req, res, _next) => {
  console.error(err);
  const message = err.code === 'P0001' && /қиылысады/.test(err.message) ? 'Бұл компьютер таңдалған уақыт аралығында бос емес' : err.message;
  const status = err.status || (err.code === '23505' ? 409 : err.code === 'P0001' ? 409 : err.code?.startsWith('23') ? 400 : 500);
  res.status(status).json({ error: status === 500 ? 'Сервер қатесі' : message });
});

async function start() {
  await initDb();
  const port = process.env.PORT || 3000;
  app.listen(port, '0.0.0.0', () => console.log(`Сервер ${port} портында іске қосылды`));
}
if (require.main === module) start().catch(e => { console.error(e); process.exit(1); });
module.exports = { app, start };

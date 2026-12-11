const crypto = require('crypto');
const sessions = new Map();
const COOKIE = 'club_admin';
const MAX_AGE = 8 * 60 * 60 * 1000;
const secret = () => process.env.SESSION_SECRET || (process.env.NODE_ENV === 'production' ? null : 'local-session-secret');
const password = () => process.env.ADMIN_PASSWORD || (process.env.NODE_ENV === 'production' ? null : 'admin123');
const username = () => process.env.ADMIN_USER || 'admin';
function token(req) { return (req.headers.cookie || '').split(';').map(x => x.trim()).find(x => x.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1); }
function signature(value) { return crypto.createHmac('sha256', secret()).update(value).digest('hex'); }
function authenticated(req) {
  const value = token(req);
  if (!value || !secret()) return false;
  const [id, mac] = value.split('.');
  if (!id || !mac || mac.length !== 64 || !crypto.timingSafeEqual(Buffer.from(mac), Buffer.from(signature(id)))) return false;
  const expiry = sessions.get(id);
  if (!expiry || expiry < Date.now()) { sessions.delete(id); return false; }
  return true;
}
function requireAdmin(req, res, next) { if (!authenticated(req)) return res.status(401).json({ error: 'Әкімші ретінде кіріңіз' }); next(); }
function setCookie(res, value, age) { res.setHeader('Set-Cookie', `${COOKIE}=${value}; HttpOnly; SameSite=Strict; Path=/api; Max-Age=${age}${process.env.NODE_ENV === 'production' ? '; Secure' : ''}`); }
function equal(a, b) { const x=Buffer.from(String(a||'')), y=Buffer.from(String(b||'')); return x.length===y.length && crypto.timingSafeEqual(x,y); }
function login(req, res) {
  if (!password() || !secret()) return res.status(503).json({ error: 'Әкімші баптауы толық емес' });
  if (!equal(req.body?.username, username()) || !equal(req.body?.password, password())) return res.status(401).json({ error: 'Қате логин немесе құпиясөз' });
  const id = crypto.randomBytes(32).toString('hex');
  sessions.set(id, Date.now() + MAX_AGE);
  setCookie(res, `${id}.${signature(id)}`, MAX_AGE / 1000);
  res.json({ authenticated: true });
}
function logout(req, res) { const id=token(req)?.split('.')[0]; if(id) sessions.delete(id); setCookie(res, '', 0); res.json({ authenticated: false }); }
function session(req, res) { res.json({ authenticated: authenticated(req) }); }
module.exports = { requireAdmin, login, logout, session };

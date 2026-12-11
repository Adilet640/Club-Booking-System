const crypto = require('crypto');
const sessions = new Map();
const COOKIE = 'club_admin';
const MAX_AGE = 8 * 60 * 60 * 1000;
const password = () => process.env.ADMIN_PASSWORD || (process.env.NODE_ENV === 'production' ? null : 'admin123');
function token(req) { return (req.headers.cookie || '').split(';').map(x => x.trim()).find(x => x.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1); }
function authenticated(req) {
  const value = token(req);
  const expiry = value && sessions.get(value);
  if (!expiry || expiry < Date.now()) { if (value) sessions.delete(value); return false; }
  return true;
}
function requireAdmin(req, res, next) { if (!authenticated(req)) return res.status(401).json({ error: 'Әкімші ретінде кіріңіз' }); next(); }
function setCookie(res, value, age) { res.setHeader('Set-Cookie', `${COOKIE}=${value}; HttpOnly; SameSite=Strict; Path=/api; Max-Age=${age}${process.env.NODE_ENV === 'production' ? '; Secure' : ''}`); }
function login(req, res) {
  const configured = password();
  if (!configured) return res.status(503).json({ error: 'ADMIN_PASSWORD орнатылмаған' });
  const supplied = String(req.body?.password || '');
  const a = Buffer.from(supplied), b = Buffer.from(configured);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return res.status(401).json({ error: 'Құпиясөз дұрыс емес' });
  const value = crypto.randomBytes(32).toString('hex');
  sessions.set(value, Date.now() + MAX_AGE);
  setCookie(res, value, MAX_AGE / 1000);
  res.json({ authenticated: true });
}
function logout(req, res) { sessions.delete(token(req)); setCookie(res, '', 0); res.json({ authenticated: false }); }
function session(req, res) { res.json({ authenticated: authenticated(req) }); }
module.exports = { requireAdmin, login, logout, session };

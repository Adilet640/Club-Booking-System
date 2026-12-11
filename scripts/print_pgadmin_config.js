// Run locally with DATABASE_URL set. Never save the output in the repository.
const value = process.env.DATABASE_URL;
if (!value) {
  console.error('DATABASE_URL is not set.');
  process.exit(1);
}
let url;
try { url = new URL(value); } catch { console.error('DATABASE_URL is invalid.'); process.exit(1); }
if (!['postgres:', 'postgresql:'].includes(url.protocol)) {
  console.error('DATABASE_URL must use postgres:// or postgresql://.');
  process.exit(1);
}
const database = decodeURIComponent(url.pathname.slice(1));
if (!url.hostname || !database || !url.username) {
  console.error('DATABASE_URL is missing host, database or username.');
  process.exit(1);
}
console.log(`Host name/address: ${url.hostname}`);
console.log(`Port: ${url.port || '5432'}`);
console.log(`Maintenance database: ${database}`);
console.log(`Username: ${decodeURIComponent(url.username)}`);
console.log(`Password: ${decodeURIComponent(url.password)}`);
console.log('SSL mode: Require');

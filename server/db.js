const { Pool } = require('pg');

if (!process.env.DATABASE_URL) {
  throw new Error('DATABASE_URL ортасының айнымалысы орнатылмаған');
}

const connection = new URL(process.env.DATABASE_URL);
const isNeon = connection.hostname.endsWith('.neon.tech');
if (isNeon) connection.searchParams.delete('sslmode');

const pool = new Pool({
  connectionString: connection.toString(),
  ssl: isNeon ? { rejectUnauthorized: true } : undefined,
  max: 5,
  connectionTimeoutMillis: 10000,
  idleTimeoutMillis: 30000,
});

module.exports = pool;

const fs = require('fs');
const path = require('path');
const pool = require('./db');

async function initDb() {
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    await client.query('SELECT pg_advisory_xact_lock($1)', [74016001]);
    const { rows: [{ exists }] } = await client.query("SELECT to_regclass('public.zones') IS NOT NULL AS exists");
    if (!exists) {
      const schema = fs.readFileSync(path.join(__dirname, '../sql/01_schema.sql'), 'utf8');
      await client.query(schema.replace(/^\s*(BEGIN|COMMIT);\s*$/gm, ''));
    }
    const { rows: [{ count }] } = await client.query('SELECT COUNT(*)::integer AS count FROM zones');
    if (count === 0) {
      const seed = fs.readFileSync(path.join(__dirname, '../sql/02_seed_data.sql'), 'utf8');
      await client.query(seed.replace(/^\s*(BEGIN|COMMIT);\s*$/gm, ''));
    }
    const logic = fs.readFileSync(path.join(__dirname, '../sql/04_views_and_logic.sql'), 'utf8');
    await client.query('DROP TRIGGER IF EXISTS bookings_validate_trigger ON bookings');
    await client.query(logic.replace(/^\s*(BEGIN|COMMIT);\s*$/gm, ''));
    await client.query('COMMIT');
  } catch (error) {
    await client.query('ROLLBACK');
    throw error;
  } finally {
    client.release();
  }
}
module.exports = initDb;

const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');

const fixtures = {
  '/zones': [{ zone_id: 1, zone_name: 'Standard', pc_count: 1 }],
  '/pcs': [{ pc_id: 1, zone_id: 1, pc_code: 'STD-01', zone_name: 'Standard', cpu_model: 'Intel', gpu_model: 'GeForce', ram_gb: 16, status: 'available', free_now: true }],
  '/tariffs': [{ tariff_id: 1, zone_id: 1, tariff_name: 'Standard 1 сағат', duration_minutes: 60, price: '1000', is_active: true }],
  '/clients': [{ client_id: 1, full_name: 'Айдана Сәрсенова', phone: '+77010000001', balance: '5000', total_top_ups: '10000', booking_expense: '4000', bar_expense: '1000' }],
  '/bookings': [{ booking_id: 1, client_id: 1, pc_id: 1, tariff_id: 1, start_time: '2026-12-12T10:00:00Z', end_time: '2026-12-12T11:00:00Z', status: 'booked', total_amount: '1000', full_name: 'Айдана Сәрсенова', pc_code: 'STD-01', zone_name: 'Standard', tariff_name: 'Standard 1 сағат' }],
  '/payments': [],
  '/bar-orders': [],
  '/reports': { zones: [{ zone_name: 'Standard', pc_count: 1, utilization_percent: '0.25', completed_count: 1, revenue: '1000' }], tariffs: [], clients: [], low_balance: [] }
};
const tick = () => new Promise(resolve => setTimeout(resolve, 0));

test('төрт бөлім деректерді көрсетеді және бос мән шығармайды', async () => {
  const html = fs.readFileSync(path.join(__dirname, '../public/index.html'), 'utf8').replace('<script defer src="/js/app.js"></script>', '');
  const js = fs.readFileSync(path.join(__dirname, '../public/js/app.js'), 'utf8');
  const dom = new JSDOM(html, { url: 'http://localhost/', runScripts: 'dangerously' });
  dom.window.fetch = async url => ({ ok: true, json: async () => fixtures[String(url).replace('/api', '')] });
  dom.window.eval(js);
  await tick();
  for (const [page, label] of [['pcs', 'Орындар және ПК'], ['bookings', 'Брондау'], ['clients', 'Клиенттер мен төлемдер'], ['reports', 'Есептер (SQL)']]) {
    dom.window.document.querySelector(`[data-page="${page}"]`).click();
    const main = dom.window.document.querySelector('#main').textContent;
    assert.ok(main.includes(label));
    assert.ok(!main.includes('undefined'));
  }
  assert.match(dom.window.document.querySelector('#main').textContent, /0.25%/);
  dom.window.document.querySelector('[data-page="bookings"]').click();
  const form = dom.window.document.querySelector('#booking-form');
  for (const name of ['client_id', 'pc_id', 'tariff_id']) form.elements.namedItem(name).value = '1';
  dom.window.fetch = async () => ({ ok: false, json: async () => ({ error: 'Бұл компьютер таңдалған уақыт аралығында бос емес' }) });
  form.dispatchEvent(new dom.window.Event('submit', { bubbles: true, cancelable: true }));
  await tick();
  assert.match(dom.window.document.querySelector('#toast').textContent, /бос емес/);
  assert.equal(dom.window.document.querySelector('#toast').hidden, false);
  dom.window.close();
});

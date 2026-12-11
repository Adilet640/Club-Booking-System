const {test}=require('node:test');
const assert=require('node:assert/strict');
process.env.DATABASE_URL ||= 'postgresql://test:test@localhost:5432/test';
const {app}=require('../server/index');
test('әкімші API сессиясыз жабық; кіріп шығу жұмыс істейді',async()=>{
 const server=app.listen(0);const base=`http://127.0.0.1:${server.address().port}`;
 try{
  for(const p of ['/clients','/payments','/bar-orders','/bookings','/reports','/analytics'])assert.equal((await fetch(base+'/api'+p)).status,401);
  assert.equal((await fetch(base+'/api/bookings',{method:'POST',headers:{'content-type':'application/json'},body:'{}'})).status,401);
  assert.equal((await fetch(base+'/api/auth/login',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({username:'admin',password:'wrong'})})).status,401);
  const login=await fetch(base+'/api/auth/login',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({username:'admin',password:'admin123'})});assert.equal(login.status,200);
  const cookie=login.headers.get('set-cookie').split(';')[0];assert.equal((await (await fetch(base+'/api/auth/session',{headers:{cookie}})).json()).authenticated,true);
  await fetch(base+'/api/auth/logout',{method:'POST',headers:{cookie}});assert.equal((await (await fetch(base+'/api/auth/session',{headers:{cookie}})).json()).authenticated,false);
 }finally{server.close()}
});

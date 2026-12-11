const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');
const read = file => fs.readFileSync(path.join(__dirname,'../public',file),'utf8');
const tick = () => new Promise(resolve=>setTimeout(resolve,0));
test('әкімші беті сессиясыз жабық және құпиясөз көрсетілмейді',async()=>{
 const html=read('admin.html').replace('<script defer src="/js/app.js"></script>','');
 assert.doesNotMatch(html,/admin123/);
 const dom=new JSDOM(html,{url:'http://localhost/admin',runScripts:'dangerously'});
 const calls=[];
 dom.window.fetch=async url=>{calls.push(String(url));return {ok:true,json:async()=>({authenticated:false})}};
 dom.window.eval(read('js/app.js'));await tick();
 assert.equal(dom.window.document.querySelector('#admin-layout').hidden,true);
 assert.equal(dom.window.document.querySelector('#main').textContent,'');
 assert.deepEqual(calls,['/api/auth/session']);
 dom.window.close();
});
test('клиент бетінде каталог, бос орын және брондау пішіндері бар',()=>{
 const html=read('index.html');
 const dom=new JSDOM(html);
 for(const id of ['zones','tariffs','availability-form','booking-form','mine-form'])assert.ok(dom.window.document.getElementById(id));
 assert.match(html,/Әкімші кіруі/);
 assert.doesNotMatch(html,/admin123/);
 dom.window.close();
});

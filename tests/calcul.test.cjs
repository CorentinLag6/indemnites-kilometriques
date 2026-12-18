const {test}=require('node:test');
const assert=require('node:assert/strict');
const {calculate}=require('../site/calcul.js');
const groups=require('../site/data/baremes.json').versions["2026"].groups;
const a=[.636,.357,1395,.427],m=[.395,.099,891,.248],c=[.315,.079,711,.198];
test('5 CV 8000 km',()=>assert.equal(calculate(a,8000,'auto').amount,4251));
test('5 CV 5000 km',()=>assert.equal(calculate(a,5000,'auto').amount,3180));
test('5 CV 5001 km',()=>assert.equal(calculate(a,5001,'auto').amount,3180.36));
test('5 CV 20000 km',()=>assert.equal(calculate(a,20000,'auto').amount,8535));
test('5 CV 20001 km',()=>assert.equal(calculate(a,20001,'auto').amount,8540.43));
test('électrique 5 CV 8000 km',()=>assert.equal(calculate([.763,.428,1674,.512],8000,'auto').amount,5098));
test('moto 3000 km',()=>assert.equal(calculate(m,3000,'moto').amount,1185));
test('moto 3001 km',()=>assert.equal(calculate(m,3001,'moto').amount,1188.1));
test('cyclomoteur 7000 km',()=>assert.equal(calculate(c,7000,'cyclo').amount,1386));
test('zéro',()=>assert.equal(calculate(a,0,'auto').amount,0));
test('saisies invalides',()=>{for(const bad of [-1,NaN,Infinity,1.5])assert.throws(()=>calculate(a,bad,'auto'))});

test("tous les millésimes livrables : six familles et résultats finis",()=>{for(const v of Object.values(require("../site/data/baremes.json").versions)){assert.equal(Object.keys(v.groups).length,6);for(const [k,rows] of Object.entries(v.groups)){const kind=k.split("_")[0];assert.equal(rows.length,{auto:5,moto:3,cyclo:1}[kind]);for(const r of rows)for(const d of [0,3000,3001,5000,5001,6000,6001,20000,20001])assert.ok(Number.isFinite(calculate(r,d,kind).amount));}}});

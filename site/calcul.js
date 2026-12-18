(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.IK=api;})(globalThis,function(){
function calculate(coeffs,km,kind){
 if(!Array.isArray(coeffs)||coeffs.length!==4||!coeffs.every(Number.isFinite)||!Number.isInteger(km)||km<0||km>1000000||!["auto","moto","cyclo"].includes(kind))throw new Error("Saisir une distance annuelle entière de 0 à 1 000 000 km.");
 const [a,b,c,e]=coeffs, [t1,t2]=kind==="auto"?[5000,20000]:[3000,6000];
 const band=km<=t1?0:km<=t2?1:2;
 const value=band===0?km*a:band===1?km*b+c:km*e;
 return {amount:Math.round((value+Number.EPSILON)*100)/100,band,rate:band===0?a:band===1?b:e,offset:band===1?c:0,t1,t2};
}
return {calculate};
});

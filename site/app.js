"use strict";
const $=id=>document.getElementById(id);
const db=window.IK_DATA;
const euros=new Intl.NumberFormat("fr-FR",{style:"currency",currency:"EUR"});
const num=new Intl.NumberFormat("fr-FR",{maximumFractionDigits:4});
const powers={auto:["3 CV et moins","4 CV","5 CV","6 CV","7 CV et plus"],moto:["1 à 2 CV","3 à 5 CV","Plus de 5 CV"],cyclo:["Sans distinction"]};
function options(el,items){el.replaceChildren(...items.map(([v,t])=>new Option(t,v)));}
const years=Object.keys(db.versions).sort((a,b)=>b-a);
options($("year"),years.map(y=>[y,y]));
function powerOptions(){let k=$("kind").value;options($("power"),powers[k].map((p,i)=>[i,p]));$("powerGroup").hidden=k==="cyclo";$("energy").options[0].textContent=k==="auto"?"Thermique / hybride / hydrogène":"Thermique";}
powerOptions();$("power").value=2;
$("urssaf").href=db.sources.urssaf;$("ministere").href=db.sources.ministere;
function date(s){return s?new Date(s+"T12:00:00Z").toLocaleDateString("fr-FR",{timeZone:"Europe/Paris"}):"non effectuée";}
function render(){
 const year=$("year").value,kind=$("kind").value,energy=$("energy").value,p=Number($("power").value),km=$("km").valueAsNumber,version=db.versions[year];
 $("yearBadge").textContent="Millésime "+year;
 const last=db.last_successful_check,age=last?(Date.now()-Date.parse(last))/86400000:Infinity;
 $("status").className="status "+(age<=3?"ok":"attention");
 $("status").textContent=age<=3?"✓ Dernier contrôle automatique réussi : "+date(last):last?"Attention : dernier contrôle réussi le "+date(last)+" ; vérifiez la source.":"Barème initial documenté le "+date(db.initial_documentary_review)+" — synchronisation automatique non encore exécutée.";
 $("sourceInfo").textContent="Millésime "+year+" · Contrôle automatique de cette version : "+date(version.verified_at)+".";
 try{
  if(!$("km").checkValidity())throw Error("Renseignez une distance entière comprise entre 0 et 1 000 000 km.");
  const coeff=version.groups[kind+"_"+energy][p],r=IK.calculate(coeff,km,kind);
  $("valid").hidden=false;$("error").hidden=true;$("print").disabled=false;
  $("amount").textContent=euros.format(r.amount);$("average").textContent="Montant moyen : "+euros.format(km?r.amount/km:0)+" / km";
  $("formula").textContent=num.format(km)+" × "+num.format(r.rate)+(r.offset?" + "+num.format(r.offset):"")+" = "+euros.format(r.amount);
  const rows=[["Jusqu’à "+num.format(r.t1)+" km","d × "+num.format(coeff[0])],["De "+num.format(r.t1+1)+" à "+num.format(r.t2)+" km","(d × "+num.format(coeff[1])+") + "+num.format(coeff[2])],["Au-delà de "+num.format(r.t2)+" km","d × "+num.format(coeff[3])]];
  $("band").textContent=rows[r.band][0];
  $("table").replaceChildren(...rows.map((row,i)=>{const tr=document.createElement("tr");if(i===r.band)tr.className="active";for(const s of row){const td=document.createElement("td");td.textContent=s;tr.append(td)}return tr;}));
 }catch(e){$("valid").hidden=true;$("error").hidden=false;$("error").textContent=e.message;$("print").disabled=true;}
}
$("kind").addEventListener("change",powerOptions);$("form").addEventListener("change",render);$("form").addEventListener("input",render);$("form").addEventListener("submit",e=>e.preventDefault());
$("reset").onclick=()=>{$("year").value=years[0];$("kind").value="auto";$("energy").value="thermique";powerOptions();$("power").value=2;$("km").value=8000;render();};$("print").onclick=()=>window.print();render();

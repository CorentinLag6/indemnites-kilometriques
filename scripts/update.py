"""Synchronisation conservatrice des barèmes URSSAF et ministère de l'Économie.
Aucun chiffre utilisateur n'est envoyé. Échec fermé sur ambiguïté.
"""
import json, re, unicodedata, sys
from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
URSSAF = "https://www.urssaf.fr/accueil/outils-documentation/taux-baremes/indemnites-kilometriques.html"
ECONOMIE = "https://www.economie.gouv.fr/particuliers/impots-et-fiscalite/gerer-mon-impot-sur-le-revenu/impot-sur-le-revenu-tout-savoir-sur-le-bareme-des-frais-kilometriques"
GROUPS = ("auto_thermique", "auto_electrique", "moto_thermique", "moto_electrique", "cyclo_thermique", "cyclo_electrique")
COUNTS = (5,5,3,3,1,1)
def norm(s):
    return " ".join(unicodedata.normalize("NFKC",s).lower().split())
def ascii_norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", norm(s)) if not unicodedata.combining(c))
class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables=[]; self.table=None; self.row=None; self.cell=None; self.caption=None; self.heading=None; self.context=""
    def handle_starttag(self,tag,attrs):
        if tag in ("h1","h2","h3","h4","h5") and self.table is None: self.heading=[]
        if tag=="table":
            if self.table is not None: raise ValueError("Table imbriquée non prise en charge")
            self.table={"rows":[],"caption":"","context":self.context,"label":" ".join(v or "" for k,v in attrs if k in ("aria-label","summary"))}
        elif self.table is not None:
            if tag=="caption": self.caption=[]
            elif tag=="tr": self.row=[]
            elif tag in ("td","th") and self.row is not None: self.cell=[]
    def handle_data(self,s):
        if self.cell is not None: self.cell.append(s)
        if self.caption is not None: self.caption.append(s)
        if self.heading is not None: self.heading.append(s)
    def handle_endtag(self,tag):
        if tag in ("h1","h2","h3","h4","h5") and self.heading is not None:
            self.context=norm(" ".join(self.heading)); self.heading=None
        if self.table is None: return
        if tag in ("td","th") and self.cell is not None:
            self.row.append(norm(" ".join(self.cell))); self.cell=None
        elif tag=="tr" and self.row is not None:
            self.table["rows"].append(self.row); self.row=None
        elif tag=="caption" and self.caption is not None:
            self.table["caption"]=norm(" ".join(self.caption)); self.caption=None
        elif tag=="table":
            self.tables.append(self.table); self.table=None; self.row=None; self.cell=None
def formula(s, middle=False):
    s=norm(s).replace(" ","").replace("×","x").replace("*","x").replace(",",".")
    p=r"\(dx(0\.\d{1,4})\)\+(\d{1,5})" if middle else r"dx(0\.\d{1,4})"
    m=re.fullmatch(p,s)
    if not m: raise ValueError("Formule officielle non reconnue : "+s)
    return [float(m[1]), int(m[2])] if middle else float(m[1])
def check_label(label, kind, i):
    s=ascii_norm(label); nums=[int(x) for x in re.findall(r"\d+",s)]
    if kind=="auto":
        return nums==[i+3] and ("cv" in s or "chevaux" in s) and (i not in (0,4) or ("moins" if i==0 else "plus") in s)
    if kind=="moto":
        return ("cv" in s or "chevaux" in s) and ((i==0 and nums==[1,2]) or (i==1 and nums in ([3,5],[3,4,5])) or (i==2 and nums==[5] and "plus" in s))
    return ("indemnit" in s or (nums==[50] and ("cc" in s or "cm" in s)))
def extract(html, require_year=False):
    p=Tables(); p.feed(html)
    candidates=[]
    for t in p.tables:
        rows=t["rows"]
        if not rows or len(rows[0])!=4: continue
        if len(rows)<2 or not all(len(r)==4 for r in rows): continue
        # Ignore les tableaux mobiles partiels et les tableaux sans formules.
        if not re.search(r"d\s*[x×*]\s*0[,.]",rows[1][1]): continue
        candidates.append(t)
    if len(candidates)!=6: raise ValueError(f"Six tableaux complets attendus, {len(candidates)} trouvés")
    result={}; years=set()
    for group,n,t in zip(GROUPS,COUNTS,candidates):
        kind,energy=group.split("_")
        rows=t["rows"]; limits=(5000,20000) if kind=="auto" else (3000,6000)
        if len(rows)!=n+1: raise ValueError("Nombre de tranches de puissance inattendu : "+group)
        # Exige les bornes attendues (une réforme des tranches nécessite adaptation).
        header=[re.sub(r"\s","",x) for x in rows[0]]
        if str(limits[0]) not in header[1] or str(limits[0]+1) not in header[2] or str(limits[1]) not in header[2] or str(limits[1]) not in header[3]: raise ValueError("Bornes modifiées : "+group)
        meta=ascii_norm(t["caption"]+" "+t["label"]+" "+t["context"])
        if energy=="electrique" and "electri" not in meta: raise ValueError("Énergie électrique non identifiée : "+group)
        if energy=="thermique" and "thermi" not in meta: raise ValueError("Énergie thermique non identifiée : "+group)
        if require_year:
            match=re.findall(r"\b(20\d{2})\b",t["caption"]+" "+t["label"])
            if len(set(match))!=1: raise ValueError("Millésime URSSAF ambigu : "+group)
            years.update(match)
        values=[]
        for i,row in enumerate(rows[1:]):
            if not check_label(row[0],kind,i): raise ValueError("Puissance inattendue : "+row[0])
            first=formula(row[1]); mid,offset=formula(row[2],True); last=formula(row[3])
            if not (0 < mid < first < 1 and 0 < last < first and 0 < offset < 10000): raise ValueError("Coefficients hors limites : "+group)
            # Les différences résiduelles sont dues aux arrondis des coefficients.
            if abs(limits[0]*first-(limits[0]*mid+offset))>25 or abs(limits[1]*last-(limits[1]*mid+offset))>50: raise ValueError("Discontinuité anormale : "+group)
            values.append([first,mid,offset,last])
        result[group]=values
    if require_year and len(years)!=1: raise ValueError("Millésimes incohérents")
    return (int(next(iter(years))) if years else None),result

def fetch(url):
    req=Request(url,headers={"User-Agent":"CabinetConseilIK/1.0 (verification quotidienne de baremes publics)","Accept":"text/html"})
    with urlopen(req,timeout=40) as r:
        if not r.headers.get_content_type()=="text/html": raise ValueError("Réponse non HTML")
        content=r.read(8_000_001)
        if len(content)>8_000_000: raise ValueError("Réponse trop longue")
        return content.decode(r.headers.get_content_charset() or "utf-8",errors="strict")
def write_bundle(data):
    path=ROOT/"site/data/baremes.json"
    payload=json.dumps(data,ensure_ascii=False,indent=2)+"\n"
    path.write_text(payload,encoding="utf-8")
    (path.parent/"baremes.js").write_text("window.IK_DATA = "+payload.rstrip()+";\n",encoding="utf-8")
def main():
    old=json.loads((ROOT/"site/data/baremes.json").read_text())
    year,groups=extract(fetch(URSSAF),True)
    _,cross=extract(fetch(ECONOMIE))
    if groups!=cross: raise ValueError("Désaccord entre URSSAF et ministère : aucune publication")
    latest=max(map(int,old["versions"]))
    if year<latest or year>datetime.now(timezone.utc).year+1: raise ValueError("Millésime incohérent")
    now=datetime.now(timezone.utc).date().isoformat()
    old["versions"][str(year)]={"groups":groups,"verified_at":now}
    old["last_successful_check"]=now
    write_bundle(old)
    print(f"Sources concordantes ; millésime URSSAF {year} vérifié le {now}")
if __name__=="__main__":
    try: main()
    except Exception as e:
        print("MISE À JOUR BLOQUÉE : "+str(e),file=sys.stderr);sys.exit(1)

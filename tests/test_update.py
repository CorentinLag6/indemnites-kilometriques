import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from update import extract,GROUPS
DATA=json.loads((Path(__file__).resolve().parent/"fixture_2026.json").read_text())
def fixture(ministry=False):
    sections=[]
    for group in GROUPS:
        kind,energy=group.split("_")
        t1,t2=(5000,20000) if kind=="auto" else (3000,6000)
        labels={"auto":["3 CV et moins","4 CV","5 CV","6 CV","7 CV et plus"],"moto":["1 ou 2 CV","3, 4 ou 5 CV","Plus de 5 CV"],"cyclo":["50cc et moins" if ministry else "Montant des indemnités kilométriques"]}[kind]
        cap=("Véhicules "+energy+(" en 2026" if not ministry else ""))
        header=f"<tr><th>Puissance</th><th>Jusqu’à {t1:,} km</th><th>De {t1+1:,} à {t2:,} km</th><th>Au-delà de {t2:,} km</th></tr>".replace(","," ")
        def fmt(n):return str(n).replace(".",",")
        rows="".join(f"<tr><td>{label}</td><td>d × {fmt(a)}</td><td>(d × {fmt(b)}) + {c:,}</td><td>d × {fmt(e)}</td></tr>".replace(f"{c:,}",str(c)) for label,(a,b,c,e) in zip(labels,DATA[group]))
        sections.append(f"<table><caption>{cap}</caption>{header}{rows}</table>")
    return "<html>"+"".join(sections)+"</html>"
class TestExtraction(unittest.TestCase):
    def test_extract(self):self.assertEqual(extract(fixture(),True),(2026,DATA))
    def test_cross(self):self.assertEqual(extract(fixture(True))[1],DATA)
    def test_year(self):self.assertEqual(extract(fixture().replace("2026","2027"),True)[0],2027)
    def test_missing_table(self):self.assertRaises(ValueError,extract,fixture().replace("<table>","<div>",1),True)
    def test_changed_formula(self):self.assertRaises(ValueError,extract,fixture().replace("d × 0,529","d × 0,529 + 5",1),True)
    def test_changed_threshold(self):self.assertRaises(ValueError,extract,fixture().replace("5 000 km","4 000 km",1),True)
    def test_bad_label(self):self.assertRaises(ValueError,extract,fixture().replace("3 CV et moins","8 CV et moins",1),True)
    def test_energy(self):self.assertRaises(ValueError,extract,fixture().replace("electrique","thermique",1),True)
    def test_mixed_years(self):self.assertRaises(ValueError,extract,fixture().replace("2026","2027",1),True)
    def test_bad_coeff(self):self.assertRaises(ValueError,extract,fixture().replace("0,529","0,999",1),True)
    def test_mismatched_sources(self):
        changed=extract(fixture(True).replace("0,529","0,530",1))[1]
        self.assertNotEqual(changed,DATA)
if __name__=="__main__":unittest.main()

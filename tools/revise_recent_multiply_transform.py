#!/usr/bin/env python3
"""Recent Grade Two/Three editorial corrections with real six-edition render."""
import copy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import revise_primary_first_nine as engine
IDS=["PRI-G03-S1-C02-001","PRI-G03-S1-C02-003","PRI-G02-S2-C06-002"]
EVIDENCE=[
"Replace ambiguous 'tens digit' and 'hundreds digit' generalizations with counts of tens/hundreds. The examples 20×3=60, 200×3=600, 30×4=120 are correct.",
"Original two examples remain three-digit products; add explicit continuous carrying through the highest place: 486×3=1458 (18, 25, 14). The final carry into the thousands must not be omitted.",
"Straight movement alone is insufficient to identify translation if the object also turns. Distinguish unchanged orientation from direction of travel, and retain the fixed centre or axis for rotation; preserve original examples and figures."
]
def locate(topic):
    grade="g03" if topic.startswith("PRI-G03-") else "g02"
    dirs=list((ROOT/"notes/primary"/grade).glob("*/"+topic))
    if len(dirs)!=1:raise ValueError("expected exactly one scoped topic")
    return dirs[0]
def revise(topic,deck,lang):
    d=copy.deepcopy(deck);c=d["cards"];zh=lang=="zh-CN"
    def s(i,k,a,b):c[i][k]=a if zh else b
    def b(i,j,a,z):c[i]["blocks"][j]["text"]=a if zh else z
    if topic==IDS[0]:
        s(1,"takeaway","先乘十的个数，积表示几个十。","Multiply the count of tens; the product counts tens.")
        s(2,"takeaway","先乘百的个数，积表示几个百。","Multiply the count of hundreds; the product counts hundreds.")
    elif topic==IDS[1]:
        # The existing long distributive MathML line overflows in CI Chromium.
        # Keep its full mathematics in short equalities and a compact sum.
        c[1]["formula"]='<math display="block"><mn>800</mn><mo>+</mo><mn>160</mn><mo>+</mo><mn>36</mn><mo>=</mo><mn>996</mn></math>'
        b(1,0,"200×4=800；40×4=160；9×4=36。","200×4=800; 40×4=160; 9×4=36.")
        card={"layout":"concept","purpose":"explain",
              "title":"最高位也会进位" if zh else "Keep the final carry",
              "lead":"486×3：百位还要向千位进位。" if zh else "486×3: carry into thousands.",
              "formula":'<math display="block"><mn>486</mn><mo>×</mo><mn>3</mn><mo>=</mo><mn>1458</mn></math>',
              "blocks":[{"title":"逐位算" if zh else "By place",
                         "text":"6×3=18，写8进1；8×3+1=25，写5进2；4×3+2=14，写14。" if zh else "6×3=18: write 8, carry 1; 8×3+1=25: write 5, carry 2; 4×3+2=14: write 14."}],
              "cue":"提醒" if zh else "Remember","takeaway":"最高位的进位不能丢。" if zh else "Do not drop the final carry."}
        c.insert(4,card)
    elif topic==IDS[2]:
        s(0,"lead","看移动方式，分清楚。","Check how it moves.")
        b(0,0,"直线移动不转动，还是绕点或轴转动？","Straight without turning, or turning about a point or axis?")
        s(1,"lead","直线移动，不转动。","Move straight, no turning.")
        b(1,0,"图形朝向、大小、形状不变。","Orientation, size and shape stay the same.")
        s(3,"takeaway","直移不转是平移；绕固定点或轴转动是旋转。","Straight without turning: translation; turn about a fixed point or axis: rotation.")
        b(5,0,"电梯直上直下、不转动；风车绕中心转动。","Elevator: straight, no turning; pinwheel: turns about centre.")
        b(5,1,"平移：直移不转；旋转：绕固定中心或轴转动。","Translation: straight, no turning; rotation: about a fixed centre or axis.")
    else:raise ValueError(topic)
    return d
if __name__=="__main__":
    engine.IDS=IDS;engine.EVIDENCE=EVIDENCE;engine.revise=revise;engine.locate=locate;engine.main()

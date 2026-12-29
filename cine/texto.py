"""Rótulos en 3D: python texto.py out i,j,...  (o 'todos')"""
from piezas import *
T=[(f"hora{h}",f"HORA {h}","oro") for h in [0,1,2,3,4,5,6,7,9,10,11,13,14,15,17,18,20]]+[("ultimo","EL ÚLTIMO EN COLGAR","blanco"),("gana","GANA","oro"),("papa","PAPA NÚMERO","blanco"),("p412","412","oro"),("p1987","1 987","oro"),("p3498","3 498","oro"),("bote","EL BOTE","oro")]
J=json.load(open(B+"rotulos.json"));T+=[(f"r{i}",q,"blanco") for i,q in enumerate(J["retos"])]+[(f"d{i}",q,"rojo") for i,q in enumerate(J["rondas"])]+[(f"c{i}",q,"oro") for i,q in enumerate(J["cuelgas"])]
T+=[(f"m{v}",(f"{v//1000} {v%1000:03d}" if v>999 else str(v))+" M","oro") for v in(171,514,842,1974,2995,3715,4978,5636,5775,6263,6542,6768,6893,6961,8849)]+[("sube","EL MAR SUBE","blanco"),("solouno","SOLO QUEDARÁ UNO","oro"),("pbajos","PAÍSES BAJOS","blanco")]
T+=[("unomiente","UNO MIENTE","rojo"),("fchl","FALTA CHILE","blanco"),("farg","FALTA ARGENTINA","blanco"),("fdos","FALTAN DOS MÁS","blanco"),("fotros","Y OTROS DOS","blanco"),("inocente","ERA INOCENTE","blanco"),("caras","DOS CARAS","oro"),("quienf","¿QUIÉN FALTA?","oro"),("nzelanda","NUEVA ZELANDA","oro"),("votar","A VOTAR","oro"),("hora","UNA HORA ANTES","blanco"),("tresfallos","TRES ERRORES","oro")]
def m_grad(n,a,b,rug,met,h):
    m=bpy.data.materials.new(n);t=N(m);s=t.n("ShaderNodeSeparateXYZ");t.l(t.n("ShaderNodeTexCoord").outputs["Object"],s.inputs[0]);r=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");r.inputs[1].default_value=-h;r.inputs[2].default_value=h;t.l(s.outputs[1],r.inputs[0]);nz=t.ruido(3.,4);b_=t.bump(nz.outputs[0],.06,.03);t.bsdf(base=t.mix(r.outputs[0],a,b),rug=rug,met=met,coat=1.,coatr=.05,nor=b_);return m
def hace(n,s,est,out,spp=40):
    limpia();motor(100,100,spp,False,-.22);luz();f=bpy.data.fonts.load(B+"fl/titulo.otf");m={"oro":lambda:m_grad("oro",(.55,.13,.005),(1.,.62,.08),.22,.85,.75),"blanco":lambda:m_grad("porc",(.62,.68,.80),(1.,1.,1.),.25,0.,.75),"rojo":lambda:m_grad("rojo",(.30,.0,.004),(.95,.02,.015),.2,0.,.75)}[est]()
    q=bpy.data.curves.new("t","FONT");q.body=s;q.font=f;q.size=2.;q.align_x="CENTER";q.align_y="CENTER";q.extrude=.20;q.bevel_depth=.045;q.bevel_resolution=5;q.space_character=1.04;o=bpy.data.objects.new("t",q);bpy.context.scene.collection.objects.link(o);o.data.materials.append(m);o.rotation_euler=(math.pi/2-.10,0,0);bpy.context.view_layer.update();w,h=o.dimensions.x,o.dimensions.y;b=[-w/2-.3,-h/2-.35,w/2+.3,h/2+.35];pp=min(150,1700/(b[2]-b[0]));W,H=cam(pp,b);guarda(f"{out}/{n}.png");print("F texto",n,W,H,flush=True);return W,H
if __name__=="__main__":
    a=sys.argv;I=range(len(T)) if a[2]=="todos" else [i for i in range(len(T)) if i%int(a[2].split("/")[1])==int(a[2].split("/")[0])] if "/" in a[2] else [int(i) for i in a[2].split(",")]
    for i in I:hace(*T[i],a[1])

import sys,glob,os
from PIL import Image,ImageDraw
per,col,tw=map(int,sys.argv[1:4]); f=sorted(glob.glob('lt_/*.jpg')); n=open('lt_/n.txt').read().split(); [os.remove(x) for x in glob.glob('lt?.jpg')]
for j in range(0,len(f),per):
    g=f[j:j+per]; th=tw*9//16; im=Image.new('RGB',(col*(tw+3),((len(g)+col-1)//col)*(th+13)),'white'); d=ImageDraw.Draw(im)
    for k,x in enumerate(g):
        a=Image.open(x).resize((tw,th)); X,Y=(k%col)*(tw+3),(k//col)*(th+13); im.paste(a,(X,Y)); d.text((X+3,Y+th),n[j+k],fill='black')
    im.save(f'lt{j//per}.jpg',quality=86)

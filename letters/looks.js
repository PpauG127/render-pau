const F={skin:0xf0bfa2,lip:0xc4555c,blush:0xe0685a,blushA:.38,lid:0x9a5a50,lidA:.32,lashC:0x120a08,style:'updo',trim:0xfdf8ee,cos:'day',ear:0xfff4e6};
const M={male:1,skin:0xe8b99a,lip:0xb87868,lipA:.6,gloss:.15,blush:0xd06a50,blushA:.16,lid:0x9a6a58,lidA:.18,lashC:0x2a1c16,lashN:40,lashL:.62,lashLow:.8,liner:.006,browW:.052,browN:360,brow:[[.105,7.445],[.24,7.475],[.42,7.49],[.58,7.43]],style:'short',cos:'suit',rest:.05,eyeR:1,irisA:.50};
const v={...F,iris:0x5b78b4,browC:0x33201a,hairC:0x38201a,hairL:0x94603f,vol:.27};
export const LK={
V:v,
C:{...F,skin:0xf4c8b2,iris:0x4f9a7a,browC:0x7a3a1c,hairC:0x8a3416,hairL:0xf09a56,vol:.42,lip:0xe2583c,gloss:1,lid:0x7a5a40,lidA:.4,top:0x6f9f88,sash:0xf4efe2,trim:0xfffaf0,pearls:1,bunR:.46,wave:1.4,browW:.032,liner:.026},
R:{...F,skin:0xf6c6ac,iris:0x7a6a3a,browC:0x8a5c2c,hairC:0xb07a3c,hairL:0xffdc98,vol:.18,bunR:.34,blushA:.55,freckles:1,lip:0xd4776e,top:0x4a5a7c,skirt:0x4a5a7c,sash:0xfffaf2,trim:0xffffff,apron:1,hat:'maid',brooch:0,button:0xffffff,ear:null,liner:.010,lashL:.85},
M:{...F,skin:0xecbda2,iris:0x5a6a90,browC:0x41302e,hairC:0x4a3c3e,hairL:0xc8bcc0,vol:.36,lip:0xa8404a,top:0x2c3656,skirt:0x2c3656,sweep:.10,sash:0xcfae6a,trim:0xe8d8b0,pearls:1,lidA:.35,rest:.0,brooch:0x2a6a5a,browW:.030},
G:{...F,skin:0xefc2ab,iris:0x6f8ac0,browC:0xb8aeb0,hairC:0xd8d2d6,hairL:0xffffff,shine:.25,vol:.30,lip:0xc87078,top:0x75607f,skirt:0x75607f,sweep:.10,sash:0xf0e4f4,trim:0xfbf3fb,glasses:1,pearls:0,liner:.008,lashL:.7,rest:.22},
J:{...M,skin:0xe4b090,iris:0x5a8a56,browC:0x241610,hairC:0x2a1a14,hairL:0x8a5a3c,topL:.78,quiff:.55,wave:1.6,vol:.24,stubble:.22,cos:'vest',top:0x5e4c3e,trim:0xf6f0e4,collar:0xf6f0e4,pants:0x4e4a54,sash:0x4e3e33,tie:0x7a3a3a},
T:{...M,skin:0xf0c2a2,iris:0x6a9ac4,browC:0x94682e,hairC:0xb4823c,hairL:0xffe2a0,part:.3,topL:.7,quiff:.3,wave:.2,vol:.12,swx:-.8,stache:1,stL:1.1,stC:1.5,top:0xaeb0bc,pants:0xaeb0bc,sash:0xa0a2ae,trim:0xffffff,tie:0x8a6aa8},
P:{...M,skin:0xe8bca0,iris:0x5a6a7a,browC:0xb8b0ac,hairC:0xc4beba,hairL:0xffffff,shine:.25,glasses:1,top:0x2c2a34,pants:0x2c2a34,sash:0x25232c,tie:0xffffff,bowtie:1,topL:.5,vol:.06},
K:{...M,skin:0xdeaa88,iris:0x5a4a3a,browC:0x3a302c,hairC:0x4a403c,hairL:0x9a9088,stache:1,stN:800,stL:1.3,stC:.2,top:0x2f4068,pants:0x2f4068,sash:0x2a3a5e,tie:0xd8a83c,btn:0xe0b04a,hat:'cap',hatC:0x2f4068},
S:{...M,skin:0xe0aa8a,iris:0x4f8ab0,browC:0xd0cac6,hairC:0xd8d2cc,hairL:0xffffff,shine:.25,beard:1,stache:1,stN:900,stL:1.2,stC:-.4,top:0x3e5a78,pants:0x4e4a54,sash:0x385270,tie:0xb05a4a},
F:{...v,top:0xf0b4c0}};

const col=(c,x={})=>({top:c,skirt:c,...x});const W=0xfffaf2;
export const DEF={
V:{day:{...LK.V,...col(0x8fa3c8,{sash:0x5f74b8,band:0x7f95d2})},pink:{...LK.V,...col(0xd79aa6,{sash:0xb8586e,band:0xd98898})},gown:{...LK.V,...col(0x6c5f9e,{sash:0xe9dcf6}),cos:'gown',pearls:1,glove:0xfaf5ee,tiara:1,lidA:.42},coat:{...LK.V,...col(0x33696a,{sash:0x24504f,trim:0xe8dcc4}),cos:'coat',hat:'lady',hatC:0x2f6263,band:0xf0e2c8,feather:0xf3ead8,hatS:.112},night:{...LK.V,...col(0xf7e6e2,{sash:0xf3d8d6,trim:0xffffff}),cos:'night',brooch:0,style:'waves',ear:null},bride:{...LK.V,...col(0xfffaf3,{sash:0xf4e6de,trim:0xffffff}),cos:'bride',hat:'veil',brooch:0xf2e8f6,lidA:.38}},
C:{day:{...LK.C,...col(0x6f9f88)},gown:{...LK.C,...col(0xb5563c,{sash:0xffe9dc}),cos:'gown',flowers:1,glove:0xfff4ec},hat:{...LK.C,...col(0xd69c74,{sash:0x5f9a7c}),hat:'lady',hatC:0x6aa588,feather:0xffffff,hatS:.120}},
M:{day:{...LK.M},gown:{...LK.M,...col(0x7a2f4a,{sash:0xd8b87a}),cos:'gown',glove:0x2c2430},hat:{...LK.M,hat:'lady',hatC:0x2f3a66,feather:0xd8dcf0,hatS:.118}},
G:{day:{...LK.G},gown:{...LK.G,...col(0x5a4a7a)},hat:{...LK.G,hat:'lady',hatC:0x7c5c98,feather:0xf3e6f6,hatS:.112}},
R:{day:{...LK.R}},
J:{work:{...LK.J},coat:{...LK.J,cos:'suit',top:0x5e5048,sash:0x4e423b,pants:0x4a4650,hat:'cap',hatC:0x6e6050},suit:{...LK.J,cos:'suit',top:0x46587a,sash:0x3c4d6c,pants:0x46587a,trim:0xffffff,tie:0x8a6aa8}},
T:{day:{...LK.T},tux:{...LK.T,cos:'tails',top:0x24222c,sash:0x1c1a22,pants:0x24222c,tie:0xffffff,bowtie:1,flower:1},top:{...LK.T,cos:'tails',top:0x24222c,sash:0x1c1a22,pants:0x24222c,tie:0xffffff,bowtie:1,flower:1,hat:'top'}},
P:{day:{...LK.P}},K:{day:{...LK.K}},S:{day:{...LK.S}},
Y:{day:{...LK.V,iris:0x6f8ac0,browC:0x6a4428,hairC:0x7a4c2c,hairL:0xd8a066,...col(0xf0d6ae,{sash:0xb07c4c,band:0xd8ac78})}},
Z:{day:{...LK.J,cos:'vest',iris:0x4f8ab0,browC:0x4a3424,hairC:0x4e3424,hairL:0xb08a5c,top:0x4a6a8a,pants:0x5a5560,tie:0xb05a4a,hat:'cap',hatC:0x5a6a7a,stubble:.3,seed:3}}};
const lo={n:1300,nb:420,lashN:18,browN:70,stN:160,hw:2.1,lo:1};
export const EXT=[
{sh:'F',...LK.F,...col(0xc98a98,{sash:0xffffff}),hairC:0xb8863c,hairL:0xffe0a0,browC:0x94682e,hat:'lady',hatC:0xdc8a9e,...lo},
{sh:'C',...LK.C,skin:0xa06c4c,blush:0xa04a3a,lip:0x9a3a40,iris:0x4a2c18,browC:0x1c120e,hairC:0x1e1410,hairL:0x6a4630,...col(0xb8924e,{sash:0xfff6e4}),hat:'lady',hatC:0xc89c4c,...lo},
{sh:'T',...LK.T,hairC:0x6a4630,hairL:0xb88a5a,browC:0x4a3020,stacheC:0x5a3a26,top:0x7a8aa6,sash:0x6a7a96,pants:0x7a8aa6,tie:0xa84a5a,...lo},
{sh:'J',...LK.J,skin:0x8e5c3e,lip:0x7a4a3c,blush:0x7a3a2a,iris:0x3a2214,browC:0x120c0a,hairC:0x120c0a,hairL:0x4a3428,topL:.3,quiff:.1,vol:.08,cos:'suit',top:0x4e5e50,sash:0x425044,pants:0x4e5e50,tie:0xd8a850,stubble:0,...lo},
{sh:'M',...LK.M,hairC:0x6a3c22,hairL:0xc88a52,browC:0x4a2a1a,...col(0x9cbcd8,{sash:0xffffff,trim:0xffffff}),bow:0xffffff,...lo},
{sh:'K',...LK.K,hat:null,stache:0,hairC:0x9a5a2a,hairL:0xe0a460,browC:0x6a4020,top:0x6e5e7a,sash:0x5e4e6a,pants:0x6e5e7a,tie:0xc8a86a,btn:0x2a1c16,...lo}];

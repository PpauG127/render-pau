import sherpa_onnx as s,numpy as np,glob,re,difflib,scipy.signal as ss
D=glob.glob('/home/claude/tts/pk/*')[0]
_r=None
def rec():
    global _r
    if _r is None: _r=s.OfflineRecognizer.from_transducer(encoder=D+'/encoder.int8.onnx',decoder=D+'/decoder.int8.onnx',joiner=D+'/joiner.int8.onnx',tokens=D+'/tokens.txt',model_type='nemo_transducer',num_threads=2)
    return _r
nz=lambda w:re.sub(r"[^a-z0-9]","",w.lower())
def align(a,sr,text):
    """tiempos (ini,fin) por palabra del guion"""
    x=ss.resample_poly(a,16000,sr).astype('f4') if sr!=16000 else a
    q=rec().create_stream(); q.accept_waveform(16000,np.concatenate([x,np.zeros(8000,'f4')])); rec().decode_stream(q); R=q.result
    hyp=[]
    for tk,t in zip(R.tokens,R.timestamps):
        if tk.startswith((' ','▁')) or not hyp: hyp.append([tk.strip(' ▁'),t])
        else: hyp[-1][0]+=tk
    W=text.split(); L=len(a)/sr; H=[nz(h[0]) for h in hyp]; G=[nz(w) for w in W]; T=[None]*len(W)
    for b in difflib.SequenceMatcher(None,G,H,autojunk=False).get_matching_blocks():
        for k in range(b.size):
            if G[b.a+k]: T[b.a+k]=hyp[b.b+k][1]
    if T[0] is None: T[0]=0.0
    i=0
    while i<len(W):
        if T[i] is None:
            j=i
            while j<len(W) and T[j] is None: j+=1
            t0=T[i-1]; t1=T[j] if j<len(W) else L; c=[len(w)+1 for w in W[i-1:j]]; tot=sum(c); acc=t0
            for k in range(i,j): acc+=c[k-i]*(t1-t0)/tot; T[k]=acc
            i=j
        i+=1
    T=list(np.maximum.accumulate(T)); return [(W[i],float(T[i]),float(T[i+1] if i+1<len(W) else L)) for i in range(len(W))],R.text

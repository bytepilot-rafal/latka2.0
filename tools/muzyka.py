"""Muzyka do trybów gry: trzy utwory CC0 z OpenGameArt (iamoneabe „Disco Bits", ansimuz „Cyber Runner Music", G_P „Electro Swing type").
Użycie: python muzyka.py <web/assets> <disco.mp3> <cyber.ogg> <swing.mp3>"""
# pętla o pełnej liczbie taktów, z kawałkiem samej siebie przed i po, mp3 w base64; do tego tempo i faza pierwszego uderzenia
import subprocess,numpy as np,json,base64,sys
R=44100; WY=sys.argv[1]; J={}
def wcz(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def ons(x,H=256):
    m=x.mean(1);n=len(m)//H-5;w=np.hanning(1024);X=np.log1p(30*np.abs(np.array([np.fft.rfft(m[i*H:i*H+1024]*w)[:200] for i in range(n)])));d=np.maximum(0,np.diff(X,axis=0));return d[:,:6].sum(1)*2+d.sum(1)*.3,R/H
# inne utwory: nazwa=plik=przybliżone tempo
LI=[(a.split('=')[0],a.split('=')[1],float(a.split('=')[2])) for a in sys.argv[2:]] if '=' in sys.argv[2] else (('disco',sys.argv[2],120),('cyber',sys.argv[3],120),('swing',sys.argv[4],139.5))
for k,f,b0 in LI:
    x=wcz(f); o,fr=ons(x); t=np.arange(len(o))/fr
    B=np.arange(b0-1.5,b0+1.5,.01); z=np.array([abs((o*np.exp(-2j*np.pi*t*b/60)).sum()) for b in B]); bpm=B[z.argmax()]; bpm=round(bpm) if abs(bpm-round(bpm))<.2 else bpm
    ph=-np.angle((o*np.exp(-2j*np.pi*t*bpm/60)).sum())/(2*np.pi)*60/bpm%(60/bpm)
    bt=60/bpm; n=int(round(len(x)/R/bt/4))*4; L=int(round(n*bt*R)); m=np.abs(x).max(1); T0=np.where(m>.003)[0][0]
    # cały utwór jest pętlą: liczy się od pierwszego dźwięku i zamyka po pełnych taktach
    x=x[max(0,T0-64):]; ph=(ph-max(0,T0-64)/R)%bt; ph=ph-bt if ph>bt*.8 else ph
    if len(x)<L: x=np.concatenate([x,np.zeros((L-len(x),2))])
    P=int(.5*R); y=np.concatenate([x[L-P:L],x[:L],x[:P]]); q=int(.012*R); u=np.linspace(0,1,q)[:,None]; og=x[L:L+q]
    if len(og)==q: y[P:P+q]=x[:q]*u+og*(1-u); y[P+L:P+L+q]=y[P:P+q]
    f8=lambda i: np.log1p(20*np.abs(np.fft.rfft(y[i:i+8192].mean(1)*np.hanning(8192))[:300])); r_=lambda i: np.sqrt((y[i:i+4000]**2).mean()); print('  glosnosc wokol szwu',[round(float(r_(P+j*4000)),3) for j in range(-5,5)])
    y*=.20/np.sqrt((y**2).mean()); y=np.tanh(y*1.05)/1.05; open(f'/tmp/t_{k}.raw','wb').write(y.astype('<f4').tobytes())
    mp=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i',f'/tmp/t_{k}.raw','-c:a','libmp3lame','-b:a','96k','-f','mp3','-'],capture_output=True).stdout
    dec=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-ac','2','-ar',str(R),'-f','f32le','-'],input=mp,capture_output=True).stdout,np.float32)
    J={'bpm':round(float(bpm),2),'od':.25,'L':round(L/R,5),'faza':round(.5-.25+ph,3),'d':base64.b64encode(mp).decode()}; json.dump(J,open(f'{WY}/muz-{k}.json','w')); print(k,'bpm',bpm,'faza',round(ph,3),'uderzen',n,'dl oryg',len(x)/R,'dl',L/R,'KB',len(mp)//1024,len(dec)/2/R)

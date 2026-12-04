import numpy as np, wave, sys
SR=44100; BPM=96; beat=60/BPM; dur=float(sys.argv[2]) if len(sys.argv)>2 else 40
n=int(SR*dur); out=np.zeros((n,2))
def note(f): return 440*2**((f-69)/12)
def pluck(freq, length, amp):
    t=np.arange(int(SR*length))/SR
    env=np.exp(-t*3.2)*np.minimum(1,t/0.004)
    s=(np.sin(2*np.pi*freq*t)+0.35*np.sin(2*np.pi*2*freq*t)*np.exp(-t*5)+0.12*np.sin(2*np.pi*3*freq*t)*np.exp(-t*8))
    return amp*env*s
def pad(freqs,length,amp):
    t=np.arange(int(SR*length))/SR
    env=np.minimum(1,t/0.8)*np.minimum(1,(length-t)/0.8)
    s=sum(np.sin(2*np.pi*f*t)+0.2*np.sin(2*np.pi*2*f*t) for f in freqs)/len(freqs)
    return amp*env*s
def add(sig,start,pan=0.5):
    i=int(start*SR); j=min(n,i+len(sig))
    if i>=n: return
    out[i:j,0]+=sig[:j-i]*(1-pan); out[i:j,1]+=sig[:j-i]*pan
# I V vi IV in C major: C G Am F
chords=[[60,64,67,72],[55,59,62,67],[57,60,64,69],[53,57,60,65]]
bass=[48,43,45,41]
bar=4*beat; t=0; k=0
patt=[0,1,2,3,2,1,2,3]
while t<dur:
    c=chords[k%4]
    add(pad([note(m) for m in c[:3]],bar,0.05),t)
    add(pluck(note(bass[k%4]),bar,0.16),t)
    add(pluck(note(bass[k%4]),beat*2,0.08),t+2*beat)
    for i,p in enumerate(patt):
        m=c[p]+12
        add(pluck(note(m),beat*1.5,0.10 if i%2==0 else 0.07),t+i*beat/2,0.35 if i%2 else 0.65)
    # soft melody every other bar
    if k%2==1:
        mel=[c[3]+12,c[2]+12,c[1]+12]
        for i,m in enumerate(mel): add(pluck(note(m),beat*2,0.07),t+i*beat+beat/2)
    t+=bar; k+=1
# simple reverb: feedback delays
for d,g in [(0.083,0.25),(0.127,0.2),(0.191,0.15),(0.29,0.1)]:
    s=int(d*SR); out[s:]+=out[:-s]*g*0.6
out/=np.max(np.abs(out))*1.12
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()

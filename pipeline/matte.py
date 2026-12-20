import subprocess, numpy as np, onnxruntime as ort, sys, time
W,H=1080,1920
so=ort.SessionOptions(); so.intra_op_num_threads=4
s=ort.InferenceSession('models/rvm.onnx', so)
dec=subprocess.Popen(['ffmpeg','-v','error','-i','src/input.mov','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
pe=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-c:v','ffv1','work/pha.mkv'],stdin=subprocess.PIPE)
fe=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264rgb','-crf','4','-preset','fast','work/fgr.mkv'],stdin=subprocess.PIPE)
rec=[np.zeros((1,1,1,1),np.float32)]*4
dr=np.array([0.25],np.float32); n=0; t=time.time()
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    x=np.frombuffer(b,np.uint8).reshape(H,W,3).transpose(2,0,1)[None].astype(np.float32)/255
    fgr,pha,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':dr})
    pe.stdin.write((pha[0,0]*255+.5).clip(0,255).astype(np.uint8).tobytes())
    fe.stdin.write((fgr[0].transpose(1,2,0)*255+.5).clip(0,255).astype(np.uint8).tobytes())
    n+=1
    if n%100==0: print(n, round(time.time()-t,1), flush=True)
pe.stdin.close(); fe.stdin.close(); pe.wait(); fe.wait(); print('done',n)

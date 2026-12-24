import json,os,sys,urllib.request,zipfile
R=os.path.dirname(os.path.abspath(__file__)); M=os.path.join(R,'code','MODELS'); os.makedirs(M,exist_ok=True)
if not os.path.exists(os.path.join(M,'dinov3','model.safetensors')):
    z=os.path.join(M,'dinov3.zip'); urllib.request.urlretrieve('https://github.com/IgorAherne/TRELLIS.2-stableprojectorz/releases/download/extra-models/dinov3.zip',z)
    with zipfile.ZipFile(z) as f: f.extractall(M)
    os.remove(z)
sys.path.insert(0,os.path.join(R,'code')); import install; install.download_hf_models(); print('modelos listos')

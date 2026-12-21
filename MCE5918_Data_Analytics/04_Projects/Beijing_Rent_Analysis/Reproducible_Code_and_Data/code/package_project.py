"""Build and verify the local coursework review bundle, with no runtime links."""
from pathlib import Path
import hashlib,json,zipfile,os

R=Path(__file__).resolve().parents[1]; OUT=R/'output'; OUT.mkdir(exist_ok=True)
files=[]
for folder in ['code','data','artifacts','reports','docs']:
    for base,dirs,names in os.walk(R/folder,followlinks=False):
        dirs[:]=[name for name in dirs if name not in {'node_modules','__pycache__','build','.codex-finalizer'}
                 and not (Path(base)/name).is_symlink() and not (Path(base)/name).is_junction()]
        for name in names:
            p=Path(base)/name
            if name in {'交付文件清单.json','.DS_Store','Thumbs.db'} or p.is_symlink():continue
            files.append(p)
files += [R/'README.md', R/'THIRD_PARTY_NOTICES.md', R/'.gitignore']
files=sorted(set(files))
manifest=[{'file':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
mf=R/'docs/delivery/交付文件清单.json'; mf.parent.mkdir(parents=True,exist_ok=True)
mf.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
files.append(mf)
target=OUT/'北京租房项目_完整提交包.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,'P10_bj_rent_hedonic/'+p.relative_to(R).as_posix())
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    for rec in manifest:
        assert hashlib.sha256(z.read('P10_bj_rent_hedonic/'+rec['file'])).hexdigest()==rec['sha256'],rec['file']
digest=hashlib.sha256(target.read_bytes()).hexdigest()
(OUT/'SHA256.txt').write_text(digest+'  '+target.name+'\n',encoding='utf-8')
print(json.dumps({'file':str(target),'files':len(files),'bytes':target.stat().st_size,'sha256':digest},ensure_ascii=False))

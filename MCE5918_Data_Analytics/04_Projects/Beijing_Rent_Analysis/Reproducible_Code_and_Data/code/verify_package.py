"""Verify source coverage, archive hashes and an independent extracted project."""
from pathlib import Path
from datetime import datetime
import hashlib,json,subprocess,sys,zipfile

R=Path(__file__).resolve().parents[1]
archive=R/'output/北京租房项目_完整提交包.zip'
expected=(R/'output/SHA256.txt').read_text(encoding='utf-8').split()[0]
assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected,'Archive SHA256 mismatch'
prefix=R.name+'/'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None,'ZIP CRC failure'
    names=set(z.namelist())
    manifest=json.loads(z.read(prefix+'docs/delivery/交付文件清单.json'))
    for entry in manifest:
        assert hashlib.sha256(z.read(prefix+entry['file'])).hexdigest()==entry['sha256'],entry['file']
    source_files=sorted(p.relative_to(R).as_posix() for p in (R/'code').iterdir() if p.suffix in {'.py','.mjs'})
    for rel in source_files+['code/requirements.lock.txt','code/requirements.txt','reports/course_paper/main.tex']:
        assert prefix+rel in names,'Missing source or dependency file: '+rel
    for name in names:
        parts=Path(name).parts
        assert not set(parts)&{'tmp','node_modules','__pycache__','.venv'},'Unexpected build/runtime file: '+name
    build_root=(R/'tmp/builds').resolve();build_root.mkdir(exist_ok=True,parents=True)
    destination=build_root/('package_check_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    assert destination.resolve().is_relative_to(R.resolve())
    destination.mkdir()
    for name in names:
        assert not Path(name).is_absolute() and (destination/name).resolve().is_relative_to(destination.resolve()),name
    z.extractall(destination)

copy=destination/R.name
result=subprocess.run([sys.executable,'-X','utf8',str(copy/'code/validate_project.py')],cwd=copy,capture_output=True,text=True,encoding='utf-8')
if result.returncode:
    print(result.stdout);print(result.stderr,file=sys.stderr)
    raise SystemExit(result.returncode)
validation=json.loads((copy/'artifacts/validation.json').read_text(encoding='utf-8'))
report={'archive_extraction':'passed','archive_sha256':'passed','file_hashes':'passed',
        'independent_directory_validation':'passed','project_checks_passed':validation['passed'],
        'source_count':len(source_files),'source_files':source_files,
        'tex_source_included':True,'excluded_build_and_runtime_paths_absent':True}
(R/'artifacts/package_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='source_files'},ensure_ascii=False))

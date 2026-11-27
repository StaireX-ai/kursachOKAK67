"""Создаёт архив проекта без окружения, секретов и временных файлов."""
from pathlib import Path
import hashlib
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SKIP={'.venv','.git','__pycache__','.pytest_cache','.hypothesis','coverage'}


def main():
    try:
        target=ROOT.parent/'Курсовая_Барболин_v1.zip'
        files=[]
        for p in sorted(ROOT.rglob('*')):
            rel=p.relative_to(ROOT)
            if not p.is_file() or any(v in SKIP for v in rel.parts):continue
            if p.name=='.env' or (p.name.startswith('.coverage') and p.name!='.coveragerc') or p.suffix in {'.pyc','.zip'}:continue
            if rel.parts[0]=='artifacts' and (p.name.startswith(('probe','ctrace','green','page_','review_','.')) or p.name.endswith('_server.log')):continue
            files.append(p)
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            sums=[]
            for p in files:
                rel=p.relative_to(ROOT).as_posix();z.write(p,'recipe-coursework/'+rel)
                sums.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+rel)
            z.writestr('recipe-coursework/SHA256SUMS.txt','\n'.join(sums)+'\n')
        print(target, target.stat().st_size, 'bytes',len(files),'files')
    except (OSError, zipfile.BadZipFile):raise


if __name__=='__main__':main()

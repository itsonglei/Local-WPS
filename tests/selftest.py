"""Checker self-test, not editor acceptance."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys
from make_fixtures import writer, spreadsheet

checker = Path(__file__).with_name('check_roundtrip.py')
with TemporaryDirectory() as d:
    w, s = Path(d)/'writer.docx', Path(d)/'sheet.xlsx'
    for name, edited, wrong, flag, expected in [('original',False,False,False,0),('expected edit',True,False,True,0),('bad cached value',True,True,True,1),('edit missing',False,False,True,1)]:
        writer(w,edited); spreadsheet(s,edited,wrong)
        result = subprocess.run([sys.executable,str(checker),str(w),str(s)]+(['--edited'] if flag else []),capture_output=True,text=True)
        assert result.returncode == expected, (name,result.stdout,result.stderr)
        print('PASS checker self-test:',name)

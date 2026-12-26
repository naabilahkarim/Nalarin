import json
from pathlib import Path
from streamlit.testing.v1 import AppTest
from engine import analyze,examples
root=Path(__file__).parent
app=AppTest.from_file(str(root/'app.py')).run()
assert not app.exception
for name in ['index.html','move.js','ui.js','data.js','engine.js','style.css']:
    assert (root/'frontend'/name).stat().st_size>100
assert [analyze(q)['i'] for q in examples]==[0,1,3]
r=analyze(examples[2],'algoritma klasifikasi')
assert analyze(r['next'],r['topic'])['i']==4
for s in ['', 'tes', 'x'*501]:
    try: analyze(s)
    except ValueError: continue
    raise AssertionError(s)
print('Uji modul dan startup Streamlit berhasil')

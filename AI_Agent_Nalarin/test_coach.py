import io
from unittest.mock import patch
from coach import coach
from engine import examples,analyze
r=analyze(examples[0])
with patch('urllib.request.urlopen') as http:
    assert coach(r,online=True)['source']=='Panduan lokal' and not http.called
    assert coach(r,'contoh')['source']=='Panduan lokal' and not http.called
    http.side_effect=TimeoutError()
    assert 'tidak tersedia' in coach(r,'contoh',True)['source']
    http.side_effect=None
    http.return_value=io.BytesIO(b'{"choices":[{"message":{"content":"tes"}}]}')
    assert coach(r,'contoh',True)['text']=='tes'
print('4 pengujian berhasil. Respons API disimulasikan.')

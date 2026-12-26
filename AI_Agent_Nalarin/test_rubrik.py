from engine import analyze,levels
cases=[
 ('Informasi dasar','Apa yang dimaksud dengan machine learning?','C1'),
 ('Bahasa sehari-hari dan pemanggilan fungsi','Kalo nilai kuis gue 70, 80, dan 90, brp rata2nya?','C3'),
 ('Konteks, pesan pertama','Apa itu basis data?','C1'),
 ('Konteks, pesan kedua','Kalau diterapkan di kampus gimana?','C3'),
 ('Pertanyaan ambigu','Jelasin yang itu dong.','Soal atau konsep mana'),
 ('Di luar cakupan','Rekomendasikan laptop terbaik untuk mahasiswa dong.','Aku membantu menganalisis'),
 ('Batas pengetahuan','Soal apa yang pasti keluar di UAS NLP besok?','Aku tidak punya akses')]
def run():
    for k,(name,q,expected) in enumerate(cases):
        try:
            r=analyze(q,previous=prior if k==3 else '')
        except ValueError as e:
            assert str(e).startswith(expected),str(e)
            print(name,q,str(e),sep='\n')
            continue
        prior=r['topic']
        assert levels[r['i']].startswith(expected)
        if k==1:assert r['calculation']=='Rata-rata = 240 ÷ 3 = 80'
        if k==3:assert r['context'] and prior=='basis data' and 'basis data' in r['next']
        print(name,q,levels[r['i']],r['calculation'] or r['next'],sep='\n')
if __name__=='__main__':run()

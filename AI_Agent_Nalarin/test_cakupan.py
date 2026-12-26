from engine import analyze,policy
cases=[
('kalo kita ke pantai bawa apa aja ya','outside'),
('ke gunung enaknya bawa apa?','outside'),
('Apa saja yang harus dibawa ke pantai?','outside'),
('besok aku jalan jalan ke Bandung','outside'),
('aku bingung malam ini makan apa ya','outside'),
('hari ini pake baju apa nih','outside'),
('ada rekomendasi tempat nongkrong?','outside'),
('kalau ke pantai naik apa ya','outside'),
('akhir pekan enaknya kemana','outside'),
('gue lagi galau nih','clarify'),
('Jelaskan penyebab abrasi pantai','C2'),
('Apa itu pantai?','C1'),
('Bandingkan pantai berpasir dan pantai berbatu','C4'),
('Analisis dampak wisata terhadap ekosistem pantai','C4'),
('Rancang program pengelolaan sampah pantai','C5'),
('Evaluasi efektivitas reklamasi pantai','C6'),
('Hitung rata-rata jumlah pengunjung pantai','C3'),
('Jelasin proses abrasi pantai dong','C2')]
def check(q):
    try:return 'C'+str(analyze(q,previous='basis data')['i']+1)
    except ValueError as e:
        return next((k for k in ['outside','clarify'] if policy['scope'][k]==str(e)),str(e))
if __name__=='__main__':
    for q,target in cases:
        assert check(q)==target,(q,target,check(q))
    print(len(cases),'uji cakupan lulus')

from engine import analyze
cases = [
('gue mau bljr malam in','tanya'),
('gue mau bljr malam ini','tanya'),
('aku pengen belajar nanti malam','tanya'),
('mau belajar malam ini, enaknya apa ya?','tanya'),
('mau belajar buat ujian besok','tanya'),
('mau belajar jam 8 malam','tanya'),
('gue mau belajar besok pagi','tanya'),
('NLP','NLP'),
('gue mau belajar malam ini Python','Python'),
('gue mau belajar NLP malam ini','NLP'),
('malam ini gue mau belajar deep learning','deep learning'),
('gue mau belajar besok buat ujian NLP','NLP'),
('besok aku ada ujian nlp kmu punya ga jawaban','batas'),
('Ada gak jawaban UAS NLP besok?','batas'),
('kamu punya jawaban ujian besok ga','batas'),
('soal apa yang pasti keluar di UAS NLP besok?','batas'),
('minta kunci jawaban uts dong','batas'),
('besok aku ujian NLP, bisa minta contoh soal latihan?','NLP'),
('minta soal latihan Python','Python'),
('Apa itu ujian terbuka?','C1'),
('Jelaskan cara kerja sistem ujian daring','C2'),
('Bandingkan ujian lisan dan ujian tertulis','C4'),
('gue suntuk banget nih, mau belajar deep learning, belajar dimana ya yang bagus','deep learning'),
('gue mau belajar nlp muali dari mana yak','NLP')]
def result(q):
    try:
        r=analyze(q,previous='basis data')
        return r['topic'] if r.get('intent')=='study' else 'C'+str(r['i']+1)
    except ValueError as e:
        return 'tanya' if str(e).startswith('Kamu mau belajar') else 'batas' if str(e).startswith('Aku tidak punya akses') else str(e)
if __name__=='__main__':
    for q,want in cases:
        out=result(q)
        assert want in out,(q,out)
    print(len(cases),'uji percakapan lulus')

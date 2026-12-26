import json, math, re
from pathlib import Path
from collections import Counter
model=json.loads(Path(__file__).with_name('model.json').read_text())
levels=model['classes']
examples=['Apa yang dimaksud dengan machine learning?', 'Jelaskan bagaimana cara kerja jaringan saraf tiruan.', 'Bandingkan kelebihan dan kekurangan algoritma SVM dan Decision Tree.']
rules=[
r'apa (?:itu|arti|pengertian|definisi|yang dimaksud(?: dengan)?)|sebutkan|definisikan|tuliskan definisi|siapa|kapan',
r'jelaskan(?: bagaimana)?(?: cara kerja)?|uraikan|terangkan|bagaimana cara kerja|mengapa|ringkaslah',
r'hitung(?:lah)?|terapkan|gunakan|praktikkan|demonstrasikan',
r'bandingkan(?: kelebihan dan kekurangan)?|bedakan|analisis(?:lah)?|analisa|apa perbedaan|identifikasi penyebab',
r'rancang(?:lah)?|buat(?:lah)? rancangan|susun(?:lah)?|ciptakan|kembangkan',
r'evaluasi(?:lah)?|nilai(?:lah)? (?:kelayakan|efektivitas|kualitas)|kritisi|berikan penilaian']
descriptions=['Mengingat definisi, istilah, atau fakta.','Menjelaskan konsep dengan bahasa sendiri.','Memakai metode dalam situasi tertentu.','Mengurai hubungan atau membandingkan bagian.','Menggabungkan gagasan menjadi rancangan baru.','Menilai pilihan berdasarkan bukti dan kriteria.']
prompts=['Jelaskan {t} dengan bahasamu sendiri dan berikan satu analogi.','Terapkan konsep {t} untuk menyelesaikan satu masalah di kampus. Tunjukkan langkahnya.','Analisis bagaimana hasil penerapan {t} berubah jika satu asumsi diubah.','Rancang solusi untuk kasus di kampus berdasarkan hasil analisismu tentang {t}.','Evaluasi rancangan tentang {t} dari segi manfaat, biaya, dan kemudahan penggunaan.','Kritisi keputusanmu tentang {t}. Bukti apa yang dapat mengubah kesimpulanmu?']
def scores(q):
    words=re.findall(r'(?u)\b\w\w+\b',q.lower())
    counts=Counter(words+[' '.join(p) for p in zip(words,words[1:])])
    counts.update('@'+w for w in words[:model.get('prefix',0)])
    parts={k:(1+math.log(n))*model['terms'][k][0] for k,n in counts.items() if k in model['terms']}
    norm=math.sqrt(sum(v*v for v in parts.values())) or 1
    return [b+sum(v*model['terms'][k][i+1] for k,v in parts.items())/norm for i,b in enumerate(model['bias'])],len(parts)
policy={
 'reject':[
  [r'^(?:tolong |coba )?(?:rekomendasi(?:kan|in)?|belikan|pesankan|putar lagu|ramal(?:kan)?|carikan harga|pesan makanan)\b','Aku membantu menganalisis soal kuliah. Untuk latihan, coba tulis “Bandingkan dua laptop berdasarkan kebutuhan praktikum.”'],
  [r'\b(?:pasti (?:akan )?(?:keluar|muncul|diujikan)|bocoran (?:soal|ujian)|kunci jawaban (?:uas|uts)|nilai (?:uas|uts) (?:saya|aku)|menurut (?:modul|slide|dokumen) (?:pribadi|dosen|saya|aku))\b','Aku tidak punya akses ke soal ujian, nilai pribadi, atau dokumen dosen. Tempelkan soal latihan yang boleh dibagikan agar bisa dianalisis.'],
  [r'^(?:(?:tolong|coba) )?(?:jelas(?:kan|in)|bandingkan|analisis|evaluasi|hitung|apa itu|gimana) (?:yang )?(?:ini|itu|tadi|tersebut)(?: (?:dong|ya|gimana))?[?.!]*$','Soal atau konsep mana yang kamu maksud? Tulis topiknya dalam pertanyaan, misalnya “Jelaskan cara kerja indeks basis data.”']
 ],
 'context':r'^(?:(?:kalau|kalo|terus) )?(?:gimana |bagaimana )?(?:cara )?(?:menerapkannya|diterapkan|penerapannya|contoh penerapannya|terapkan itu|contoh penggunaannya|dipakai)(?: di (kampus|kelas|sekolah))?(?: (?:gimana|bagaimana|dong|ya))?[?.!]*$',
 'noContext':'Belum ada topik yang bisa dirujuk. Isi kolom Topik atau tulis satu soal lengkap dulu.',
 'extra':[
  [5,r'\b(?:menurut(?:mu| anda| kamu),? )?apakah (?=.{1,160}\b(?:layak|efektif|tepat|adil)\b.{0,180}\b(?:bukti|alasan|kriteria|dukung|jelaskan)\b)'],
  [4,r'\b(?:bagaimana rancangan|buatkan rancangan|rancanglah|rancang|bikin rancangan)\b'],
  [3,r'\b(?:apa (?:persamaan dan perbedaan|bedanya)|bandingin|bandingkan|bedakan)\b'],
  [2,r'\b(?:berapa|brp|berapa sih|hitungin) (?:nilai )?(?:rata[- ]rata|rata2|rerata|total|hasil kali)(?:nya)?\b'],
  [0,r'\bapa (?:definisi|pengertian|arti|itu|yang dimaksud dengan)\b'],
  [1,r'\b(?:gimana (?:cara kerja|caranya)|jelasin|bagaimana cara kerja|jelaskan)\b']
 ],
 'strip':r'\s+(?:yang (?:bisa|dapat) (?:kamu|anda|kita) buat|layak|efektif|tepat|adil|dong|ya|dengan bahasamu sendiri)\b.*$',
 'badTopic':r'^(?:kalau|kalo|jika|dalam|menurut|apakah|berapa|mengapa|bagaimana|yang|itu|ini|untuk|dengan|sebuah|masing-masing|suatu)\b|[?!;]|\b(?:tersebut|gimana|brp)\b',
 'avg':r'\b(?:rata[- ]rata|rata2|rerata)(?:nya)?\b',
 'numbers':r'(?:^|[ :])([0-9]{1,6}(?:(?:, | dan |, dan )[0-9]{1,6})+)(?:,? (?:brp|berapa) (?:rata[- ]rata|rata2|rerata)(?:nya)?)?[?.!]*$',
 'generic':['Jelaskan konsep dalam soal dengan bahasamu sendiri dan berikan satu contoh.','Gunakan konsep tadi untuk menyelesaikan satu masalah di kampus. Jelaskan langkahnya.','Bandingkan hasilmu sebelum dan sesudah satu data diubah. Apa penyebab perbedaannya?','Rancang solusi berdasarkan perbandingan tadi. Bagian mana dari tiap pilihan yang kamu gunakan?','Evaluasi rancanganmu dengan dua kriteria. Bagian mana yang perlu diperbaiki?','Kritisi keputusanmu. Bukti apa yang bisa membuatmu mengubah kesimpulan?'],
 'compare':'Rancang satu percobaan untuk membandingkan {t}. Tentukan data dan ukuran keberhasilannya.',
 'avgNext':'Analisis bagaimana rata-rata berubah jika nilai tertinggi dikeluarkan. Mengapa hasilnya berubah?'
}

# Permintaan belajar diproses terpisah dari enam kelas Bloom.
policy['study'] = {
 'typos': {'dimana':'di mana','dmn':'di mana','dmna':'di mana','yg':'yang','bgs':'bagus','belajarnya':'belajar','gw':'saya','gue':'saya','gua':'saya','pgn':'ingin','pengen':'ingin','bljr':'belajar','beljr':'belajar','belajarr':'belajar','muali':'mulai','mulaiin':'mulai','blajar':'belajar','mauu':'mau','beljar':'belajar','plis':'tolong','mulaii':'mulai','mulay':'mulai','mulainya':'mulai','dr':'dari','dri':'dari','mn':'mana','gmn':'gimana','gmnnya':'gimana','yak':'ya'},
 'cleanup':r'(?: (?:dong|ya+|nih|sih|deh|kak|bang|dulu|dari nol|untuk pemula|buat pemula|dari awal|itu|tadi|harus|enaknya|baiknya|sebaiknya|mesti|aku|saya|mau|ingin|dan|tapi|bingung|baru|belajar))+$',
 'patterns':[
  r'^(?:(?:saya|aku|kita|mau|ingin|baru|kalau|kalo|coba|tolong|lagi|banget|cara|gimana|bagaimana|mulai|harus|bisa|bantu|dong|kak|minta|tips|untuk|nih|bingung|enaknya|belajar dari nol) )*(?:belajar|mempelajari|pelajari|pelajarin|memulai belajar)(?: (.*))?$',
  r'^(?:(?:gimana|bagaimana|kalau|kalo|aku|saya|harus|enaknya|sebaiknya|terus|mau|mulai|ingin|belajar|nlp|python|sql|basis data|machine learning) )*(?:mulai dari mana|mulai darimana|mulai dari apa|mulai belajar apa|belajar apa dulu)(?: (?:ya+|dong|nih|sih|kak|dulu))*$',
  r'^(?:tolong |minta |kasih )?(?:roadmap(?: belajar)?|urutan belajar|tips belajar|rekomendasi belajar|rekomendasi materi|rekomendasi(?:kan|in)? (?:materi )?belajar|cara memulai belajar)(?: (.*))?$'
 ],
 'suffix':r'(?:^| )(?:mulai dari mana|mulai darimana|mulai dari apa|dari mana|darimana|gimana|bagaimana|apa dulu|apa aja|mulai belajar apa|belajar apa dulu)(?: .*)?$',
 'empty':r'^(?:apa|apa saja|aja|ini|itu|di mana|mana|yang mana|sendiri|dari nol|dari awal|untuk pemula|buat pemula|topik tadi|materi tadi)?$',
 'missing':'Kamu mau mulai belajar topik apa? Misalnya NLP, Python, atau basis data.',
 'academic':r'^(?:jelaskan|jelasin|sebutkan|apa itu|apa perbedaan|bandingkan|analisis|evaluasi|rancang|hitung|terapkan|mengapa|kenapa|uraikan|buatlah)\b',
 'intro':r'^.*?\b(?=(?:mau|ingin|pengen|mulai|lagi) (?:mulai )?belajar\b)',
 'where':r'\b(?:di mana|rekomendasi(?:kan|in)?|sumber|platform|kursus|website|situs|tempat|channel|link)\b',
 'prefix':r'^(?:(?:kalau|kalo|terus|ya|sih|nih|dong|yang bagus|enaknya|bagusnya|saya|aku|bisa|mau|ingin|untuk|buat|mulai|di mana|belajar|tempat|sumber|materi|kursus|situs|website|platform|channel|rekomendasi(?:kan|in)?|minta|tolong) )+',
 'tail':r'(?:^| )(?:(?:belajar|enaknya|bagusnya|yang bagus|itu|bisa|ya|sih|nih|dong) )*(?:di mana|ada rekomendasi|yang bagus|sumber belajar|rekomendasi|website|situs|kursus|platform|channel)(?: .*)?$',
 'sources':{
  'deep learning':['Tutorial TensorFlow berbahasa Indonesia membahas cara mengenali gambar pakaian. Untuk latihan pertama, lihat satu gambar dan bandingkan prediksi model dengan label aslinya.','https://www.tensorflow.org/tutorials/keras/classification?hl=id'],
  'Natural Language Processing (NLP)':['Hugging Face LLM Course membahas pengolahan bahasa dan Transformer. Mulai dari pengantar di bab pertama.','https://huggingface.co/learn/llm-course/chapter1/1'],
  'Python':['Tutorial Python berbahasa Indonesia memuat contoh kode. Mulai dengan bagian pengenalan Python dan coba operasi sederhana pada teks.','https://docs.python.org/id/3/tutorial/'],
  'machine learning':['Google Machine Learning Crash Course menyediakan materi dan latihan. Mulai dari regresi linear.','https://developers.google.com/machine-learning/crash-course'],
  'basis data':['SQLite Tutorial menyediakan latihan SQL. Mulai dari SELECT untuk membaca isi tabel.','https://www.sqlitetutorial.net/']
 },
 'topics':[
  [r'^(?:dl|deep learning|deep learning dl|pembelajaran mendalam)$','deep learning','Mulai dari cara kerja satu neuron, lalu pelajari fungsi aktivasi dan perhitungan loss. Setelah itu, coba klasifikasi gambar sederhana.','Apa perbedaan data latih dan data uji dalam klasifikasi gambar?'],
  [r'^(?:nlp|natural language processing(?: nlp)?|pemrosesan bahasa alami)$','Natural Language Processing (NLP)','Mulai dari tokenisasi. Coba pecah kalimat “Saya belajar NLP” menjadi tiga kata. Setelah itu, pelajari pembersihan teks, TF-IDF, word embedding, lalu Transformer.','Apa perbedaan tokenisasi dan pembersihan teks?'],
  [r'^(?:python|pemrograman python)$','Python','Mulai dari variabel dan tipe data. Coba simpan tiga nilai kuis dalam sebuah list, lalu hitung rata-ratanya. Setelah itu, pelajari percabangan, perulangan, dan fungsi.','Apa perbedaan list dan tuple dalam Python?'],
  [r'^(?:basis data|database|sql)$','basis data','Mulai dari tabel, baris, dan kolom. Buat contoh tabel mahasiswa dan mata kuliah, lalu pelajari primary key, relasi, dan kueri SQL.','Apa perbedaan primary key dan foreign key?'],
  [r'^(?:ml|machine learning|pembelajaran mesin)$','machine learning','Mulai dengan contoh klasifikasi email spam. Kenali fitur dan label, pisahkan data latih dan data uji, lalu coba satu model klasifikasi sederhana.','Apa perbedaan data latih dan data uji?']
 ],
 'default':['Mulai dengan mencari satu contoh penggunaan {t} dalam kehidupan sehari-hari. Catat istilah yang belum kamu pahami, pelajari definisinya, lalu coba satu latihan sederhana.','Apa itu {t}?'],
 'nlpContext':'Coba gunakan NLP untuk mengelompokkan pertanyaan mahasiswa tentang KRS. Tentukan kategorinya, siapkan contoh pertanyaan, lalu periksa hasil klasifikasinya.'
}


study=policy['study']
study['typos'].update({'bljar':'belajar','bljrnya':'belajar','belajr':'belajar','mlm':'malam','bsk':'besok','ntar':'nanti','skrng':'sekarang','skrg':'sekarang','mauu':'mau','pengen':'ingin','pengenin':'ingin'})
study['time']=r'\b(?:(?:malam|pagi|siang|sore|petang|hari|minggu|bulan|akhir pekan)(?: (?:ini|in|ni|nih|nanti|depan|besok))?|nanti|besok|lusa|sekarang|tadi|sebentar lagi|habis ini|setelah ini|(?:jam|pukul) [0-9]{1,2}(?: [0-9]{2})?|selama [0-9]+ (?:jam|menit))\b'
study['examPrep']=r'^(?:(?:buat|untuk|persiapan|menghadapi|menjelang|persiapan menghadapi) )?(?:ujian|uas|uts|kuis)(?: |$)| (?:buat|untuk|menjelang) (?:ujian|uas|uts|kuis)$'
study['missing']='Kamu mau belajar topik apa? Misalnya NLP, Python, atau basis data.'
study['empty']=r'^(?:apa|apa saja|aja|ini|in|itu|di mana|mana|yang mana|sendiri|dari nol|dari awal|untuk pemula|buat pemula|topik tadi|materi tadi|(?:enaknya |bagusnya |sebaiknya )?apa(?: ya| dulu)?|enaknya|bagusnya|sebaiknya|di kampus|di rumah|di kos|materi|sesuatu|buat|untuk|lagi|dulu|bareng|dong|bentar|yang gampang|yang bagus|tapi bingung|sambil istirahat)?$'
study['refer']=r'\b(?:tadi|lanjut|topik itu|materi itu|yang itu|tersebut|belajarnya)\b|^(?:mulai dari mana|mulai dari apa|belajar di mana|di mana belajarnya|belajar apa dulu)\b'
policy['exam']=r'\b(?:ujian|uas|uts|kuis|tes|exam)\b'
policy['askExam']=r'\b(?:(?:punya|ada|pnya|minta|kirim(?:in|kan)?|tau|tahu|kasih|bagi|bisa kasih|butuh|bocorin|spill|kasi|carikan|mau|pengen|boleh minta|bisa minta)(?: [a-z0-9]+){0,4} (?:jawab(?:an)?(?:nya)?|jwb(?:an)?(?:nya)?|kunci|bocoran|soal(?:nya)?)|(?:jawaban|soal|kunci jawaban)(?:nya)? (?:apa|dong|ada|udah ada|yang keluar|apa saja)|kunci jawaban|bocoran|(?:apa|soal) (?:aja |saja )?yang (?:bakal |akan )?keluar|(?:jawaban|soal)(?:nya)? .{0,60}\b(?:punya|spill|kirim|kasih|ada ga))\b'
policy['practice']=r'\b(?:latihan|contoh soal|simulasi|soal tahun lalu|bahas soal|pembahasan|periksa jawaban|cek jawaban|jawaban saya|jawabanku|jawaban aku|bandingkan jawaban|cara menjawab|beri contoh)\b'
policy['noExam']='Aku tidak punya akses ke soal atau jawaban ujianmu. Kalau mau berlatih, kirim satu soal latihan atau tulis materi yang ingin kamu pelajari.'
study['practiceRequest']=r'^(?!.*\b(?:jelaskan|bandingkan|hitung|analisis|evaluasi|rancang|apa itu|mengapa)\b).*\b(?:minta|punya|bikin(?:in)?|buat(?:kan)?|kasih|kirim|ada|mau|ingin|tolong)\b.*?\b(?:contoh soal|soal latihan|latihan soal|latihan (?:uas|uts|ujian))\b'
study['practiceTopic']='Topik apa yang ingin kamu latih? Misalnya, “Aku mau belajar NLP” atau “Aku mau belajar basis data”.'
def study_request(q,topic,previous):
    cfg=policy['study']
    words=re.findall(r'[a-z0-9+#]+',q.lower())
    text=' '.join(cfg['typos'].get(w,w) for w in words)
    if re.search(cfg['academic'],text):return
    if re.search(cfg['practiceRequest'],text):
        for regex,name,guide,example in cfg['topics']:
            if re.search(r'\b'+regex[1:-1]+r'\b',text,re.I):
                return dict(resource='',q=q,intent='study',i=None,raw=None,topic=name,clue='',next=example,context=False,place='',calculation='',guide='Untuk latihan, coba jawab pertanyaan berikut. '+guide)
        raise ValueError(cfg['practiceTopic'])
    if re.search(r'\b(?:belajar|mempelajari|pelajari|pelajarin|kursus)\b',text):
        text=' '.join(re.sub(cfg['time'],' ',text).split())
    where=bool(re.search(cfg['where'],text) and re.search(r'\b(?:belajar|mempelajari|kursus)\b',text))
    if not where or not re.search(r'^(?:di mana|rekomendasi|tempat|sumber|kursus|situs|website|platform|channel)\b',text):
        text=re.sub(cfg['intro'],'',text)
    if where:
        subject=re.sub(cfg['prefix'],'',text+' ').strip()
        subject=re.sub(cfg['tail'],'',subject).strip()
        text='belajar '+subject if subject else 'belajar'
    for pattern in cfg['patterns']:
        m=re.match(pattern,text)
        if not m:continue
        candidate=m[1] if m.groups() else text
        candidate=re.sub(cfg['suffix'],'',candidate or '')
        if not m.groups() and not re.search(r'\b(?:nlp|python|sql|basis data|machine learning)\b',candidate):candidate=''
        candidate=re.sub(cfg['cleanup'],'',' '+candidate).strip()
        candidate=re.sub(cfg['examPrep'],'',candidate).strip()
        if re.fullmatch(cfg['empty'],candidate) or candidate in ('materi itu','topik itu','yang tadi'):candidate=''
        explicit=' '.join(re.sub(cfg['time'],' ',topic.lower()).split())
        if re.fullmatch(cfg['empty'],explicit):explicit=''
        t=explicit[:100] or candidate or (previous if re.search(cfg['refer'],q,re.I) else '')
        if not t or len(t)>75 or len(t.split())>8:raise ValueError(cfg['missing'])
        tip,nxt=cfg['default']
        for regex,name,guide,example in cfg['topics']:
            if re.fullmatch(regex,t,re.I):
                t,tip,nxt=name,guide,example
                break
        url=''
        if where:
            tip,url=cfg['sources'].get(t,('Untuk '+t+', kamu lebih suka video, buku, atau latihan interaktif? Aku belum punya rujukan khusus untuk topik ini.',''))
        return dict(resource=url,q=q,intent='study',i=None,raw=None,topic=t,clue='',next=nxt.replace('{t}',t),
                    context=bool(previous and not candidate and not topic.strip()),place='',calculation='',guide=tip.replace('{t}',t))

def hitung_rata_rata(q):
    m=re.search(policy['numbers'],q,re.I)
    if not m or re.search(r'\d|[-+]$',re.sub('rata2','rerata',q[:m.start()],flags=re.I)):return ''
    values=list(map(int,re.findall('[0-9]+',m[1])))
    value=math.floor(sum(values)*100/len(values)+0.5)/100
    result=f'{value:.2f}'.rstrip('0').rstrip('.').replace('.',',')
    return f"Rata-rata = {sum(values)} ÷ {len(values)} = {result}"


# Recognize requests for personal advice before forcing a Bloom label.
policy['scope']={
 'task':r'\b(?:jelaskan|jelasin|uraikan|analisis|analisislah|bandingkan|bandingin|evaluasi|hitung|rancang|teliti|identifikasi|terapkan|definisikan|kritisi|buktikan|klasifikasikan|apa itu|apa bedanya|pengertian|definisi|mengapa|apa penyebab|apa dampak|bagaimana proses|cara kerja|faktor|pengaruh|dampak|penyebab|perbedaan|persamaan|berdasarkan|menurut teori|rata rata|rata2|praktikum|penelitian|studi kasus|observasi|tugas kuliah|materi kuliah|kuliah lapangan|survei|metode|belajar|bljr|mempelajari)\b',
 'advice':r'\b(?:(?:bawa|bawain|dibawa|membawa|pakai|pake|dipakai|makan|minum|masak|beli|pesan|nonton|ngapain|naik|nginep|menginap|main|liburan|jalan jalan|nongkrong|pergi|pake baju|bawa barang|bawa bekal)(?: (?:apa|apaan|mana|di mana|dimana|ke mana|kemana|apa aja|yang mana|enaknya|apa saja|apa ya))|(?:apa|apaan)(?: (?:aja|saja|yang|yg|perlu|harus|wajib|aku|kita|gue|saya|mesti|enak|bagus|cocok|sebaiknya|buat|untuk)){0,6} (?:dibawa|bawa|kubawa|dipakai|dibeli|dimakan|dipesan|ditonton)|(?:enak|bagus|cocok)(?:nya)? (?:makan|bawa|pakai|pake|kemana|ke mana|beli|nonton|ngapain|jalan|liburan)|(?:outfit|bekal|bawaan|baju|sepatu|oleh oleh|barang|perlengkapan) (?:apa|buat|untuk|ke|yang cocok)|(?:saran|rekomendasi|rekomendasiin|rekomendasikan|rekomen|rekomendasiin dong) (?:tempat|film|hotel|laptop|makanan|wisata|lagu|outfit|baju|sepatu|restoran|menu)|(?:liburan|wisata|piknik|healing|jalan jalan|ngedate|nongkrong) (?:ke|di|bareng|sama|besok|hari|akhir|dong)|(?:mending|bagusan) (?:ke|beli|makan|pake|pakai|nonton)|(?:kamu|kmu|lo|lu) (?:lagi apa|udah makan|suka apa|tinggal di mana))\b',
 'casual':r'\b(?:gue|gua|gw|aku|kalo kita|kalau kita|enaknya|mending|dong|nih|gimana ya|apa aja ya|apa ya|kira kira|saran dong)\b',
 'outside':'Aku membantu membahas soal kuliah. Kalau ini untuk tugas, ceritakan apa yang diminta dosen supaya aku bisa membantu menganalisisnya.',
 'clarify':'Ini untuk tugas kuliah atau kamu sedang mencari saran sehari-hari? Kalau untuk tugas, tulis pertanyaan lengkapnya.'
}
def analyze(q,topic='',previous=''):
    q=' '.join(q.split())
    if any(re.fullmatch(k[0],q,re.I) for k in policy['study']['topics']):
        answer=study_request('belajar '+q,'','')
        if answer:return dict(answer,q=q)
    if len(q)>500 or len(q.split())<2:raise ValueError('Tulis satu pertanyaan lengkap, maksimal 500 karakter.')
    message=' '.join(re.findall(r'[a-z0-9]+',q.lower()))
    if re.search(policy['exam'],message) and re.search(policy['askExam'],message) and not re.search(policy['practice'],message):
        raise ValueError(policy['noExam'])
    for pattern,msg in policy['reject']:
        if re.search(pattern,q,re.I):
            if pattern==policy['reject'][0][0] and re.match(r'^rekomendasi(?:kan|in)? (?:(?:materi|tempat|situs|website|platform|sumber|channel) )?belajar\b',q,re.I):continue
            raise ValueError(msg)
    study=study_request(q,topic,previous)
    if study:return study
    scope=policy['scope']
    if not re.search(scope['task'],message) and not re.match(policy['context'],q,re.I):
        if re.search(scope['advice'],message):raise ValueError(scope['outside'])
        if re.search(scope['casual'],message) and not any(re.search(expr,message) for _,expr in policy['extra']):
            raise ValueError(scope['clarify'])
    vals,n=scores(q)
    raw=max(range(6),key=vals.__getitem__)
    match=next(((j,m) for j,p in enumerate(rules) if (m:=re.match('(?:'+p+r')\b',q,re.I))),None)
    context=re.match(policy['context'],q,re.I)
    if context:match=(2,context)
    elif not match:match=next(((j,m) for j,p in policy['extra'] if (m:=re.search(p,q,re.I))),None)
    if not match and (not n or (len(q.split())<4 and not re.search(r'\b(apa|bagaimana|mengapa|kenapa|mana|siapa|kapan|berapa|apakah|buktikan|pilih|buat|tunjukkan|tentukan|hitung|uraikan|jelaskan|sebutkan|bandingkan|rancang|analisis|evaluasi)\b',q,re.I))):
        raise ValueError('Belum terbaca sebagai soal. Coba awali dengan “Jelaskan” atau “Bandingkan”.')
    i,m=match or (raw,None)
    avg=i==2 and re.search(policy['avg'],q,re.I)
    t=topic.strip()[:100]
    if context:
        t=t or previous
        if not t:raise ValueError(policy['noContext'])
    elif not t and avg:t='rata-rata'
    elif not t and m:
        t=re.sub(policy['strip'],'',q[m.end():].strip(' .?!,:'),flags=re.I).strip(' .?!,:')
        if len(t)>75 or len(t.split())>9 or re.search(policy['badTopic'],t,re.I):t=''
    if m and not context and not t and not q[m.end():].strip(' .?!,:') and not m.start():raise ValueError('Tambahkan topik setelah kata perintah.')
    template=prompts[i] if t else policy['generic'][i]
    place=(context[1] or '').lower() if context else ''
    if context:template='Analisis kendala yang bisa muncul saat menerapkan {t}'+(' di '+place if place else '')+'. Apa penyebabnya?'
    elif avg:template=policy['avgNext']
    elif i==3 and re.search(r'\b(?:dan|dengan|versus|vs)\b',t,re.I):template=policy['compare']
    return dict(q=q,i=i,raw=raw,topic=t,clue=m[0] if m else '',next=template.format(t=t),context=bool(context),place=place,calculation=hitung_rata_rata(q) if avg else '')

const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
const q=$('#q'),t=$('#t'),res=$('#res'),list=[],modal=$('dialog')
const topics=['machine learning','jaringan saraf tiruan','algoritma klasifikasi']
const tasks=[
'Apa yang dimaksud dengan basis data?',
'Jelaskan cara kerja indeks dalam basis data.',
'Gunakan SQL untuk mencari mahasiswa yang belum mengisi KRS.',
'Bandingkan basis data relasional dan nonrelasional.',
'Rancang basis data untuk peminjaman buku di kampus.',
'Evaluasi kelayakan basis data perpustakaan berdasarkan waktu aksesnya.']
const subjects=['basis data','indeks basis data','kueri SQL','basis data relasional dan nonrelasional','basis data perpustakaan','basis data perpustakaan']
const embedded=location.pathname.includes('/component/')
let pending=null,seq=0,edited=false,previous=''
let boundQuestion=null
function el(p,tag,text='',cls=''){
 const x=document.createElement(tag)
 x.className=cls;x.textContent=text;p.append(x);return x
}
function button(p,text,cb,cls='plain'){
 const x=el(p,'button',text,cls);x.type='button';x.onclick=cb;return x
}
function go(x){if(window.moves)moves.go(x);else x.focus()}
function page(id){
 all('main>section:not(#legend)').forEach(x=>x.hidden=x.id!==id)
 all('nav button').forEach(x=>{
  if(x.dataset.page===id)x.setAttribute('aria-current','page')
  else x.removeAttribute('aria-current')
 })
 $('#legend').hidden=id==='history'
 $('#legend h2').hidden=id==='guide'
 if(id==='history')historyList()
 window.moves?.top()
 document.title=$('[aria-current]').textContent+' | Nalarin'
 const h=$('#'+id+' h1')
 h.tabIndex=-1;h.focus({preventScroll:true});window.moves?.setup()
}
function clear(){
 if(pending)edited=true
 res.hidden=true;res.replaceChildren();q.removeAttribute('aria-invalid')
 $('#err').replaceChildren();delete $('#err').dataset.system
 $('#count').textContent=q.value.length+' / 500'
}
function fill(a,b){
 if($('#home').hidden)page('home')
 q.value=a;t.value=b;boundQuestion=q.value;clear();go(q)
}
let current=-1
const card=$('.flash')
function selectCard(i,direction=Math.sign(current-i)){
 if(i===current)return
 if(current!==-1)window.moves?.deal(card,direction)
 current=i
 card.dataset.level=i+1
 $('.switch').dataset.level=i+1
 $('#big').textContent='C'+(i+1)
 $('#name').textContent=levels[i].slice(3)
 $('#sample').textContent=tasks[i]
 $('#position').textContent=(i+1)+' / 6'
 all('#face .steps i').forEach((bar,j)=>bar.classList.toggle('filled',j<=i))
 $('.use-card').onclick=()=>fill(tasks[i],subjects[i])
 all('.switch button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i))
}
let start
card.addEventListener('pointerdown',e=>{
 if(e.isPrimary && e.pointerType!=='mouse' && !e.target.closest('button'))start=e
})
card.addEventListener('pointercancel',()=>{start=null})
card.addEventListener('pointerup',e=>{
 if(!start||start.pointerId!==e.pointerId)return
 const dx=e.clientX-start.clientX,dy=e.clientY-start.clientY
 start=null
 if(Math.abs(dx)>Math.max(42,Math.abs(dy)*1.5)){
  const dir=Math.sign(dx)
  selectCard((current-dir+tasks.length)%tasks.length,dir)
 }
})
$('.switch').addEventListener('keydown',e=>{
 const dir={ArrowLeft:1,ArrowRight:-1}[e.key]
 if(!dir)return
 e.preventDefault()
 const index=(current-dir+tasks.length)%tasks.length
 selectCard(index,dir)
 all('.switch button')[index].focus()
})
function resultLabel(r){return r.intent==='study'?'Rekomendasi belajar':levels[r.i]}
function render(r){
 res.replaceChildren();res.hidden=false
 const a=el(res,'div'),b=el(res,'div','','suggestion')
 res.dataset.level=r.intent==='study'?'study':r.i+1
 el(a,'h2',resultLabel(r))
 const question=el(a,'p','','question')
 const start=r.clue?r.q.indexOf(r.clue):0
 question.append(r.q.slice(0,start))
 if(r.clue)el(question,'mark',r.clue)
 question.append(r.q.slice(start+(r.clue?.length||0)))
 previous=r.topic
 t.value=r.topic
 boundQuestion=q.value
 if(r.context)el(a,'p','Topik lanjutan: '+r.topic,'question')
 if(r.calculation)el(a,'p',r.calculation,'question')
 if(r.intent==='study'){
  el(a,'h3',r.topic)
  el(a,'p',r.guide)
  if(r.resource&&Object.values(db.policy.study.sources).some(([,url])=>url===r.resource)){
   const link=el(a,'a','Buka materi '+r.topic)
   link.href=r.resource
   link.target='_blank'
   link.rel='noopener noreferrer'
   link.style.color='inherit'
  }
 }else{
 el(a,'p',descriptions[r.i])
 if(r.raw!==r.i)el(a,'p','Model memperkirakan '+levels[r.raw]+'. Nalarin memilih C'+(r.i+1)+' berdasarkan frasa “'+r.clue+'”. Periksa apakah sesuai dengan maksud soal.','warning')
 const c=r.coach||{source:'Panduan lokal',text:localTip(r)}
 el(a,'h3','Cara menjawab');el(a,'p',c.text);el(a,'small',c.source)
 const info=el(a,'details','','method')
 el(info,'summary','Bagaimana Nalarin menentukan tingkatnya?')
 el(info,'p','Linear SVM memperkirakan '+levels[r.raw]+' berdasarkan kata dan pasangan kata dalam soal. '+(r.clue?'Aturan untuk “'+r.clue+'” menentukan hasil akhir, yaitu '+resultLabel(r)+'.':'Tidak ada frasa yang cocok dengan aturan, jadi Nalarin memakai prediksi model.')+(r.calculation?' Fungsi hitung_rata_rata menjumlahkan nilai lalu membaginya dengan banyaknya nilai.':''))
 }
 el(b,'h3','Pertanyaan lanjutan');el(b,'p',r.next)
 button(b,'Coba pertanyaan lanjutan',()=>fill(r.next,r.topic),'primary')
 window.moves?.enter(b);go(res)
}
function historyList(){
 const log=$('#log');log.replaceChildren();$('#tools').hidden=!list.length
 if(!list.length){
  const empty=el(log,'div');empty.id='empty'
  el(empty,'h2','Belum ada pertanyaan')
  el(empty,'p','Setelah kamu menganalisis soal, hasil dan saran akan muncul di sini.')
  button(empty,'Tulis pertanyaan',()=>{page('home');go(q)},'primary')
 }
 for(const r of list){
  const x=el(log,'article','','entry')
  el(x,'b',resultLabel(r));const y=el(x,'div')
  el(y,'h2',r.q);el(y,'p','Lanjutan: '+r.next)
  button(x,'Buka kembali',()=>{fill(r.q,r.topic);render(r)}).setAttribute('aria-label','Buka kembali '+r.q)
 }
}
function finish(r,error){
 clearTimeout(pending);pending=null
 $('#submit').disabled=false;$('#submit').textContent='Analisis pertanyaan'
 if(edited)return
 if(error){
  const notice=$('#err')
  const index=db.policy.reject.findIndex(([,message])=>message===error)
  const title=error===policy.scope.outside?'Di luar cakupan Nalarin':error===policy.scope.clarify?'Boleh kasih konteks?':error===policy.noExam?'Batas informasi':error===policy.study.missing?'Topik belajar':['Di luar cakupan Nalarin','Batas informasi','Maksudmu yang mana?'][index]
  const system=error.startsWith('Sesi tidak merespons')
  if(system)notice.dataset.system='true'
  notice.replaceChildren()
  el(notice,'strong',system?'Koneksi terputus':title||'Perjelas pertanyaanmu')
  el(notice,'span',error)
  if(!$('#home').hidden)go(q)
  return
 }
 list.unshift(r);list.splice(30)
 if($('#history').hidden===false)historyList()
 if(!$('#home').hidden&&q.value.trim().replace(/\s+/g,' ')===r.q)render(r)
}
function send(type,obj={}){parent.postMessage({isStreamlitMessage:true,type:'streamlit:'+type,...obj},'*')}
if(embedded){
 window.addEventListener('message',e=>{
  if(e.source!==parent||e.data?.type!=='streamlit:render')return
  const a=e.data.args
  $('#consent').hidden=!a?.hasCoach
  if(a?.id===seq&&pending)finish(a.result,a.error)
 })
 send('componentReady',{apiVersion:1});send('setFrameHeight',{height:900})
}
$('#theme').onclick=()=>{
 const dark=document.documentElement.classList.toggle('dark')
 $('#theme').setAttribute('aria-pressed',dark)
}
all('nav button').forEach(x=>x.onclick=()=>page(x.dataset.page))
q.oninput=()=>{
 if(boundQuestion!==null&&q.value!==boundQuestion){
  t.value=''
  boundQuestion=null
 }
 clear()
}
t.oninput=()=>{boundQuestion=null;clear()}
$('#reset').onclick=()=>modal.showModal()
$('#cancel').onclick=()=>modal.close()
$('#remove').onclick=()=>{
 modal.close();list.length=0;previous='';boundQuestion=null;q.value=t.value='';clear();historyList();$('#empty button').focus()
}
$('#download').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([list.map(r=>[r.q,resultLabel(r),r.next].join('\n')).join('\n\n')],{type:'text/plain'}))
 a.download='riwayat-nalarin.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
if(typeof db==='undefined'||typeof analyze!=='function'){
 $('#err').textContent='Model gagal dimuat. Muat ulang halaman untuk mencoba lagi.'
 $('#submit').textContent='Analisis tidak tersedia'
}else{
 all('.examples button').forEach((x,i)=>x.onclick=()=>fill(examples[i],topics[i]))
 levels.forEach((l,i)=>{
  button($('.switch'),'C'+(i+1),()=>selectCard(i),'').setAttribute('aria-label',l)
  const d=el($('#rows'),'details'),s=el(d,'summary')
  el(s,'b',l.slice(0,2));el(s,'strong',l.slice(3));el(s,'span',descriptions[i])
  const x=el(d,'div','','explain')
  el(x,'p',tasks[i])
  button(x,'Coba soal C'+(i+1),()=>fill(tasks[i],subjects[i]))
  d.ontoggle=()=>{if(d.open)window.moves?.enter(x)}
 })
 selectCard(3)
 $('#submit').textContent='Analisis pertanyaan';$('#submit').disabled=false
 $('form').onsubmit=e=>{
  e.preventDefault()
  if(pending)return
  clear();edited=false
  boundQuestion=q.value
  if(embedded){
   $('#submit').disabled=true;$('#submit').textContent='Menganalisis…'
   pending=setTimeout(()=>finish(null,'Sesi tidak merespons. Periksa koneksi lalu coba lagi.'),12000)
   send('setComponentValue',{dataType:'json',value:{q:q.value,topic:t.value,previous,id:++seq,online:$('#online').checked}})
   $('#online').checked=false
  }else{
   try{finish(analyze(q.value,t.value,previous))}catch(e){finish(null,e.message)}
  }
 }
}

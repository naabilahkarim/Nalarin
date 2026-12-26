const {model,rules,examples,descriptions,prompts}=db, levels=model.classes;
const policy=db.policy
const pattern=s=>new RegExp(s,'i')
function localTip(r){
 if(r.intent==='study')return r.guide
 if(r.context&&r.topic==='Natural Language Processing (NLP)')return policy.study.nlpContext
 const g=db.guidance
 if(r.calculation)return g.average
 if(!r.topic)return db.tips[r.i]
 const example={kelas:'pencatatan kehadiran di kelas',sekolah:'peminjaman buku di sekolah',kampus:'pengisian KRS di kampus'}[r.place]||'peminjaman buku di perpustakaan'
 const base=r.context?g.application:g.levels[r.i]
 const template=g.specific.find(([i,p])=>i===r.i&&pattern(p).test(r.topic))?.[2]||base
 const parts={t:r.topic,example,place:r.place?' di '+r.place:''}
 return template.replace(/\{(t|place|example)\}/g,(_,key)=>parts[key])
}
function hitungRataRata(q){
 const m=q.match(pattern(policy.numbers))
 if(!m||/\d|[-+]$/.test(q.slice(0,m.index).replace(/rata2/gi,'rerata')))return ''
 const values=m[1].match(/[0-9]+/g).map(Number)
 const sum=values.reduce((a,b)=>a+b,0)
 return 'Rata-rata = '+sum+' ÷ '+values.length+' = '+String(Math.round(sum*100/values.length)/100).replace('.',',')
}
function studyRequest(q,topic,previous){
 const cfg=policy.study
 let text=(q.toLowerCase().match(/[a-z0-9+#]+/g)||[]).map(w=>Object.hasOwn(cfg.typos,w)?cfg.typos[w]:w).join(' ')
 if(pattern(cfg.academic).test(text))return
 if(pattern(cfg.practiceRequest).test(text)){
  for(const [regex,name,guide,example] of cfg.topics){
   if(pattern('\\b'+regex.slice(1,-1)+'\\b').test(text))
    return {resource:'',q,intent:'study',i:null,raw:null,topic:name,clue:'',next:example,context:false,place:'',calculation:'',guide:'Untuk latihan, coba jawab pertanyaan berikut. '+guide}
  }
  throw Error(cfg.practiceTopic)
 }
 if(/\b(?:belajar|mempelajari|pelajari|pelajarin|kursus)\b/.test(text))text=text.replace(new RegExp(cfg.time,'gi'),' ').trim().replace(/\s+/g,' ')
 const where=pattern(cfg.where).test(text)&&/\b(?:belajar|mempelajari|kursus)\b/.test(text)
 if(!where||!/^(?:di mana|rekomendasi|tempat|sumber|kursus|situs|website|platform|channel)\b/.test(text))text=text.replace(pattern(cfg.intro),'')
 if(where){
  const subject=(text+' ').replace(pattern(cfg.prefix),'').trim().replace(pattern(cfg.tail),'').trim()
  text=subject?'belajar '+subject:'belajar'
 }
 for(const p of cfg.patterns){
  const m=text.match(pattern(p))
  if(!m)continue
  let candidate=(m.length>1?m[1]||'':text).replace(pattern(cfg.suffix),'')
  if(m.length===1&&!/\b(?:nlp|python|sql|basis data|machine learning)\b/.test(candidate))candidate=''
  candidate=(' '+candidate).replace(pattern(cfg.cleanup),'').trim()
  candidate=candidate.replace(new RegExp(cfg.examPrep,'gi'),'').trim()
  if(pattern(cfg.empty).test(candidate)||['materi itu','topik itu','yang tadi'].includes(candidate))candidate=''
  let explicit=topic.toLowerCase().replace(new RegExp(cfg.time,'gi'),' ').trim().replace(/\s+/g,' ')
  if(pattern(cfg.empty).test(explicit))explicit=''
  let t=explicit.slice(0,100)||candidate||(pattern(cfg.refer).test(q)?previous:'')
  if(!t||t.length>75||t.split(' ').length>8)throw Error(cfg.missing)
  let [guide,next]=cfg.default
  for(const [regex,name,tip,example] of cfg.topics){
   if(pattern(regex).test(t)){t=name;guide=tip;next=example;break}
  }
  let resource=''
  if(where){
   if(Object.hasOwn(cfg.sources,t)){[guide,resource]=cfg.sources[t]}
   else guide='Untuk '+t+', kamu lebih suka video, buku, atau latihan interaktif? Aku belum punya rujukan khusus untuk topik ini.'
  }
  return {resource,q,intent:'study',i:null,raw:null,topic:t,clue:'',next:next.replace('{t}',()=>t),guide:guide.replace('{t}',()=>t),context:Boolean(previous&&!candidate&&!topic.trim()),place:'',calculation:''}
 }
}
function analyze(q,topic='',previous=''){
 q=q.trim().replace(/\s+/g,' ');
 if(policy.study.topics.some(([regex])=>pattern(regex).test(q))){
  const answer=studyRequest('belajar '+q,'','')
  if(answer)return {...answer,q}
 }
 if(q.length>500||q.split(' ').length<2)throw Error('Tulis satu pertanyaan lengkap, maksimal 500 karakter.');
 const message=(q.toLowerCase().match(/[a-z0-9]+/g)||[]).join(' ')
 if(pattern(policy.exam).test(message)&&pattern(policy.askExam).test(message)&&!pattern(policy.practice).test(message))throw Error(policy.noExam)
 for(const [p,msg] of policy.reject)if(pattern(p).test(q)){
  if(p===policy.reject[0][0]&&/^rekomendasi(?:kan|in)? (?:(?:materi|tempat|situs|website|platform|sumber|channel) )?belajar\b/i.test(q))continue
  throw Error(msg)
 }
 const study=studyRequest(q,topic,previous)
 if(study)return study
 const scope=policy.scope
 if(!pattern(scope.task).test(message)&&!pattern(policy.context).test(q)){
  if(pattern(scope.advice).test(message))throw Error(scope.outside)
  if(pattern(scope.casual).test(message)&&!policy.extra.some(([,expr])=>pattern(expr).test(message)))throw Error(scope.clarify)
 }
 let words=q.toLowerCase().match(/[\p{L}\p{N}_]{2,}/gu)||[], counts=new Map();
 for(let k of [...words,...words.slice(1).map((w,i)=>words[i]+' '+w),...words.slice(0,model.prefix||0).map(w=>'@'+w)])if(Object.hasOwn(model.terms,k))counts.set(k,(counts.get(k)||0)+1);
 let v=model.bias.map(()=>0),s=0;
 for(let [k,n] of counts){let a=model.terms[k],w=a[0]*(1+Math.log(n));s+=w*w;v=v.map((x,i)=>x+w*a[i+1])}
 v=v.map((x,i)=>x/(Math.sqrt(s)||1)+model.bias[i]);
 let raw=v.indexOf(Math.max(...v)),i=raw,clue='';
 for(let [j,r] of rules.entries()){let m=q.match(new RegExp('^(?:'+r+')\\b','i'));if(m){i=j;clue=m[0];break}}
 let at=0
 const follow=q.match(pattern(policy.context))
 const context=Boolean(follow),place=follow?.[1]?.toLowerCase()||''
 if(context){i=2;clue=q}
 else if(!clue)for(const [j,p] of policy.extra){
  const m=q.match(pattern(p))
  if(m){i=j;clue=m[0];at=m.index;break}
 }
 if(!clue&&(!counts.size||(q.split(' ').length<4&&!/\b(apa|bagaimana|mengapa|kenapa|mana|siapa|kapan|berapa|apakah|buktikan|pilih|buat|tunjukkan|tentukan|hitung|uraikan|jelaskan|sebutkan|bandingkan|rancang|analisis|evaluasi)\b/i.test(q))))throw Error('Belum terbaca sebagai soal. Coba awali dengan “Jelaskan” atau “Bandingkan”.');
 const avg=i===2&&pattern(policy.avg).test(q)
 const rest=q.slice(at+clue.length).replace(/^[ .?!,:]+|[ .?!,:]+$/g,'')
 let t=topic.trim().slice(0,100)
 if(context){
  t=t||previous
  if(!t)throw Error(policy.noContext)
 }else if(!t&&avg)t='rata-rata'
 else if(!t&&clue){
  t=rest.replace(pattern(policy.strip),'').replace(/^[ .?!,:]+|[ .?!,:]+$/g,'')
  if(t.length>75||t.split(' ').length>9||pattern(policy.badTopic).test(t))t=''
 }
 if(clue&&!context&&!t&&!rest&&!at)throw Error('Tambahkan topik setelah kata perintah.')
 let template=t?prompts[i]:policy.generic[i]
 if(context)template='Analisis kendala yang bisa muncul saat menerapkan {t}'+(place?' di '+place:'')+'. Apa penyebabnya?'
 else if(avg)template=policy.avgNext
 else if(i===3&&/\b(dan|dengan|versus|vs)\b/i.test(t))template=policy.compare
 return {q,raw,i,clue,topic:t,next:template.replace('{t}',()=>t),context,place,calculation:avg?hitungRataRata(q):''}
}

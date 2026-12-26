"""Pemilihan fitur dan regularisasi Linear SVM berdasarkan data validasi."""
import re,json
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score,f1_score

def fitur(teks):
    kata=re.findall(r'\b\w\w+\b',teks.lower())
    return kata+[' '.join(p) for p in zip(kata,kata[1:])]+['@'+w for w in kata[:3]]

def pilih(latih,validasi):
    hasil=[]
    for awal in [False,True]:
      for idf in [True,False]:
        for minimum in [1,2,4,8]:
            opsi={'analyzer':fitur} if awal else {'ngram_range':(1,2)}
            tf=TfidfVectorizer(**opsi,use_idf=idf,min_df=minimum,sublinear_tf=True)
            X=tf.fit_transform(latih.soal_id)
            V=tf.transform(validasi.soal_id)
            for C in [0.05,0.1,0.2,0.5,1]:
                m=LinearSVC(C=C,class_weight='balanced',random_state=42,max_iter=10000,dual='auto').fit(X,latih.level)
                pred=m.predict(V)
                hasil.append(dict(idf=idf,awal=awal,min_df=minimum,C=C,fitur=X.shape[1],
                    latih=m.score(X,latih.level),validasi=accuracy_score(validasi.level,pred),
                    F1=f1_score(validasi.level,pred,average='macro'),tf=tf,model=m))
    tabel=pd.DataFrame(hasil)
    tabel['selisih']=tabel.latih-tabel.validasi
    return tabel

def data():
    df=pd.read_csv('Nalarin_DASQBT_ID.csv')
    d=df[df.status=='dipakai']
    assert d.groupby('grup').split.nunique().max()==1
    return [d[d.split==s] for s in ['train','validation','test']]


from sklearn.model_selection import StratifiedGroupKFold
def banding(latih,val):
    t=pilih(latih,val)
    cv=StratifiedGroupKFold(5,shuffle=True,random_state=42)
    # Delapan kandidat teratas pada validasi dengan selisih <= 31 poin
    pilih_idx=t[t.selisih<=.31].sort_values('F1',ascending=False).head(8).index.tolist()
    awal=t[t.idf & ~t.awal & (t.min_df==1) & (t.C==1)].index[0]
    ringkas=t[t.selisih<=0.25].F1.idxmax()
    unggul=t.F1.idxmax()
    idx=list(dict.fromkeys([awal,ringkas,unggul]+pilih_idx))
    p=t.loc[idx].copy()
    for k,(a,b) in enumerate(cv.split(latih,latih.level,latih.grup),1):
        x,y=latih.iloc[a],latih.iloc[b]
        for j,row in p.iterrows():
            from sklearn.base import clone
            tf,m=clone(row.tf),clone(row.model)
            m.fit(tf.fit_transform(x.soal_id),x.level)
            pred=m.predict(tf.transform(y.soal_id))
            p.loc[j,'cv'+str(k)]=f1_score(y.level,pred,average='macro')
    p['rata']=p.filter(regex='^cv').mean(axis=1)
    return p.sort_values('rata',ascending=False)


def bobot(row):
    tf,m=row.tf,row.model
    idf=tf.idf_ if row.idf else [1.0]*len(tf.vocabulary_)
    return dict(prefix=3 if row.awal else 0,bias=m.intercept_.tolist(),classes=m.classes_.tolist(),
                terms={k:[round(float(idf[j]),8),*m.coef_[:,j].round(8).tolist()] for k,j in tf.vocabulary_.items()})

def pembanding(p):
    awal=p[p.idf & ~p.awal & (p.min_df==1) & (p.C==1)].iloc[0]
    ringkas=p[(p.selisih<=0.25)].sort_values('F1',ascending=False).iloc[0]
    return [('Awal',awal),('Ringkas',ringkas),('Kandidat CV',p.iloc[0])]

def evaluasi(p,test):
    import engine
    asli=engine.model
    hasil=[]
    try:
        for nama,row in pembanding(p):
            engine.model=bobot(row)
            pred=row.model.predict(row.tf.transform(test.soal_id))
            akhir=[]
            for q,y in zip(test.soal_id,pred):
                scores,_=engine.scores(q)
                assert engine.levels[scores.index(max(scores))]==y
                try:
                    i=engine.analyze(q)['i']
                    akhir.append(engine.levels[i] if i is not None else 'Klarifikasi')
                except ValueError:akhir.append('Klarifikasi')
            for jenis,y in [('SVM',pred),('Agen',akhir)]:
                hasil.append([nama,jenis,int((test.level==y).sum()),accuracy_score(test.level,y),
                              f1_score(test.level,y,labels=engine.levels,average='macro')])
    finally:
        engine.model=asli
    return pd.DataFrame(hasil,columns=['Konfigurasi','Tahap','Benar','Akurasi','Macro F1'])

if __name__=='__main__':
    latih,val,test=data()
    p=banding(latih,val)
    print(evaluasi(p,test).round(4).to_string(index=False))

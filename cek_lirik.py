"""Cek file lirik: python cek_lirik.py  (cuma cetak jumlah kata & waktu, bukan isinya)"""
import re,os,sys
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1] if len(sys.argv)>1 else H+'/lirik.lrc'
W=[(float(a),float(z)) for _,a,z in re.findall(r'[<|]([^<|>:\n]+):([\d.]+):([\d.]+)',open(p,encoding='utf8').read())]
print('total kata terbaca:',len(W),'| waktu mundur:',sum(z<a for a,z in W),'| urutan acak:',sum(b[0]<a[0] for a,b in zip(W,W[1:])))
for n,a,z in [('pelukan',49.8,57.5),('gedung',58,63),('rooftop+telepon',63.7,68.3),('billboard+taksi',68.4,74),('dalam taksi',76.9,85.5),('terowongan',87.4,93),('ending',93.2,98)]:
    s=[x for x,_ in W if a<=x<z]
    print(f'{n:16} {len(s):3} kata', f'| video {s[0]-49.5:.2f}-{s[-1]-49.5:.2f} dtk' if s else '| KOSONG')

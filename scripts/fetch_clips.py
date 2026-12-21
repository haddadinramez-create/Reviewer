import sys, requests, remotezip, os, shutil
SHARE=sys.argv[3] if len(sys.argv)>3 else "https://stuxidianeducn-my.sharepoint.com/:u:/g/personal/pengwu_stu_xidian_edu_cn/EdewYQSko-BHpew03RBfGLQBIAOUdF7jt1rC71rK5iBGag?download=1"
want=dict(l.split(None,1) for l in open(sys.argv[1]).read().strip().splitlines())
out=sys.argv[2]
s=requests.Session(); r=s.get(SHARE,headers={"Range":"bytes=0-0"},allow_redirects=True); url=r.url
z=remotezip.RemoteZip(url,session=s)
names=z.namelist()
print(len(names),"entries")
missing=[]
for cid,fn in want.items():
    fn=fn.strip(); hits=[n for n in names if os.path.basename(n)==fn]
    if len(hits)!=1: missing.append((cid,fn,len(hits))); continue
    with z.open(hits[0]) as src, open(os.path.join(out,fn),"wb") as dst: shutil.copyfileobj(src,dst,1<<20)
    print(cid,"ok",hits[0],os.path.getsize(os.path.join(out,fn)))
print("MISSING",missing)

import sys, os, json, re, subprocess, whisper
want=[l.split(None,1) for l in open(sys.argv[1]).read().strip().splitlines()]
clips, packs = sys.argv[2], sys.argv[3]
model=whisper.load_model("small")
for cid,fn in want:
    fn=fn.strip(); src=os.path.join(clips,fn); d=os.path.join(packs,cid); fd=os.path.join(d,"frames")
    os.makedirs(fd,exist_ok=True)
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
    idx=[]; t=0.0
    while t < dur:
        name=f"frame_{t:07.2f}s.jpg"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",src,"-frames:v","1","-q:v","3",os.path.join(fd,name)],check=True)
        if os.path.exists(os.path.join(fd,name)): idx.append({"clip_id":cid,"t":round(t,2),"file":"frames/"+name})
        t+=2.0
    with open(os.path.join(d,"frames.jsonl"),"w") as f:
        for r in idx: f.write(json.dumps(r)+"\n")
    res=model.transcribe(src,fp16=False,condition_on_previous_text=False,temperature=0)
    segs=[]; last=0.0
    for s in res["segments"]:
        txt=s["text"].strip()
        if not txt or s.get("no_speech_prob",0)>0.6 or s.get("compression_ratio",0)>2.4 or s.get("avg_logprob",0)<-1.0 or not any(ch.isalpha() and ord(ch)<0x2B0 or ord(ch)>0x3000 for ch in txt): continue
        st=max(round(s["start"],2),last); en=min(round(s["end"],2),round(dur,2))
        if en<=st: continue
        segs.append({"clip_id":cid,"start":st,"end":en,"text":txt}); last=en
    with open(os.path.join(d,"transcript.jsonl"),"w") as f:
        for r in segs: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    m=re.search(r"#(\d\d)-(\d\d)-(\d\d)_(\d\d)-(\d\d)-(\d\d)_label",fn); g=[int(x) for x in m.groups()] if m else None
    off=float(g[0]*3600+g[1]*60+g[2]) if g else None; cut_end=float(g[3]*3600+g[4]*60+g[5]) if g else None
    json.dump({"clip_id":cid,"source_file":fn,"duration_s":round(dur,2),"time_origin":"start of source_file","source_offset_s":off,"source_cut_end_s":cut_end,"frame_interval_s":2,"language":res.get("language"),"frames":len(idx),"segments":len(segs)},open(os.path.join(d,"pack.json"),"w"),indent=2); open(os.path.join(d,"pack.json"),"a").write("\n")
    print(cid,len(idx),len(segs),res.get("language"),flush=True)

def edit(path,pairs):
    s=open(path,encoding='utf8').read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: raise SystemExit(f'{path}: found {n} times: {a[:70]!r}')
        s=s.replace(a,b)
    open(path,'w',encoding='utf8').write(s); print('ok',path,len(pairs))

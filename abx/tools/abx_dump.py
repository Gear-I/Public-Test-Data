# Debug helper: print the token stream of an ABX file (names, types, values; values cut short).
# Usage: python tools/abx_dump.py FILE
import struct, sys
from pathlib import Path
TY = {1:"NULL",2:"STRING",3:"INTERNED",4:"HEX",5:"B64",6:"INT",7:"INTHEX",8:"LONG",9:"LONGHEX",10:"FLOAT",11:"DOUBLE",12:"TRUE",13:"FALSE"}
FIX = {6:4,7:4,8:8,9:8,10:4,11:8,1:0,12:0,13:0}
def dump(data):
    pos=4; it=[]; depth=0; out=[]
    def u16():
        nonlocal pos; v=struct.unpack_from(">H",data,pos)[0]; pos+=2; return v
    def s():
        nonlocal pos; n=u16(); v=data[pos:pos+n].decode("utf-8","replace"); pos+=n; return v
    def i():
        x=u16()
        if x==0xFFFF: v=s(); it.append(v); return v
        return it[x]
    while pos<len(data):
        b=data[pos]; pos+=1; t, ty = b&15, b>>4
        if t in (0,1): out.append((depth,"DOC" if t==0 else "ENDDOC","")); continue
        if t==2: out.append((depth,"<",i())); depth+=1; continue
        if t==3: depth-=1; out.append((depth,">",i())); continue
        if t==15:
            n=i()
            if ty==3: v=i()
            elif ty in (2,4,5): v=s() if ty==2 else data[pos+2:pos+2+struct.unpack_from(">H",data,pos)[0]].hex()[:16]; 
            if ty in (4,5): pos+=2+struct.unpack_from(">H",data,pos)[0]
            elif ty in FIX: v=data[pos:pos+FIX[ty]].hex(); pos+=FIX[ty]
            out.append((depth,"@",f"{n}:{TY[ty]}={v!r}"[:80])); continue
        v = s() if ty==2 else ""; out.append((depth,f"T{t}",v[:40]))
    return out
for d,k,v in dump(Path(sys.argv[1]).read_bytes()): print("  "*d+k, v)

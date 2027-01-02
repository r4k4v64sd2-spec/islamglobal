"""Generate local review PNG icons; Python standard library only."""
from pathlib import Path
import struct,zlib
ROOT=Path(__file__).resolve().parents[1]/"review"/"pwa"
PATTERN=["1110111","0100100","0100100","0100101","1110111"]
def chunk(t,b):
    return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b)&0xffffffff)
def icon(n):
    scale=n//12; w=7*scale; h=5*scale; ox=(n-w)//2; oy=(n-h)//2
    rows=[]
    for y in range(n):
        row=bytearray()
        for x in range(n):
            a,b=(x-ox)//scale,(y-oy)//scale
            row.extend((255,255,255) if 0<=a<7 and 0<=b<5 and PATTERN[b][a]=="1" else (20,92,64))
        rows.append(b"\0"+row)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",n,n,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows),9))+chunk(b"IEND",b"")
if __name__=="__main__":
    for n in (192,512):
        data=icon(n); assert struct.unpack(">II",data[16:24])==(n,n)
        (ROOT/f"icon-{n}.png").write_bytes(data)

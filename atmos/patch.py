"""Keep the two compressed tile payloads intact. Renumber them in a smaller grid."""
import struct
def subset(file):
 b=file.read_bytes()
 # The optional JPEG2000 tile-length table still points to omitted tiles.
 i=b.find(b'\xff\x55',0,b.index(b'\xff\x90'))
 if i>=0:
  length=struct.unpack_from('>H',b,i+2)[0]
  assert b[i+2+length:i+4+length]==b'\xff\x90'
  b=b[:i]+b[i+2+length:]
 return b

def rewrite(file):
 b=bytearray(subset(file))
 x=b.index(b'\xff\x90')
 y=x+struct.unpack_from('>I',b,x+6)[0]
 assert b[y:y+2]==b'\xff\x90'
 assert struct.unpack_from('>H',b,x+4)[0]==28 and struct.unpack_from('>H',b,y+4)[0]==29
 assert struct.unpack_from('>IIIIII',b,8)==(10980,10980,0,0,1024,1024)
 struct.pack_into('>II',b,8,2048,1024)
 struct.pack_into('>H',b,x+4,0)
 struct.pack_into('>H',b,y+4,1)
 return bytes(b)

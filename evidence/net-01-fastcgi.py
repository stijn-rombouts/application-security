import socket,struct
def rec(t,d): return struct.pack('>BBHHBB',1,t,1,len(d),0,0)+d
def nv(k,v): return b''.join(bytes([len(x)]) if len(x)<128 else struct.pack('>I',len(x)|0x80000000) for x in (k,v))+k+v
p={'SCRIPT_FILENAME':'/usr/share/nginx/html/public/index.php','SCRIPT_NAME':'/index.php','REQUEST_URI':'/up','REQUEST_METHOD':'GET','SERVER_NAME':'x','SERVER_PORT':'80','SERVER_PROTOCOL':'HTTP/1.1'}
s=socket.create_connection(('127.0.0.1',9000),5)
s.sendall(rec(1,struct.pack('>HB5x',1,0))+rec(4,b''.join(nv(k.encode(),v.encode()) for k,v in p.items()))+rec(4,b'')+rec(5,b''))
out=b''
while (d:=s.recv(65536)): out+=d
print('FastCGI reply received directly from PHP-FPM, bypassing nginx:', len(out),'bytes;', out[8:200].split(b'\r\n')[:3])

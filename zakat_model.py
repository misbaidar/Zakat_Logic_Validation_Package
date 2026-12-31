"""Gate-level model of the zakat obligation check.
Extracted verbatim from simulasi_zakat.html (constant PY). Do not edit by hand;
run extract_model.py to regenerate."""
import json
def zakat(A,D,N,haul,m):
    A,D,N=int(A),int(D),int(N); cnt=[0]
    def g(f,*i):
        cnt[0]+=1; return (f(*[x[0] for x in i]),1+max(x[1] for x in i))
    NOT=lambda a:g(lambda x:1-x,a); XOR=lambda a,b:g(lambda x,y:x^y,a,b)
    XNOR=lambda a,b:g(lambda x,y:1-(x^y),a,b)
    AND=lambda *a:g(lambda *x:int(all(x)),*a); OR=lambda *a:g(lambda *x:int(any(x)),*a)
    bit=lambda v,i:((v>>i)&1,0)
    c=(1,0); W=[]
    for i in range(m):
        a=bit(A,i); b=NOT(bit(D,i)); x=XOR(a,b)
        W.append(XOR(x,c)); c=OR(AND(a,b),AND(c,x))
    e=[XNOR(W[j],bit(N,j)) for j in range(m)]
    gr=[AND(W[j],NOT(bit(N,j))) for j in range(m)]
    s=m//4; EQ=[]; GT=[]
    for k in range(s):
        b=[4*k+3,4*k+2,4*k+1,4*k]
        EQ.append(AND(*[e[j] for j in b]))
        GT.append(OR(gr[b[0]],AND(e[b[0]],gr[b[1]]),AND(e[b[0]],e[b[1]],gr[b[2]]),AND(e[b[0]],e[b[1]],e[b[2]],gr[b[3]])))
    t=[GT[s-1]]+[AND(*[EQ[j] for j in range(s-1,k,-1)],GT[k]) for k in range(s-2,-1,-1)]+[AND(*EQ)]
    G=OR(*t); out=AND(c,G,(haul,0))
    W_=sum(w[0]<<i for i,w in enumerate(W))
    return json.dumps(dict(W=str(W_),cout=c[0],G=G[0],wajib=out[0],gates=cnt[0],d_cout=c[1],d_g=G[1],d_wajib=out[1],slices=[[EQ[k][0],GT[k][0]] for k in range(s)],plain=int(A>=D and A-D>=N and haul==1)))

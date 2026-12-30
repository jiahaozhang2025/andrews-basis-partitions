# Compare independently computed B (n<=1e4) and p3 (n<=5000) with the OEIS b-files on disk.
N=10000
B=[0]*(N+1); P=[0]*(N+1); P[0]=1; d=0
while d*d<=N:
    if d>0:
        for i in range(d,N+1): P[i]+=P[i-d]
        for i in range(N,d-1,-1): P[i]+=P[i-d]
    for i in range(N+1-d*d): B[i+d*d]+=P[i]
    d+=1
M=5000; p3=[0]*(M+1); p3[0]=1
for k in range(1,M+1):
    if k%3:
        for i in range(k,M+1): p3[i]+=p3[i-k]
def rd(f):
    D={}
    for line in open(f):
        if line.strip() and not line.startswith('#'):
            a,b=line.split()[:2]; D[int(a)]=int(b)
    return D
bB=rd('../../data/oeis/b066447.txt'); bp=rd('../../data/oeis/b000726.txt'); bd=rd('../../data/oeis/b350636.txt')
print("B vs b066447 mismatches:", sum(1 for n in range(N+1) if bB.get(n)!=B[n]))
print("p3 vs b000726 mismatches:", sum(1 for n in range(M+1) if bp.get(n)!=p3[n]))
print("b350636 - (b000726-b066447) mismatches n<=5000:", sum(1 for n in range(M+1) if bd.get(n)!=p3[n]-B[n]))

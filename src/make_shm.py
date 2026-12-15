#!/usr/bin/env python3
"""Derive a row program with a shared store from the published scalar.cpp.

    python3 src/make_shm.py build/scalar.cpp build/scalar_shared.cpp

The input is scalar.cpp of LimLi0930/posets-and-topologies-21 at commit
c63d5524fa11747b159c3024415f9ebb3d6d209e.  Only the stores of solved problems
change:
  * all four stores live in one block that can be a file mapped MAP_SHARED
    (environment variable P22_SHM), so that all processes started with the
    same file share what they have solved;
  * every stored entry is made self-checking: its key word is stored XOR a hash
    of its value words.  A reader that catches an entry half-written by another
    process recomputes a key that does not match and treats the slot as empty.
The recurrence, the keys and the counting arithmetic are untouched.  The script
stops if any of its fourteen replacements does not apply exactly once.
"""
import sys
src = open(sys.argv[1]).read()
n_edits = 0

def rep(old, new, count=1):
    global src, n_edits
    assert src.count(old) == count, (src.count(old), old)
    src = src.replace(old, new)
    n_edits += 1

rep('#include<bits/stdc++.h>\n',
    '#include<bits/stdc++.h>\n#include <sys/mman.h>\n#include <fcntl.h>\n#include <unistd.h>\n')
rep('Tiny front[1<<FBITS];\n', 'Tiny *front;\n')
rep('static_assert(FBITS>=21&&FBITS<=23);', 'static_assert(FBITS>=21&&FBITS<=33);')
rep('''void init_cache(int){
    small=(Tiny*)calloc(1UL<<SBITS,sizeof(Tiny));
    medium=(Mid*)calloc(1UL<<MBITS,sizeof(Mid));
    large=(Big*)calloc(1UL<<BBITS,sizeof(Big));
}''',
'''// Hashes of the value words; stored keys are XORed with them (see file header).
static inline u64 vh(u64 v){return mix(v+0x9e3779b97f4a7c15ULL);}
static inline u64 vh2(u64 v){return mix(v^0xc2b2ae3d27d4eb4fULL)+0x165667b19e3779f9ULL;}
static inline u64 bighash(const Big&e){
    u64 h=0x27d4eb2f165667c5ULL;
    for(int j=1;j<7;j++)h=mix(h^e.key[j])+j;
    h=mix(h^e.value.a)+7;h=mix(h^e.value.b)+8;h=mix(h^e.value.c)+9;
    return h;
}
void init_cache(int){
    size_t nf=size_t(1)<<FBITS,ns=size_t(1)<<SBITS,nm=size_t(1)<<MBITS,nb=size_t(1)<<BBITS;
    size_t total=nf*sizeof(Tiny)+ns*sizeof(Tiny)+nm*sizeof(Mid)+nb*sizeof(Big);
    char *base;
    const char *path=getenv("P22_SHM");
    if(path&&*path){
        int fd=open(path,O_RDWR|O_CREAT,0600);
        if(fd<0||ftruncate(fd,(off_t)total)!=0){perror("P22_SHM");exit(3);}
        base=(char*)mmap(nullptr,total,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
        close(fd);
    }else{
        base=(char*)mmap(nullptr,total,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    }
    if(base==(char*)MAP_FAILED){perror("mmap");exit(3);}
    front=(Tiny*)base;base+=nf*sizeof(Tiny);
    small=(Tiny*)base;base+=ns*sizeof(Tiny);
    medium=(Mid*)base;base+=nm*sizeof(Mid);
    large=(Big*)base;
}''')

# first-level table: read
rep('''        if(fslot&&fslot->value&&fslot->key==fkey){fronts[n]++;return fslot->value;}''',
    '''        if(fslot){u64 fv=fslot->value,fk=fslot->key;if(fv&&(fk^vh(fv))==fkey){fronts[n]++;return Count(fv);}}''')
rep('''            if(fslot2&&fslot2->value&&fslot2->key==fkey2){fronts[n]++;return put(fslot2->value);}''',
    '''            if(fslot2){u64 fv=fslot2->value,fk=fslot2->key;if(fv&&(fk^vh(fv))==fkey2){fronts[n]++;return put(Count(fv));}}''')
# first-level table: write
rep('''            if(fslot2)*fslot2={fkey2,u64(v)};''',
    '''            if(fslot2){u64 fv=u64(v);*fslot2={fkey2^vh(fv),fv};}''')
rep('''            if(fslot)*fslot={fkey,u64(v)};''',
    '''            if(fslot){u64 fv=u64(v);*fslot={fkey^vh(fv),fv};}''')

# second-level table for n<=12: read
rep('''                    if(s[j].key==key[0]){cached=s[j].value;if(j)swap(s[j],s[j-1]);break;}
                    if(!s[j].key)break;''',
    '''                    u64 sv=s[j].value,sk=s[j].key;
                    if(!(sv|sk))break;
                    if(sv&&(sk^vh(sv))==key[0]){cached=sv;if(j){Tiny t=s[j-1];s[j-1]=Tiny{sk,sv};s[j]=t;}break;}''')
# second-level table for 13..15: read
rep('''                    if(m[j].a==key[0] && (m[j].b&mask40)==key[1]){
                        cached=U(m[j].v)|(U(m[j].b>>40)<<64);if(j)swap(m[j],m[j-1]);break;
                    }
                    if(!m[j].a)break;''',
    '''                    u64 ma=m[j].a,mb=m[j].b,mv=m[j].v;
                    if(!(ma|mb|mv))break;
                    if((ma^vh(mv)^vh2(mb))==key[0] && (mb&mask40)==key[1]){
                        cached=U(mv)|(U(mb>>40)<<64);if(j){Mid t=m[j-1];m[j-1]=Mid{ma,mb,mv};m[j]=t;}break;
                    }''')
# large table: read
rep('''            if(!memcmp(key,b->key,sizeof(key)))cached=b->value;''',
    '''            {Big e=*b;if((e.key[0]^bighash(e))==key[0]&&!memcmp(key+1,e.key+1,6*sizeof(u64)))cached=e.value;}''')
# writes
rep('''            *s={key[0],u64(value)};''',
    '''            {u64 sv=u64(value);*s={key[0]^vh(sv),sv};}''')
rep('''            *m={key[0],key[1]|(value.b<<40),u64(value)};''',
    '''            {u64 mb=key[1]|(value.b<<40),mv=u64(value);*m={key[0]^vh(mv)^vh2(mb),mb,mv};}''')
rep('''        else{memcpy(b->key,key,sizeof(key));b->value=value;}''',
    '''        else{Big e;memcpy(e.key,key,sizeof(key));e.value=value;e.key[0]^=bighash(e);*b=e;}''')
open(sys.argv[2], 'w').write(src)
print('edits applied:', n_edits)

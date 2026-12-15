// Rows of the table of classes, whole or restricted to a range of decisions at
// the first deleted point, and arbitrary problems given by their optional
// comparisons (--residual).  The recurrence and the stores of solved problems
// come from scalar.cpp of LimLi0930/posets-and-topologies-21, commit
// c63d5524fa11747b159c3024415f9ebb3d6d209e, which scripts/build_solver.sh
// downloads into build/.  That file is not part of this repository.
//
// Input, one problem per line:   family c z0 z1 z2 z3 z4 z5 first stop
// family 0 is the table of this paper.  "first stop" = "0 0" asks for the number
// of decisions at the first deleted point; "0 total" evaluates the whole row.
#define main original_scalar_main
#include "scalar.cpp"
#undef main

struct PairWheel {
    int family, count, pivot_group=0, pivot=0;
    int sizes[7]{}, start[7]{}, capacity[7]{};
    bool incoming[7]{}, outgoing[7]{};
    mask group[7]{}, into=0, away=0;
    Graph parent{};
    u64 first,stop,total=1;
    u64 suffix[8]{};
    Count result;
    PairWheel(int kind) : family(kind), count(kind ? 6 : 7) {}

    void initialize() {
        // Consecutive, topologically arranged classes are required by the fast cache.
        constexpr int order[2][7]={{0,1,3,5,2,4,6},{0,1,2,3,4,5,6}};
        constexpr int color[6][2]={{-1,-1},{0,-1},{0,0},{1,-1},{1,0},{1,1}};
        int at=0;
        for(int t=0;t<count;t++) {
            int j=order[family][t];
            start[j]=at;
            group[j]=((1u<<sizes[j])-1)<<at;
            at+=sizes[j];
        }
        parent.in=(1u<<at)-1;
        int best=1000;
        for(int j=0;j<count;j++) {
            mask allowed=group[j];
            for(int k=0;k<count;k++) {
                if(k==j) continue;
                bool optional;
                if(family==0) {
                    optional=j==0 || (k!=0 && j%2==1 &&
                                      (k==1+j%6 || k==1+(j+4)%6));
                } else {
                    int a=color[k][0]-color[j][0], b=color[k][1]-color[j][1];
                    optional=a>=0 && a<=1 && b>=0 && b<=1;
                }
                if(optional) allowed|=group[k];
            }
            each(i,group[j]) parent.g[i]=allowed^(1u<<i);
        }
        if(!at) return;
        for(int j=0;j<count;j++) if(sizes[j]) {
            int i=start[j];
            mask inmask=0;
            each(h,parent.in) if(parent.g[h] & (1u<<i)) inmask|=1u<<h;
            mask outmask=parent.g[i];
            int cost=5*pc(inmask^outmask)+8*pc(inmask&outmask);
            if(cost<best) {
                best=cost; pivot_group=j; pivot=i; into=inmask; away=outmask;
            }
        }
        suffix[count]=1;
        for(int j=count-1;j>=0;j--) {
            capacity[j]=sizes[j]-(j==pivot_group);
            incoming[j]=(group[j]&into)!=0;
            outgoing[j]=(group[j]&away)!=0;
            u64 n=capacity[j], ways=1;
            if(incoming[j] && outgoing[j]) ways=(n+1)*(n+2)/2;
            else if(incoming[j] || outgoing[j]) ways=n+1;
            suffix[j]=ways*suffix[j+1];
        }
        total=suffix[0];
    }

    void visit(int j, mask down, mask up, u64 mult, u64 offset) {
        if(j==count) {
            Graph child{parent.g,parent.in^(1u<<pivot)};
            each(i,up) child.g[i]&=~(away^up);
            each(i,down) child.g[i]&=~up;
            each(i,into^down) child.g[i]&=~down;
            result+=child.solve()*mult;
            return;
        }
        int n=capacity[j], base=start[j]+(j==pivot_group);
        for(int lo=0;lo<=(incoming[j]?n:0);lo++)
            for(int hi=0;hi<=(outgoing[j]?n-lo:0);hi++) {
                if(offset>=stop) return;
                if(offset+suffix[j+1]>first) {
                    mask d=((1u<<lo)-1)<<base;
                    mask u=((1u<<hi)-1)<<(base+n-hi);
                    visit(j+1,down|d,up|u,mult*fac[n][lo]*fac[n-lo][hi],offset);
                }
                offset+=suffix[j+1];
            }
    }
};

int main(int argc,char** argv) {
    for(int i=0;i<=20;i++) for(const char* s=decimal[i];*s;s++) {
        precomputed[i]=precomputed[i]*10;
        precomputed[i]+=Count(*s-'0');
    }
    for(int n=0;n<=22;n++) for(int j=0;j<=n;j++)
        fac[n][j]=j==0 || j==n ? 1 : fac[n-1][j-1]+fac[n-1][j];
    init_cache(20);
    if(argc==2 && string(argv[1])=="--residual") {
        int n;
        while(cin>>n) {
            if(n<0 || n>21) return 2;
            Graph q{};
            q.in=(1u<<n)-1;
            for(int i=0;i<n;i++)
                if(!(cin>>q.g[i]) || (q.g[i]&~q.in) || (q.g[i]&(1u<<i))) return 2;
            cout<<q.solve().text()<<endl;
        }
        return 0;
    }
    if(argc!=1) return 2;
    int family;
    while(cin>>family) {
        if(family!=0 && family!=1) return 2;
        PairWheel q(family);
        for(int j=0;j<q.count;j++) if(!(cin>>q.sizes[j]) || q.sizes[j]<0 || q.sizes[j]>19) return 2;
        if(accumulate(q.sizes,q.sizes+q.count,0)>19 || !(cin>>q.first>>q.stop)) return 2;
        q.initialize();
        if(q.stop==0 && q.first==0) {
            cout<<q.total<<endl;
            continue;
        }
        q.stop=min(q.stop,q.total);
        if(q.first>=q.stop) return 2;
        if(q.first==0 && q.stop==q.total) q.result=q.parent.solve();
        else q.visit(0,0,0,1,0);
        cout<<family;
        for(int j=0;j<q.count;j++) cout<<" "<<q.sizes[j];
        cout<<" "<<q.first<<" "<<q.stop<<" "<<q.total<<" "<<q.result.text()<<endl;
    }
}

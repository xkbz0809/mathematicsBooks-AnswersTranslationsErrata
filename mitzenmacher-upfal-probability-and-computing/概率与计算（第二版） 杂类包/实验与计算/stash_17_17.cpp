// Exercise 17.17. C++17 + optional OpenMP. Output is ordered by trial number.
// Usage: ./stash [trials=100000] [first_trial=0] [cap=200] > stash_17_17.csv
// Two independent uniform choices, WITH replacement. A full bin stores the
// other endpoint of its resident edge. An unresolved displaced edge is stashed.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <charconv>
#include <climits>
#include <cstring>
#include <system_error>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int N=1<<20, M=514000, mask=N-1;
constexpr uint64_t base=17170000000ULL;

struct Stat {
    int stash=0, longest=0, excess=-1, loops=0;
    long long moves=0;
};
uint64_t edgecode(int a,int b) {
    return (uint64_t(min(a,b))<<20) | uint64_t(max(a,b));
}
struct DSU {
    vector<int> p;
    vector<int> surplus;
    DSU():p(N,-1),surplus(N,-1){}
    int root(int u){return p[u]<0?u:p[u]=root(p[u]);}
    void add(int u,int v) {
        u=root(u);v=root(v);
        if(u!=v) {
            if(p[u]>p[v])swap(u,v);
            p[u]+=p[v];p[v]=u;
            surplus[u]+=surplus[v];
        }
        ++surplus[u];
    }
    int total() const {
        int s=0;
        for(int u=0;u<N;++u)if(p[u]<0)s+=max(0,surplus[u]);
        return s;
    }
};
Stat run(int id,int cap,vector<int>& other){
    fill(other.begin(),other.end(),-1);
    mt19937_64 rng(base+id);
    vector<uint64_t> stashed;
    Stat res;
    for(int e=0;e<M;++e) {
        uint64_t r=rng();
        int a=r&mask,b=(r>>20)&mask;
        res.loops+=int(a==b);
        if(other[a]==-1) {other[a]=b;continue;}
        if(other[b]==-1) {other[b]=a;continue;}
        int moves=0;
        while(other[a]!=-1 && moves<cap){
            int c=other[a];
            other[a]=b;
            b=a;
            a=c;
            ++moves;
        }
        if(other[a]==-1)other[a]=b;
        else stashed.push_back(edgecode(a,b));
        res.moves+=moves;
        res.longest=max(res.longest,moves);
    }
    res.stash=stashed.size();
    // Every run with a stash and periodic controls: compare the full multiset
    // of produced edges against a fresh replay. DSU yields the optimum stash
    // count, the sum of positive (edges - vertices) over all components.
    if(res.stash || id%5000==0 || id<5) {
        DSU d;
        vector<uint64_t> expected,actual=stashed;
        mt19937_64 check(base+id);
        for(int e=0;e<M;++e){
            uint64_t r=check();
            int a=r&mask,b=(r>>20)&mask;
            d.add(a,b);
            expected.push_back(edgecode(a,b));
        }
        for(int a=0;a<N;++a) if(other[a]!=-1)
            actual.push_back(edgecode(a,other[a]));
        sort(actual.begin(),actual.end());
        sort(expected.begin(),expected.end());
        assert(actual==expected);
        res.excess=d.total();
        assert(res.excess<=res.stash);
    }
    return res;
}
#ifndef STASH_LIBRARY
bool number(const char* s,int minimum,int& x){
    const char* end=s+strlen(s);
    const auto r=from_chars(s,end,x);
    return r.ec==errc{} && r.ptr==end && x>=minimum;
}
int main(int argc,char**argv){
    int trials=100000, first=0, cap=200;
    if(argc>4 || (argc>1 && !number(argv[1],1,trials)) ||
       (argc>2 && !number(argv[2],0,first)) ||
       (argc>3 && !number(argv[3],0,cap)) ||
       trials-1>INT_MAX-first){
        fputs("usage: stash [trials [first_trial [cap]]]\n"
              "Require positive trials, nonnegative first_trial and cap, "
              "last trial number <= INT_MAX.\n",stderr);
        return 2;
    }
    printf("trial,seed,cap,stash,longest_chain,evictions,self_loops,optimal_if_audited\n");
    const int block=500;
    // Never form the (possibly overflowing) exclusive upper trial number.
    for(int done=0;done<trials;){
        int start=first+done;
        int len=min(block,trials-done);
        vector<Stat> stats(len);
        #pragma omp parallel
        {
            vector<int> other(N);
            #pragma omp for schedule(dynamic)
            for(int i=0;i<len;++i)stats[i]=run(start+i,cap,other);
        }
        for(int i=0;i<len;++i) {
            const Stat& s=stats[i];
            printf("%d,%llu,%d,%d,%d,%lld,%d,%d\n",start+i,
                   (unsigned long long)(base+start+i),cap,s.stash,s.longest,
                   s.moves,s.loops,s.excess);
        }
        if(fflush(stdout)!=0 || ferror(stdout))return 1;
        done+=len;
    }
}
#endif

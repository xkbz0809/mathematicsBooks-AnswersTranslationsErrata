// 5.8 树标记。编译：g++ -std=c++17 -O3 tree_05_08.cpp -o tree
// 运行：./tree > tree_05_08.csv
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;

// 不依赖标准库的区间分布实现。拒绝不足一个整组的余数。
uint64_t pick(mt19937_64 &g, uint64_t m) {
    assert(m>0);
    uint64_t x, threshold=(-m)%m;
    do { x=g(); } while (x<threshold);
    return x%m;
}
struct Trial {
    int N,mode,remaining;
    vector<char> marked;
    vector<int> bag,pos;
    Trial(int n,int k):N((1<<n)-1),mode(k),remaining(N),marked(N+1),
                       bag(N),pos(N+1) {
        iota(bag.begin(),bag.end(),1);
        iota(pos.begin()+1,pos.end(),0);
    }
    void erase(int v) {
        int m=pos[v], tail=bag.back();
        assert(bag[m]==v);
        bag[m]=tail; pos[tail]=m; bag.pop_back();
    }
    void close(int v) {
        if (marked[v]) return;
        marked[v]=1; --remaining;
        if(mode==3) erase(v);
        auto fill=[&](int a,int b) {
            if(marked[a]!=marked[b]) close(marked[a]?b:a);
        };
        if(v>1) fill(v/2,v^1);
        if(v<=N/2) fill(2*v,2*v+1);
    }
    void run(int n,int rep,uint64_t seed){
        mt19937_64 g(seed);
        int draws=0, useful=0,last=0,old=0;
        while(remaining){
            last=bag[pick(g,bag.size())];
            if(mode==2) erase(last);
            ++draws; old=remaining;
            if(!marked[last]) ++useful;
            close(last);
        }
        int level=0;
        for(int i=last;i>0;i/=2) ++level;
        assert(useful==(N+1)/2);
        assert(mode!=2 || draws<=N);
        assert(mode!=3 || draws==useful);
        cout<<n<<','<<N<<','<<mode<<','<<rep<<','<<seed<<','<<draws<<','
            <<useful<<','<<last<<','<<level<<','<<old<<'\n';
    }
};
void check_small(){
    // 全部 2^15 个初始标记集，与逐轮扫描到不动点的朴素程序逐个比对。
    for(int mask=0;mask<32768;++mask) {
        Trial a(4,3);
        vector<char> b(16);
        for(int v=1;v<=15;++v) if(mask&(1<<(v-1))) {a.close(v); b[v]=1;}
        bool changed=true;
        while(changed){
            changed=false;
            for(int v=1;v<=7;++v) if(b[v]+b[2*v]+b[2*v+1]==2) {
                b[v]=b[2*v]=b[2*v+1]=1; changed=true;
            }
        }
        assert(a.marked==b);
        assert(int(a.bag.size())==a.remaining);
        for(int i=0;i<a.remaining;++i) assert(a.pos[a.bag[i]]==i && !b[a.bag[i]]);
    }
}
int main(){
    check_small();
    cout<<"depth,N,process,repeat,seed,sends,effective_sends,last_node,last_level,final_cascade\n";
    for(int n=10;n<=20;++n)
        for(int k=1;k<=3;++k)
            for(int r=1;r<=10;++r)
                Trial(n,k).run(n,r,202612290000ULL+1000*n+100*k+r);
}

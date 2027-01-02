// 习题 6.22。g++ -O3 -std=c++17 lll_06_22.cpp -o lll
// ./lll > lll_06_22.csv
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <vector>
using namespace std;
constexpr int K=9, R=8, V=112500, M=100000, S=K*M;
static_assert(V*R==S && K*(R-1)==(1<<(K-3))-1);
using RNG=mt19937_64;
int pick(RNG &g, int m){
    uint64_t d=m, threshold=(-d)%d, v;
    do {v=g();} while(v<threshold);
    return int(v%d);
}

struct Formula {
    vector<int> vars;
    vector<unsigned char> neg, val;
    vector<array<int,R>> occ;
    int swaps=0;
    Formula():vars(S),neg(S),val(V),occ(V) {}
    bool contains(int c,int x) const {
        for(int i=K*c;i<K*c+K;++i) if(vars[i]==x)return true;
        return false;
    }
    void generate(RNG &g) {
        for(int i=0;i<S;++i)vars[i]=i/R;
        for(int i=S-1;i>0;--i) swap(vars[i],vars[pick(g,i+1)]);
        // 只修补同一子句中的重复变量。交换时，双方收到的变量
        // 在接收子句里都不能已经出现。后面的交换也不会破坏此性质。
        for(int i=0;i<S;++i){
            int c=i/K;
            int j=c*K;
            while(j<i && vars[j]!=vars[i])++j;
            if(j==i)continue;
            int t;
            do {t=pick(g,S);}while(t/K==c || contains(c,vars[t]) || contains(t/K,vars[i]));
            swap(vars[i],vars[t]); ++swaps;
        }
        vector<int> next(V);
        for(int i=0;i<S;++i){
            for(int j=i/K*K;j<i;++j)assert(vars[i]!=vars[j]);
            int v=vars[i];
            assert(0<=v && v<V && next[v]<R);
            occ[v][next[v]++]=i/K;
            neg[i]=g()&1;  // 按文字出现位置独立选择符号
        }
        for(int i=0;i<V;++i)assert(next[i]==R);
    }
    bool ok(int c) const {
        for(int i=K*c;i<K*c+K;++i)if(val[vars[i]]!=neg[i])return true;
        return false;
    }
    void solve(RNG &g,int trial,uint64_t seed) {
        for(auto &v:val)v=g()&1;
        set<int> bad;
        for(int c=0;c<M;++c)if(!ok(c))bad.insert(c);
        size_t initial=bad.size();
        vector<int> call;
        int rounds=0, roots=0, depth=0;
        // 按原算法开栈，入栈时重新抽样，退栈无需重新抽样。
        auto enter=[&](int c){
            assert(!ok(c) && bad.count(c));
            call.push_back(c);
            ++rounds;
            depth=max(depth,int(call.size()));
            for(int i=K*c;i<K*c+K;++i)val[vars[i]]=g()&1;
            for(int i=K*c;i<K*c+K;++i){
                for(int t:occ[vars[i]]){
                    if(ok(t))bad.erase(t);
                    else bad.insert(t);
                }
            }
        };
        while(!bad.empty()){
            ++roots;
            enter(*bad.begin());
            while(!call.empty()){
                int c=call.back(),u=M;
                for(int i=K*c;i<K*c+K;++i)
                    for(int t:occ[vars[i]]) if(!ok(t))u=min(u,t);
                if(u==M)call.pop_back();
                else enter(u);
            }
        }
        assert(roots<=int(initial));
        // 最终不使用 bad 表，直接遍历所有文字，验证每个子句至少有一个真文字。
        int failed=0;
        for(int c=0;c<M;++c){
            int positives=0;
            for(int j=0;j<K;++j){
                int i=c*K+j;
                positives+=neg[i]?1-val[vars[i]]:val[vars[i]];
            }
            failed+=!positives;
        }
        assert(failed==0);
        cout<<trial<<','<<seed<<','<<swaps<<','<<initial<<','<<roots<<','
            <<rounds<<','<<rounds-roots<<','<<depth<<','<<failed<<'\n';
    }
};
int main(){
    cout<<"trial,seed,swaps,initial_false,main_calls,corrections,recursive_calls,max_depth,final_false\n";
    for(int t=1;t<=100;++t){
        const uint64_t seed=20261229062200ULL+t;
        RNG g(seed);
        Formula f;
        f.generate(g);
        f.solve(g,t,seed);
    }
}

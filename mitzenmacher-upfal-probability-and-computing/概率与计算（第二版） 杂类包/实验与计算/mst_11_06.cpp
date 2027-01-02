// g++ -std=c++17 -O3 mst_11_06.cpp -o mst && ./mst > mst_11_06.csv
// 泊松化 Kruskal。n<=32 时继续收集所有首次到达时间，用 Prim 交叉验算。
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
uint64_t pick(mt19937_64& g, uint64_t n){
    uint64_t x, low=(-n)%n;
    do { x=g(); } while(x<low);
    return x%n;
}
double open01(mt19937_64& g){
    return (double(g()>>12)+0.5)*0x1p-52;
}
struct Components {
    vector<int> a;
    explicit Components(int n):a(n,-1){}
    int root(int x){return a[x]<0 ? x : a[x]=root(a[x]);}
    bool join(int u,int v){
        u=root(u);v=root(v);
        if(u==v) return false;
        if(a[u]>a[v]) swap(u,v);
        a[u]+=a[v];a[v]=u;
        return true;
    }
};
double prim(const vector<vector<double>>& w){
    int n=int(w.size());vector<double>d(n,2.);vector<bool>done(n);
    d[0]=0;double result=0;
    for(int r=0;r<n;r++){
        int u=-1;
        for(int i=0;i<n;i++) if(!done[i]&&(u<0||d[i]<d[u])) u=i;
        assert(d[u]<1);
        done[u]=true;result+=d[u];
        for(int i=0;i<n;i++) if(!done[i]) d[i]=min(d[i],w[i][u]);
    }
    return result;
}
void trial(int n,int rep,uint64_t seed){
    mt19937_64 rng(seed);
    Components part(n);
    const uint64_t edges=uint64_t(n)*(n-1)/2;
    const bool verify=n<=32;
    vector<vector<double>>w;
    if(verify) w.assign(n,vector<double>(n,2.));
    uint64_t events=0, seen=0;
    int accepted=0;
    double t=0,sum=0,heaviest=0;
    while(accepted<n-1||(verify&&seen<edges)){
        t+=-log(open01(rng))/double(edges);
        int u=pick(rng,n),v=pick(rng,n-1);
        if(v>=u) ++v;
        if(accepted<n-1){
            ++events;
            if(part.join(u,v)){
                heaviest=-expm1(-t);
                sum+=heaviest;++accepted;
            }
        }
        if(verify&&w[u][v]>1){
            w[u][v]=w[v][u]=-expm1(-t); ++seen;
        }
    }
    double cross=verify?prim(w):0;
    assert(!verify||abs(cross-sum)<1e-12);
    cout<<n<<','<<rep<<','<<seed<<','<<sum<<','<<heaviest<<','<<events<<',';
    if(verify) cout<<cross;
    cout<<'\n';
}
int main(){
    cout<<"n,rep,seed,weight,max_edge,events,prim_weight\n"<<setprecision(17);
    for(int n=16;n<=262144;n*=2){
        int trials=min(4096,max(32,4194304/n));
        for(int rep=1;rep<=trials;rep++)
            trial(n,rep,110600000000ULL+uint64_t(n)*10000+rep);
        cerr<<n<<" x "<<trials<<" ok\n";
    }
}

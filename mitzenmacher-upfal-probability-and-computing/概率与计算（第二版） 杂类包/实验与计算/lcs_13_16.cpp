// g++ -O3 -std=c++17 -fopenmp lcs_13_16.cpp -o lcs
// OMP_NUM_THREADS=4 ./lcs 13 256 > lcs_13_16.csv
// Integer lower certificates for Exercise 13.16(a), including the optional challenge.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>
int main(int argc, char**argv){
    using I=std::int64_t;
    int l=argc>1?std::atoi(argv[1]):10, tmax=argc>2?std::atoi(argv[2]):256;
    if(l<1 || l>13 || tmax<3 || tmax>1000000) return 2;
    constexpr I M=I(1)<<30;
    const int n=1<<l;
    std::vector<I> f(n*n),g(n*n),h(n*n); // C_0, C_1, scratch
    std::cout<<"width,t,scale,min_increment_previous,min_increment,certified_increment,min_Ct,max_Ct\n";
    I prev=0;
    for(int t=2;t<=tmax;t++){
        I low=INT64_MAX,a=INT64_MAX,b=0;
        #pragma omp parallel for reduction(min:low,a) reduction(max:b) schedule(static)
        for(int u=0;u<n;u++){
            int x=(u*2)&(n-1);
            for(int v=0;v<n;v++){
                int y=(v*2)&(n-1);
                I r;
                if((u^v)<n/2)
                    r=M+(f[x*n+y]+f[x*n+y+1]+f[(x+1)*n+y]+f[(x+1)*n+y+1])/4;
                else r=std::max(g[x*n+v]+g[(x+1)*n+v],g[u*n+y]+g[u*n+y+1])/2;
                low=std::min(low,r-g[u*n+v]);
                a=std::min(a,r); b=std::max(b,r); h[u*n+v]=r;
            }
        }
        std::cout<<l<<','<<t<<','<<M<<','<<prev<<','<<low<<','<<std::min(low,prev)<<','<<a<<','<<b<<'\n';
        f.swap(g); g.swap(h); prev=low;
    }
}

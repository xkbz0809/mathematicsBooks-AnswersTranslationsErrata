// g++ -O3 -std=c++17 lcs_upper_13_16.cpp -o lcs-upper
// Every symbol is encoded as 3*c + type (0: no gap, 1: gap in x, 2: gap in y).
// Keep precisely the earliest longest alignments on the shortened blocks.
#include <array>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <unordered_map>
#include <cstdlib>
#include <cassert>
using namespace std;
using I=std::int64_t;
bool good(int id, int w){
    int x[32],y[32],a[16],b[16],word[16],dp[34][34]={};
    for(int i=w-1;i>=0;i--){word[i]=id%6; id/=6;}
    int n=0,m=0;
    for(int i=0;i<w;i++){
        int t=word[i],c=t/3;
        if(t%3==1) x[n++]=1-c;
        if(t%3==2) y[m++]=1-c;
        a[i]=n; b[i]=m; x[n++]=c; y[m++]=c;
    }
    for(int i=n-1;i>=0;i--)for(int j=m-1;j>=0;j--)
        dp[i][j]=(x[i]==y[j])?1+dp[i+1][j+1]:max(dp[i+1][j],dp[i][j+1]);
    if(dp[0][0]!=w) return false;
    int u=0,v=0;
    for(int h=0;h<w;h++){
        for(int i=u;i<=a[h];i++)for(int j=v;j<m && (i<a[h] || j<b[h]);j++)
            if(x[i]==y[j] && dp[i+1][j+1]>=w-h-1) return false;
        u=a[h]+1;v=b[h]+1;
    }
    return true;
}
int main(int argc,char**argv){
    int w=argc>1?atoi(argv[1]):8;
    if(w>11 || w<2)return 2;
    vector<int> states{0}; int power=1;
    for(int l=1;l<=w-1;l++){
        vector<int> next;
        for(int s:states)for(int d=0;d<6;d++)if(good(6*s+d,l))next.push_back(6*s+d);
        states.swap(next); power*=6;
    }
    unordered_map<int,int> ranks;
    int n=states.size();
    for(int i=0;i<n;i++)ranks[states[i]]=i;
    vector<array<int,6>> adj(n);
    int edges=0;
    for(int i=0;i<n;i++)for(int d=0;d<6;d++){
        int v=6*states[i]+d;
        if(good(v,w)){adj[i][d]=ranks.at(v%power);++edges;}
        else adj[i][d]=-1;
    }
    cout<<"width,states,edges,z_numerator,z_denominator,rho_numerator,rho_denominator,min_h,max_h\n";
    int ld=argc>2?atoi(argv[2]):290,rd=argc>3?atoi(argv[3]):440,step=argc>4?atoi(argv[4]):10;
    if(ld<1||rd>=1000||step<=0)return 3;
    for(I z=ld;z<=rd;z+=step){
        const I den=4*(2000-z);
        constexpr I S=I(1000000000);
        vector<I> h(n,S),g(n);
        I num=0;
        for(int it=1;it<=81;it++){
            I hi=0;num=0;
            for(int i=0;i<n;i++){
                I v=0;
                for(int d=0;d<6;d++)if(adj[i][d]>=0)v+=h[adj[i][d]]*(d%3==0?2000-z:z);
                g[i]=v; hi=max(hi,v);
                // exact integer ceiling
                num=max(num,(I)(((__int128)v*S+den*h[i]-1)/(den*h[i])));
            }
            if(it<81)for(int i=0;i<n;i++)h[i]=max<I>(1,(I)((__int128)g[i]*S/hi));
        }
        cout<<w<<','<<n<<','<<edges<<','<<z<<",1000,"<<num<<','<<S<<','<<*min_element(h.begin(),h.end())<<','<<*max_element(h.begin(),h.end())<<'\n';
    }
}

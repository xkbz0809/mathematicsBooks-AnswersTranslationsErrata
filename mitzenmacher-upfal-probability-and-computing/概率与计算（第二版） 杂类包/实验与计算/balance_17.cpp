// 17.7, 17.10–13. g++ -std=c++17 -O3 balance_17.cpp -o balance
// ./balance writes four CSV tables. ./balance peel n k trials runs the greedy
// algorithm with a chosen k and prints trial, n, k, number of unassigned balls.
// Hashing here and throughout uses independent choices with replacement.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <charconv>
#include <climits>
#include <cstring>
#include <system_error>
#include <deque>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct Random{
    mt19937_64 g;
    explicit Random(uint64_t s):g(s){}
    int pick(uint64_t n){
        uint64_t x,lo=(-n)%n;
        do{x=g();}while(x<lo);
        return int(x%n);
    }
    double prob(){return (double(g()>>12)+.5)*0x1p-52;}
    double exponential(double rate){return -log(prob())/rate;}
};
// CSR adjacency, a self-loop represents just one choice of the physical bin.
int peel(int n,int k,uint64_t seed){
    Random rng(seed);
    vector<int> x(n),y(n),start(n+1),cnt(n),seen(n),q;
    for(int i=0;i<n;++i){
        x[i]=rng.pick(n); y[i]=rng.pick(n);
        ++cnt[x[i]]; if(x[i]!=y[i])++cnt[y[i]];
    }
    for(int i=0;i<n;++i){
        start[i+1]=start[i]+cnt[i];
        if(cnt[i]>0&&cnt[i]<=k)q.push_back(i);
    }
    vector<int> at=start,inc(start.back());
    for(int i=0;i<n;++i){
        inc[at[x[i]]++]=i;
        if(x[i]!=y[i])inc[at[y[i]]++]=i;
    }
    int active=n;
    for(size_t h=0;h<q.size();++h){
        int b=q[h];
        if(!cnt[b])continue;
        assert(cnt[b]<=k);
        int load=0;
        for(int f=start[b];f<start[b+1];++f){
            int a=inc[f];
            if(seen[a])continue;
            seen[a]=1;--active;++load;--cnt[b];
            int c=x[a]+y[a]-b;
            if(c!=b&&--cnt[c]==k)q.push_back(c);
        }
        assert(cnt[b]==0&&load<=k);
    }
    for(int b=0;b<n;++b)assert(cnt[b]==0||cnt[b]>k);
    return active;
}
// The first minimum in i.i.d. ordered samples is a uniform tie-break among
// tied positions by exchangeability. In the split case, prefer the left.
int allocate(int n,int d,bool split,uint64_t seed){
    Random rng(seed);
    vector<unsigned char> load(n);
    for(int j=0;j<n;++j){
        int a=rng.pick(split?n/2:n);
        for(int q=1;q<d;++q){
            int b=split?n/2+rng.pick(n/2):rng.pick(n);
            if(load[b]<load[a])a=b;
        }
        assert(load[a]<255);++load[a];
    }
    return *max_element(load.begin(),load.end());
}
// Fresh circular arcs on every run. Rotate the first random point to 0.
int arcs(int n,int d,uint64_t seed){
    Random rng(seed);
    vector<double> edge(n+1),length(n);
    vector<int> load(n);
    edge[0]=0;edge[n]=1;
    for(int j=1;j<n;++j)edge[j]=rng.prob();
    sort(edge.begin(),edge.end());
    for(int j=0;j<n;++j){length[j]=edge[j+1]-edge[j];assert(length[j]>0);}
    for(int j=0;j<n;++j){
        int a=-1;
        for(int q=0;q<d;++q){
            int b=int(upper_bound(edge.begin(),edge.end(),rng.prob())-edge.begin())-1;
            if(a<0||load[b]<load[a]||(load[b]==load[a]&&length[b]<length[a]))a=b;
        }
        ++load[a];
    }
    return *max_element(load.begin(),load.end());
}
void queue_run(FILE*f,int n,int T,int per100,int d,int trial,uint64_t seed){
    // Arrival times and service requirements are paired between policies.
    Random times(seed),service(seed+1000000),policy(seed+2000000);
    vector<deque<double>> times_out(n);
    long long arrived=0,completed=0,found=0,waiting=0;
    double elapsed=0,t=0;
    while(true){
        t+=times.exponential(per100*n/100.);
        if(t>T)break;
        ++arrived;
        int a=-1;
        for(int q=0;q<d;++q){
            int b=policy.pick(n);
            auto& line=times_out[b];
            while(!line.empty()&&line.front()<=t)line.pop_front();
            if(a==-1||line.size()<times_out[a].size())a=b;
        }
        auto& line=times_out[a];
        found+=line.size();if(!line.empty())waiting+=line.size()-1;
        const double end=(line.empty()?t:line.back())+service.exponential(1.);
        line.push_back(end);
        if(end<=T){++completed;elapsed+=end-t;}
    }
    fprintf(f,"%d,%d,%.2f,%d,%d,%llu,%lld,%lld,%.12f,%lld,%lld,%.10f,%.10f,%.10f\n",
        n,T,per100/100.,d,trial,(unsigned long long)seed,arrived,completed,elapsed,
        found,waiting,elapsed/completed,double(found)/arrived,double(waiting)/arrived);
}
bool number(const char* s,int minimum,int& x){
    const char* end=s+strlen(s);
    const auto r=from_chars(s,end,x);
    return r.ec==errc{} && r.ptr==end && x>=minimum;
}
FILE* new_table(const char* name){
    FILE* f=fopen(name,"wx");
    if(!f){perror(name);exit(1);}
    return f;
}
void finish(FILE* f){
    bool problem=ferror(f);
    if(fclose(f)!=0 || problem){
        fputs("Failed to write CSV output.\n",stderr);
        exit(1);
    }
}
int main(int argc,char**argv){
    if(argc!=1){
        int n,k,r;
        // The CSR offsets and the sum of two bin indices must fit in int.
        if(argc!=5 || string(argv[1])!="peel" ||
           !number(argv[2],1,n) || n>INT_MAX/2 ||
           !number(argv[3],0,k) || !number(argv[4],1,r)){
            fputs("usage: balance [peel n k trials]\n"
                  "Require 1 <= n <= INT_MAX/2, k >= 0 and trials >= 1.\n",stderr);
            return 2;
        }
        for(int j=0;j<r;++j)
            printf("%d,%d,%d,%d\n",j,n,k,peel(n,k,17070000000ULL+1000ULL*n+j));
        return 0;
    }
    FILE*f=new_table("peel_17_07.csv");
    fprintf(f,"n,trial,k,seed,remaining\n");
    for(int n:{10000,100000})for(int j=0;j<200;++j)for(int k:{1,2}){
        uint64_t seed=17070000000ULL+1000ULL*n+j;
        fprintf(f,"%d,%d,%d,%llu,%d\n",n,j,k,(unsigned long long)seed,peel(n,k,seed));
    }
    finish(f);
    f=new_table("maxima_17_10_13.csv");
    fprintf(f,"n,trial,d,split,seed,max\n");
    for(int n:{10000,100000,1000000})for(int j=0;j<256;++j)
    for(int opt=1;opt<=5;++opt){
        int d=opt==5?2:opt;
        uint64_t seed=171000000000ULL+10000ULL*n+1000*d+j;
        fprintf(f,"%d,%d,%d,%d,%llu,%d\n",n,j,d,int(opt==5),
                (unsigned long long)seed,allocate(n,d,opt==5,seed));
    }
    finish(f);
    f=new_table("queues_17_11.csv");
    fprintf(f,"n,seconds,lambda,d,trial,seed,arrived,completed,elapsed_sum,found_sum,waiting_sum,mean_elapsed,mean_found,mean_waiting\n");
    for(int rate:{50,80,90,99})for(int j=0;j<20;++j)for(int d:{1,2})
       queue_run(f,100,10000,rate,d,j,17110000000ULL+1000*rate+j);
    finish(f);
    f=new_table("arcs_17_12.csv");
    fprintf(f,"n,trial,d,seed,max\n");
    for(int n:{1000,10000,100000})for(int j=0;j<256;++j)for(int d:{1,2}){
        // The random circle is shared across policies in a paired trial.
        uint64_t seed=17120000000ULL+1000ULL*n+j;
        fprintf(f,"%d,%d,%d,%llu,%d\n",n,j,d,(unsigned long long)seed,arcs(n,d,seed));
    }
    finish(f);
}

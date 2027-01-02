// Exercises 17.20 and 17.21, C++17. Output ordered by configuration and trial.
// ./walk [trials [max_evictions [k capacity [slot_budget]]]] > sample.csv
// All candidate buckets are sampled independently, with replacement.
// Empty slots are used in order. If displacement is necessary, skip the
// just-vacated bucket whenever possible. Duplicate choices retain multiplicity.
#include <algorithm>
#include <cassert>
#include <charconv>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <exception>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;

struct Stat {uint64_t seed; int placed; long long evictions; int longest;};

uint64_t uniform_below(mt19937_64 &g, uint64_t n){
    // Drop the short initial interval so that the length left is divisible by n.
    const uint64_t threshold=(-n)%n;
    for(;;){uint64_t x=g(); if(x>=threshold)return x%n;}
}

Stat run(int k, int capacity, int slots, int trial, int cap){
    const int buckets=slots/capacity;
    const bool power2=(buckets&(buckets-1))==0;
    const uint64_t seed=17200000000ULL+10000000ULL*k+100000ULL*capacity+trial;
    mt19937_64 g(seed);
    if(size_t(k)>vector<int>().max_size()/(size_t(slots)+1))
        throw length_error("candidate matrix too large");
    vector<int> cells(slots,-1), choices((size_t(slots)+1)*k), options(k);
    // No deletion occurs. Occupied slots are a prefix of each bucket.
    vector<int> used(buckets,0);
    long long evictions=0;
    int longest=0;
    for(int i=0;i<=slots;++i){
        int *row=&choices[size_t(i)*k];
        for(int j=0;j<k;++j)
            row[j]=power2 ? int(g()&(buckets-1)) : int(uniform_below(g,buckets));
        int item=i,avoid=-1,moves=0;
        while(true){
            int cnt=0,empty=-1;
            row=&choices[size_t(item)*k];
            for(int j=0;j<k;++j){
                int b=row[j];
                if(b==avoid)continue;
                if(used[b]<capacity){
                    empty=b*capacity+used[b]++;
                    break;
                }
                options[cnt++]=b;
            }
            if(empty>=0){cells[empty]=item;break;}
            // All candidates may coincide with the just displaced bucket.
            if(cnt==0){assert(avoid!=-1);options[cnt++]=avoid;}
            if(moves==cap){
                // Check legality and conservation, including the item in hand.
                vector<unsigned char> seen(size_t(i)+1);
                seen[item]=1;
                int count=0;
                for(int slot=0;slot<slots;++slot){
                    int x=cells[slot];
                    assert((x>=0)==(slot%capacity<used[slot/capacity]));
                    if(x<0)continue;
                    assert(x<=i && !seen[x]);seen[x]=1;
                    bool ok=false;
                    for(int j=0;j<k;++j)ok|=choices[size_t(x)*k+j]==slot/capacity;
                    assert(ok);++count;
                }
                assert(count==i);
                return {seed,i,evictions,longest};
            }
            const uint64_t pick=uniform_below(g,uint64_t(cnt)*capacity);
            avoid=options[pick/capacity];
            int slot=avoid*capacity+int(pick%capacity);
            assert(cells[slot]>=0);
            swap(cells[slot],item);
            ++moves;++evictions;
        }
        longest=max(longest,moves);
    }
    throw logic_error("placed more items than slots");
}

int number(const char *s,int minimum){
    const char *end=s+strlen(s);
    int x;
    const auto result=from_chars(s,end,x);
    if(result.ec!=errc{} || result.ptr!=end || x<minimum || x==INT_MAX)
        throw invalid_argument("integer argument missing, invalid or out of range");
    return x;
}

int main(int argc,char**argv)try{
    if(argc==4 || argc>6)throw invalid_argument("supply k and capacity together");
    const int trials=argc>1?number(argv[1],1):1000;
    const int cap=argc>2?number(argv[2],0):200;
    const int budget=argc>5?number(argv[5],1):1<<20;
    vector<pair<int,int>> cases={{4,1},{3,1},{6,1},{2,2},{2,4},{3,2},{4,2}};
    if(argc>4)cases={{number(argv[3],1),number(argv[4],1)}};
    if(argc>4 && cases[0].second>budget)
        throw invalid_argument("slot budget must fit at least one bucket");
    printf("choices,slots_per_bucket,total_slots,trial,seed,cap,placed,load,evictions,longest_success\n");
    for(auto [k,c]:cases){
        const int slots=(budget/c)*c;
        for(int first=0;first<trials;){
            int r=min(trials-first,20);
            vector<Stat> stats(r);
            vector<exception_ptr> errors(r);
            #ifdef _OPENMP
            #pragma omp parallel for schedule(dynamic)
            #endif
            for(int j=0;j<r;++j){
                try{stats[j]=run(k,c,slots,first+j,cap);}
                catch(...){errors[j]=current_exception();}
            }
            for(int j=0;j<r;++j){
                if(errors[j])rethrow_exception(errors[j]);
                auto s=stats[j];
                printf("%d,%d,%d,%d,%llu,%d,%d,%.13f,%lld,%d\n",k,c,slots,first+j,
                       (unsigned long long)s.seed,cap,s.placed,double(s.placed)/slots,
                       s.evictions,s.longest);
            }
            fflush(stdout);
            first+=r;
        }
    }
    return 0;
}catch(const exception &e){
    fprintf(stderr,"walk: %s\nusage: walk [trials [max_evictions [k capacity [slot_budget]]]]\n",e.what());
    return 2;
}

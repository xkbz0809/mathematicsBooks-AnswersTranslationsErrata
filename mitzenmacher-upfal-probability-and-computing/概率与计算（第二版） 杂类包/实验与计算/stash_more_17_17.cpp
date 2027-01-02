// Optional sensitivity check. Build like stash_17_17.cpp. Run as
// ./more < stash_17_17.csv > stash_more_17_17.csv
// Replay only trials that used a stash at cap 200. All the others trace
// precisely the same successful path with any larger cap, by induction.
#define STASH_LIBRARY
#include "stash_17_17.cpp"
int main(){
    int id,cap,s,l,t,d;
    long long moves; unsigned long long seed;
    char buf[512];
    if(!fgets(buf,sizeof buf,stdin))return 2;
    vector<int> ids,lower,old;
    int count=0;
    while(scanf("%d,%llu,%d,%d,%d,%lld,%d,%d",&id,&seed,&cap,&s,&l,&moves,&t,&d)==8){
        assert(cap==200 && seed==base+id && id==count);
        ++count;
        if(s>0){assert(d>=0);ids.push_back(id);lower.push_back(d);old.push_back(s);}
    }
    assert(count==100000);
    printf("trial,cap,stash200,stash1000,optimum,longest_chain,evictions\n");
    for(int from=0;from<int(ids.size());from+=250){
        int r=min(int(ids.size())-from,250);
        vector<Stat> out(r);
        #pragma omp parallel
        {
            vector<int> other(N);
            #pragma omp for schedule(dynamic)
            for(int j=0;j<r;++j)out[j]=run(ids[from+j],1000,other);
        }
        for(int j=0;j<r;++j){
            auto a=out[j];int i=from+j;
            assert(a.stash>=lower[i]);
            if(a.excess>=0)assert(a.excess==lower[i]);
            printf("%d,1000,%d,%d,%d,%d,%lld\n",ids[i],old[i],a.stash,lower[i],a.longest,a.moves);
        }
        fflush(stdout);
    }
}

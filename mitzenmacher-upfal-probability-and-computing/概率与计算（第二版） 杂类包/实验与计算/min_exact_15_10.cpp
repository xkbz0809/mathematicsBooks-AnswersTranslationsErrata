// 对每个非零斜率计算使 0 处严格最小的所有截距的个数。
#include <algorithm>
#include <cstdint>
#include <iomanip>
#include <iostream>
int main() {
    for (int p: {5023309,10570849}) {
        std::int64_t sum32=0, sum128=0, den=std::int64_t(p)*p;
        for(int a=1;a<p;++a) {
            int u=0, v=p;
            for(int i=1;i<=128;++i) {
                u+=a;
                if(u>=p) u-=p;
                v=std::min(v,p-u);
                if(i==32) sum32+=v;
            }
            sum128+=v;
        }
        std::cout<<std::setprecision(15);
        std::cout<<p<<" 32 "<<sum32<<"/"<<den<<" "<<double(sum32)/den<<"\n"
                 <<p<<" 128 "<<sum128<<"/"<<den<<" "<<double(sum128)/den<<"\n";
    }
}

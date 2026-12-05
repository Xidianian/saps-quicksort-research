#define main archived_native_main
#include "diagnostic_native.cpp"
#undef main
#include <chrono>
#include <sched.h>
#include <sys/resource.h>
using Clock=std::chrono::steady_clock;
template<bool C> Counts sort22(V& a,int arm){if(arm==0){Sorter<C,false>s(a);s.run();return s.c;}if(arm==1){Sorter<C,true>s(a);s.run();return s.c;}Sorter<C,true,true>s(a);s.force=arm==3;s.run();return s.c;}
bool equal(Counts a,Counts b){return a.cmp==b.cmp&&a.writes==b.writes&&a.swaps==b.swaps&&a.sample==b.sample&&a.parts==b.parts&&a.fallback==b.fallback&&a.changes==b.changes&&a.depth==b.depth;}
int main(int argc,char**argv){std::ios::sync_with_stdio(false);std::cin.tie(nullptr);bool verify=argc>1;int id,n;std::cout<<(verify?"id,arm,comparisons,writes,swaps,sample,parts,fallback,changes,depth,correct\n":"id,rep,order,arm,ns,cpu_before,cpu_after,voluntary,involuntary,correct\n");while(std::cin>>id>>n){V a(n);for(auto &x:a)if(!(std::cin>>x))return 2;V expected=a;std::sort(expected.begin(),expected.end());V w(n);if(verify){Counts cs[4];for(int k=0;k<4;k++){w=a;cs[k]=sort22<true>(w,k);if(w!=expected)return 3;auto c=cs[k];std::cout<<id<<','<<k<<','<<c.cmp<<','<<c.writes<<','<<c.swaps<<','<<c.sample<<','<<c.parts<<','<<c.fallback<<','<<c.changes<<','<<c.depth<<",1\n";}if(!equal(cs[0],cs[3])||!equal(cs[1],cs[2]))return 4;continue;}for(int r=-1;r<10;r++)for(int j=0;j<4;j++){int k;if(!(std::cin>>k))return 2;std::copy(a.begin(),a.end(),w.begin());struct rusage pre{},post{};getrusage(RUSAGE_THREAD,&pre);int cpu=sched_getcpu();auto st=Clock::now();sort22<false>(w,k);auto en=Clock::now();int cpu2=sched_getcpu();getrusage(RUSAGE_THREAD,&post);bool ok=w==expected;std::cout<<id<<','<<r<<','<<j<<','<<k<<','<<std::chrono::duration_cast<std::chrono::nanoseconds>(en-st).count()<<','<<cpu<<','<<cpu2<<','<<post.ru_nvcsw-pre.ru_nvcsw<<','<<post.ru_nivcsw-pre.ru_nivcsw<<','<<ok<<'\n';if(!ok)return 3;}}return 0;}

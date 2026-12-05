#define main archived_native_main
#include "native18.cpp"
#undef main
#include <chrono>
#include <unistd.h>
#include <sched.h>
#include <sys/resource.h>
using Clock=std::chrono::steady_clock;
void run_sort(V& a,int alg){switch(alg){case 0:{Sorter<false,false>s(a);s.run();break;}case 1:{Sorter<false,true>s(a);s.run();break;}case 2:std::sort(a.begin(),a.end());break;case 3:boost::sort::pdqsort(a.begin(),a.end());break;default:throw std::runtime_error("bad algorithm");}}
int main(int argc,char**){std::ios::sync_with_stdio(false);std::cin.tie(nullptr);if(argc>1){for(int i=0;i<10000;++i){auto s=Clock::now();auto e=Clock::now();std::cout<<std::chrono::duration_cast<std::chrono::nanoseconds>(e-s).count()<<'\n';}return 0;}int id,n;std::cout<<"id,rep,order,algorithm,ns,cpu_before,cpu_after,voluntary_switches,involuntary_switches,correct\n";while(std::cin>>id>>n){V original(n);for(auto&x:original)if(!(std::cin>>x))return 2;V expected=original;std::sort(expected.begin(),expected.end());V work(n);for(int rep=-1;rep<10;++rep){for(int order=0;order<4;++order){int alg;if(!(std::cin>>alg))return 2;std::copy(original.begin(),original.end(),work.begin());struct rusage pre{},post{};getrusage(RUSAGE_THREAD,&pre);int cpu=sched_getcpu();alarm(60);auto s=Clock::now();run_sort(work,alg);auto e=Clock::now();alarm(0);int after=sched_getcpu();getrusage(RUSAGE_THREAD,&post);bool correct=work==expected;std::cout<<id<<','<<rep<<','<<order<<','<<alg<<','<<std::chrono::duration_cast<std::chrono::nanoseconds>(e-s).count()<<','<<cpu<<','<<after<<','<<post.ru_nvcsw-pre.ru_nvcsw<<','<<post.ru_nivcsw-pre.ru_nivcsw<<','<<correct<<'\n';std::cout.flush();if(!correct)return 3;}}}return 0;}

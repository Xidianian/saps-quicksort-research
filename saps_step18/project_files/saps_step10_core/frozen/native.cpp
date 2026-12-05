#include <boost/sort/pdqsort/pdqsort.hpp>
#include <boost/version.hpp>
#include <algorithm>
#include <iostream>
#include <vector>
#include <cstdint>
int main(){std::size_t n; while(std::cin>>n){std::vector<long long>a(n); for(auto &v:a) if(!(std::cin>>v)) return 2; auto e=a; std::sort(e.begin(),e.end()); std::uint64_t count=0; auto less=[&](long long x,long long y){++count;return x<y;}; boost::sort::pdqsort(a.begin(),a.end(),less); if(a!=e)return 3; std::cout<<count<<'\n';} }

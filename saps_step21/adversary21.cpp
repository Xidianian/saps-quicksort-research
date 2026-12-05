#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <boost/sort/pdqsort/pdqsort.hpp>
using K=int64_t; using V=std::vector<K>; using I=int; using U=uint64_t;
struct Adversary { std::vector<int> rank; std::vector<std::array<int,3>> log; int solid=0,candidate=0,gas; Adversary(int n):rank(n,n),gas(n){} int compare(int x,int y){ if(x==y){log.push_back({x,y,0});return 0;} if(rank[x]==gas&&rank[y]==gas){int z=x==candidate?x:y;rank[z]=solid++;} if(rank[x]==gas)candidate=x;else if(rank[y]==gas)candidate=y;int q=(rank[x]>rank[y])-(rank[x]<rank[y]);log.push_back({x,y,q});return q;} }; Adversary* adv=nullptr;
struct Trace {int l,r,x,y,action; U pc,pw;};
struct Counts {U cmp=0,writes=0,swaps=0,sample=0,parts=0,fallback=0,changes=0; int depth=0;};
// Count=false removes measurement-only accounting. The learned policy still counts partition comparisons.
template<bool Count,bool Adaptive> struct Sorter {
 V& a; Counts c; U pc=0,pw=0; bool tracing; std::vector<Trace> trace;
 Sorter(V& a_,bool t=false):a(a_),tracing(t){}
 int cmp(K x,K y,bool part=false){if constexpr(Count) ++c.cmp; if constexpr(Count||Adaptive) if(part) ++pc; return adv->compare(int(x),int(y));}
 void write(I i,K x,bool part=false){a[i]=x;if constexpr(Count){++c.writes;if(part)++pw;}}
 void swap(I i,I j,bool part=false){if(i!=j){K x=a[i],y=a[j];write(i,y,part);write(j,x,part);if constexpr(Count)++c.swaps;}}
 I med(I i,I j,I k){if(cmp(a[i],a[j])>0)std::swap(i,j);if(cmp(a[j],a[k])>0)std::swap(j,k);if(cmp(a[i],a[j])>0)std::swap(i,j);return j;}
 I pivot(I l,I r,int action){if(action<3 && r-l+1>40){std::array<I,9> ix;for(int i=0;i<9;i++)ix[i]=l+int(int64_t(i)*(r-l)/8);if constexpr(Count)c.sample+=12;I x=med(ix[0],ix[1],ix[2]),y=med(ix[3],ix[4],ix[5]),z=med(ix[6],ix[7],ix[8]);return med(x,y,z);}return med(l,l+(r-l)/2,r);}
 std::pair<I,I> split(I l,I r,K v){I pa=l,pb=l,pc_=r,pd=r;for(;;){while(pb<=pc_){int q=cmp(a[pb],v,true);if(q>0)break;if(q==0){swap(pa,pb,true);++pa;}++pb;}while(pb<=pc_){int q=cmp(a[pc_],v,true);if(q<0)break;if(q==0){swap(pc_,pd,true);--pd;}--pc_;}if(pb>pc_)break;swap(pb,pc_,true);++pb;--pc_;}I k=std::min(pa-l,pb-pa);for(I i=0;i<k;i++)swap(l+i,pb-k+i,true);k=std::min(pd-pc_,r-pd);for(I i=0;i<k;i++)swap(pb+i,r-k+1+i,true);return {l+pb-pa,r-(pd-pc_)};}
 std::pair<I,I> dnf(I l,I r,K v){I i=l,lt=l,gt=r;while(i<=gt){int q=cmp(a[i],v,true);if(q<0){swap(i,lt,true);++i;++lt;}else if(q>0){swap(i,gt,true);--gt;}else ++i;}return {lt,gt};}
 void insertion(I l,I r){for(I i=l+1;i<=r;i++){K x=a[i];I j=i-1;while(j>=l && cmp(a[j],x)>0){write(j+1,a[j]);--j;}write(j+1,x);}}
 void sift(I l,I i,I end){while(int64_t(2)*i+1<=end){I j=2*i+1;if(j<end && cmp(a[l+j],a[l+j+1])<0)++j;if(cmp(a[l+i],a[l+j])>=0)break;swap(l+i,l+j);i=j;}}
 void heap(I l,I r){I n=r-l+1;for(I i=n/2-1;i>=0;--i)sift(l,i,n-1);for(I j=n-1;j>0;--j){swap(l,l+j);sift(l,0,j-1);}}
 static int choose(double e,double ratio){if(e<=0.055710306406685235)return 0;if(e<=0.2396694214876033 && ratio<=1.00374531835206)return 1;return 4;}
 void visit(I l,I r,int d,int budget,bool available=false,double e=0,double ratio=0){while(r-l+1>24){I m=r-l+1;if(d>=budget){if constexpr(Count)++c.fallback;heap(l,r);return;}int action=0;if constexpr(Adaptive){if(available && m>=128)action=choose(e,ratio);}if constexpr(Count){++c.parts;c.changes+=action!=0;c.depth=std::max(c.depth,d+1);}I p=pivot(l,r,action);pc=pw=0;auto [x,y]=action==0?split(l,r,a[p]):dnf(l,r,a[p]);if(tracing)trace.push_back({l,r,x,y,action,pc,pw});I L=x-l,R=r-y;if(L<0||R<0||L>=m||R>=m||m-L-R<0)throw std::runtime_error("partition progress");if constexpr(Adaptive){e=double(m-L-R)/m;ratio=double(pc)/m;available=true;}++d;if(L<=R){if(L)visit(l,x-1,d,budget,available,e,ratio);l=y+1;}else{if(R)visit(y+1,r,d,budget,available,e,ratio);r=x-1;}}
 insertion(l,r);}
 void run(int budget=-1){int n=int(a.size());if(budget<0){budget=0;if(n){budget=2;for(int k=n;k>1;k/=2)budget+=2;}}visit(0,n-1,0,budget);}
};

int main(){int alg,n;while(std::cin>>alg>>n){V a(n);for(int i=0;i<n;i++)a[i]=i;Adversary ad(n);adv=&ad;Counts c;if(alg==0){Sorter<true,false>s(a);s.run();c=s.c;}else{Sorter<true,true>s(a);s.run();c=s.c;}for(auto x:a)if(ad.rank[x]==ad.gas)ad.rank[x]=ad.solid++;int bad=0;for(auto z:ad.log)if(((ad.rank[z[0]]>ad.rank[z[1]])-(ad.rank[z[0]]<ad.rank[z[1]]))!=z[2])++bad;bool ok=true;for(int i=0;i<n;i++)ok &= ad.rank[a[i]]==i;std::cout<<alg<<' '<<n<<' '<<ok<<' '<<bad<<' '<<c.cmp<<' '<<c.writes<<' '<<c.swaps<<' '<<c.parts<<' '<<c.fallback<<' '<<c.changes<<' '<<c.depth<<' '<<ad.log.size()<<'\n';for(auto x:ad.rank)std::cout<<x<<' ';std::cout<<'\n';}}

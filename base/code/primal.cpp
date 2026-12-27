// Small dense transportation solver for the audit. C++17. Standard library only.
// Each phase augments a transport along edges of zero reduced cost.
// Output is a witness. Verification does not use this search procedure.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <numeric>
#include <queue>
#include <string>
#include <vector>
using Count = long long;
using std::vector;

struct Arc { int to, reverse; Count room; };
struct Network {
    vector<vector<Arc>> edges;
    vector<int> depth, cursor;
    explicit Network(int n): edges(n), depth(n), cursor(n) {}
    void connect(int from, int to, Count cap, Count used=0) {
        assert(0<=used && used<=cap);
        int i=int(edges[from].size()), j=int(edges[to].size());
        edges[from].push_back({to,j,cap-used});
        edges[to].push_back({from,i,used});
    }
    bool layers(int start,int end){
        std::fill(depth.begin(),depth.end(),-1);
        std::queue<int> q;
        depth[start]=0;
        q.push(start);
        while(!q.empty()){
            int i=q.front(); q.pop();
            for(const auto &a:edges[i]) if(a.room>0 && depth[a.to]<0){
                depth[a.to]=depth[i]+1;
                q.push(a.to);
            }
        }
        std::fill(cursor.begin(),cursor.end(),0);
        return depth[end]>=0;
    }
    Count increase(int i,int end,Count want) {
        if(i==end) return want;
        Count done=0;
        for(int &k=cursor[i]; k<int(edges[i].size()); ++k) {
            Arc &a=edges[i][k];
            if(a.room==0 || depth[a.to]!=depth[i]+1) continue;
            Count z=increase(a.to,end,std::min(want-done,a.room));
            done+=z;
            a.room-=z;
            edges[a.to][a.reverse].room+=z;
            if(done==want) break;
        }
        return done;
    }
};
int main(){
    std::ios::sync_with_stdio(false);
    int n,m,lo,hi;
    while(std::cin>>n>>m>>lo>>hi) {
        assert(0<n && n<=4000 && 0<m && m<=4000 && -10000000<=lo && lo<=hi && hi<=10000000);
        vector<Count> p(n),q(m);
        for(auto &a:p){std::cin>>a;assert(a>0);}
        for(auto &a:q){std::cin>>a;assert(a>0);}
        const Count total=std::accumulate(p.begin(),p.end(),Count(0));
        assert(total==std::accumulate(q.begin(),q.end(),Count(0)) && total<=1000000000);
        vector<int> levels(10);
        if(hi-lo>9){
            for(int &z:levels){std::cin>>z;assert(lo<=z && z<=hi);}
        }else std::iota(levels.begin(),levels.end(),lo);
        std::string data;
        std::cin>>data;
        assert(int(data.size())==n*m);
        auto price=[&](int i,int j){
            int k=data[i*m+j]-'0';
            assert(0<=k && k<10 && levels[k]<=hi);
            return levels[k];
        };
        vector<Count> plan(n*m,0);
        vector<int> u(n,lo),v(m,0);
        int start=n+m,end=start+1;
        Count sent=0;
        for(int phase=0;;phase++){
            // An unfilled row and an unfilled column bound the number of steps.
            assert(phase<=hi-lo);
            Network net(end+1);
            vector<Count> r=p,s=q;
            for(int i=0;i<n;i++)for(int j=0;j<m;j++){
                Count z=plan[i*m+j];
                r[i]-=z; s[j]-=z;
                int diff=price(i,j)-u[i]-v[j];
                assert(diff>=0 && (diff==0 || z==0));
                if(!diff) net.connect(i,n+j,total+1,z);
            }
            for(int i=0;i<n;i++)net.connect(start,i,r[i]);
            for(int j=0;j<m;j++)net.connect(n+j,end,s[j]);
            while(net.layers(start,end)){
                Count z=net.increase(start,end,total-sent);
                assert(z>0);
                sent+=z;
            }
            for(int i=0;i<n;i++) for(const auto &a:net.edges[i]){
                if(a.to>=n && a.to<start)plan[i*m+a.to-n]=net.edges[a.to][a.reverse].room;
            }
            if(sent==total) break;
            int step=hi-lo+1;
            for(int i=0;i<n;i++)if(net.depth[i]>=0)
                for(int j=0;j<m;j++)if(net.depth[n+j]<0)
                    step=std::min(step,price(i,j)-u[i]-v[j]);
            assert(0<step && step<=hi-lo);
            for(int i=0;i<n;i++)if(net.depth[i]>=0)u[i]+=step;
            for(int j=0;j<m;j++)if(net.depth[n+j]>=0)v[j]-=step;
        }
        // Normalize max u to hi. Keep raw row and column order.
        int adj=hi-*std::max_element(u.begin(),u.end());
        for(int x:u)std::cout<<x+adj<<" ";
        std::cout<<"\n";
        for(int y:v)std::cout<<y-adj<<" ";
        std::cout<<"\n";
        for(int i=0;i<n;i++)for(int j=0;j<m;j++)
            if(plan[i*m+j])std::cout<<i<<" "<<j<<" "<<plan[i*m+j]<<" ";
        std::cout<<"\n"<<std::flush;
    }
}

#pragma once
// Shared residual networks for fixed links and trial swaps.
// Candidate generation only. No claim depends on this heuristic succeeding.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <fstream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
constexpr int C=20;
struct Mask {
    array<uint64_t,C> a{};
    void mark(int j,bool on=true) {
        uint64_t q=uint64_t(1)<<(j&63);
        if(on)a[j>>6]|=q;else a[j>>6]&=~q;
    }
    bool has(int j)const{return (a[j>>6]>>(j&63))&1;}
    bool hits(const Mask &other)const{
        for(int i=0;i<C;i++)if(a[i]&other.a[i])return true;
        return false;
    }
    vector<int> members()const{
        vector<int> r;
        for(int i=0;i<C;i++){
            uint64_t v=a[i];
            while(v){int j=__builtin_ctzll(v);r.push_back(64*i+j);v&=v-1;}
        }
        return r;
    }
};
struct Row{int t,v,ut,uv,j,id;};
struct Step{int x,y,d;};
struct Residual{
    int n,m,capx,capy,left;
    int ax,bx,Ax,Bx;
    vector<Row> X,Y;
    vector<Mask> adj,rev,px,py;
    vector<int> f,ex,ey;
    vector<Step> log;
    bool save=false;
    Mask needx,needy,sx,sy,rx,ry;
    mt19937 rng;
    static bool win(int a,int b){return a-b>=1000000 && 10LL*a>=11LL*b;}
    static int sign(int a,int b){return win(a,b)-win(b,a);}
    int joint(bool Xarm,int t,int v)const{
        if(Xarm)return (t>=ax && v>=bx)+(t>=Ax && v>=Bx)-1;
        return (!win(t,ax)&&!win(v,bx)&&win(Ax,t)&&win(Bx,v))
               +(!win(t,Ax)&&!win(v,Bx))-2;
    }
    bool ok(const Row&x,const Row&y)const{
        if(x.id<0)return y.ut==0 && y.uv==0 && y.j==0;
        int a=x.ut+y.ut;
        int b=x.uv+y.uv;
        return min(a,b)==x.j+y.j && a==sign(x.t,y.t) && b==sign(x.v,y.v);
    }
    void adjust(int i,int j,int d){
        if(save)log.push_back({i,j,d});
        int &q=f[i*m+j];
        q+=d;ex[i]-=d;ey[j]-=d;left-=d;
        assert(q>=0 && ex[i]>=0 && ey[j]>=0);
        px[i].mark(j,q>0);py[j].mark(i,q>0);
        needx.mark(i,ex[i]>0);needy.mark(j,ey[j]>0);
    }
    void edge(int i,int j){
        bool now=ok(X[i],Y[j]);
        adj[i].mark(j,now);
        rev[j].mark(i,now);
        if(!now && f[i*m+j])adjust(i,j,-f[i*m+j]);
    }
    void init(){
        cin>>n>>m>>capx>>capy>>ax>>bx>>Ax>>Bx;
        // A dummy last row absorbs unused control mass when needed.
        const bool partial=(n*capx!=m*capy);
        assert(0<n && n<C*64 && 0<m && m<C*64 && (partial||n*capx==m*capy));
        left=m*capy;
        f.resize(n*m);
        px.resize(n);py.resize(m);adj.resize(n);rev.resize(m);
        ex.assign(n,capx);ey.assign(m,capy);X.resize(n);Y.resize(m);
        if(partial){ex.back()=m*capy-(n-1)*capx;assert(ex.back()>0);}
        for(int a=0;a<2;a++){
            auto &g=a?Y:X;
            for(int i=0;i<(int)g.size();i++){
                Row&v=g[i];
                cin>>v.t>>v.v>>v.ut>>v.uv>>v.j>>v.id;
                assert(v.id<0 ? (partial && !a && i==n-1) : (v.t>=v.v && v.j==joint(!a,v.t,v.v)));
                (a?needy:needx).mark(i);
            }
        }
        assert(cin);
        for(int i=0;i<n;i++)for(int j=0;j<m;j++)edge(i,j);
        for(int i=0;i<n;i++){
            for(int j:adj[i].members()) {
                if(ex[i]==0)break;
                if(ey[j])adjust(i,j,min(ex[i],ey[j]));
            }
        }
        fillAll();
    }
    // Residual BFS. The finite cross-cell capacity can never bind.
    bool augment(){
        int parx[C*64],pary[C*64];
        int queue[C*64],end=0;
        Mask a=needx,b;
        for(int x:needx.members()){parx[x]=-1;queue[end++]=x;}
        for(int p=0;p<end;p++){
            int x=queue[p];
            for(int k=0;k<C;k++){
                uint64_t t=adj[x].a[k]&~b.a[k];
                b.a[k]|=t;
                while(t){
                    int y=k*64+__builtin_ctzll(t);t&=t-1;
                    pary[y]=x;
                    if(ey[y]){
                        int z=y,d=ey[y];
                        while(true){
                            int i=pary[z],j=parx[i];
                            if(j<0){d=min(d,ex[i]);break;}
                            d=min(d,f[i*m+j]);z=j;
                        }
                        int i=pary[y];
                        vector<pair<int,int>> path;
                        while(true){
                            path.push_back({i,y});
                            int j=parx[i];
                            if(j<0)break;
                            adjust(i,j,-d);
                            y=j;i=pary[y];
                        }
                        assert(d>0);
                        for(auto [r,c]:path)adjust(r,c,d);
                        return true;
                    }
                    for(int h=0;h<C;h++){
                        uint64_t u=py[y].a[h]&~a.a[h];a.a[h]|=u;
                        while(u){
                            int i=h*64+__builtin_ctzll(u);u&=u-1;
                            parx[i]=y;queue[end++]=i;
                        }
                    }
                }
            }
        }
        sx=a;sy=b;
        return false;
    }
    void fillAll(){while(left && augment()){}}
    void back(){
        ry=needy;rx=Mask{};
        vector<int> queue=needy.members();
        for(size_t p=0;p<queue.size();p++){
            int j=queue[p];
            for(int k=0;k<C;k++){
                uint64_t t=rev[j].a[k]&~rx.a[k];rx.a[k]|=t;
                while(t){
                    int i=k*64+__builtin_ctzll(t);t&=t-1;
                    for(int h=0;h<C;h++){
                        uint64_t v=px[i].a[h]&~ry.a[h];ry.a[h]|=v;
                        while(v){int c=h*64+__builtin_ctzll(v);v&=v-1;queue.push_back(c);}
                    }
                }
            }
        }
        assert(!ry.hits(sy) && !rx.hits(sx));
    }
    void swapRows(bool side,int i,int j) {
        auto&g=side?X:Y;
        swap(g[i].v,g[j].v);swap(g[i].uv,g[j].uv);swap(g[i].id,g[j].id);
        for(int h:{i,j}){
            g[h].j=joint(side,g[h].t,g[h].v);
            if(side){for(int k=0;k<m;k++)edge(h,k);}
            else{for(int k=0;k<n;k++)edge(k,h);}
        }
    }
    void record(string prefix){
        ofstream out(prefix+".txt");
        out<<left<<'\n';
        for(auto &w:X)out<<w.id<<" ";
        out<<'\n';
        for(auto &w:Y)out<<w.id<<" ";
        out<<'\n';
        for(int i=0;i<n;i++)for(int j:px[i].members())out<<i<<" "<<j<<" "<<f[i*m+j]<<"\n";
        assert(out.good());
    }
};

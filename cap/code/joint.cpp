#include "../../whole/code/residual.hpp"
// Coupled search. Each residual network has its own prices, capacities
// and match table. Only swaps preserving chronology and joint prices
// are allowed, and both linked populations stay common to all networks.
int main(int argc,char**argv){
    assert(argc==4);
    mt19937 rng(atoi(argv[1]));
    int L,limit=atoi(argv[2]);string pref=argv[3];
    cin>>L;assert(L>0 && L<=10);
    vector<Residual> g(L);
    vector<vector<int>> xs(L),ys(L);
    vector<int> bad;
    for(auto &p:g){p.init();cerr<<"initial deficiency "<<p.left<<" / "<<p.capx<<'\n';}
    auto score=[&](){
        int64_t s=0;
        for(auto &p:g)s+=p.left*(1000000LL/p.capx);
        return s;
    };
    auto record=[&](){
        for(int r=0;r<L;r++)g[r].record(pref+"-"+to_string(r));
    };
    auto show=[&](int i){
        cerr<<i<<" total "<<score()<<" by table";
        for(auto &p:g)cerr<<" "<<p.left;
        cerr<<'\n';
    };
    auto best=score();int accepts=0;
    bool changed=true;
    for(int iter=0;iter<limit && best>0;iter++){
        if(changed){
            bad.clear();
            for(int s=0;s<L;s++)if(g[s].left){
                auto &p=g[s];
                p.back();xs[s]=p.sx.members();ys[s]=p.ry.members();bad.push_back(s);
            }
            changed=false;
        }
        int s=bad[rng()%bad.size()];
        bool x=rng()%2;
        auto &a=x?g[s].X:g[s].Y;
        int size=(int)a.size()-(a.back().id<0);
        auto &menu=x?xs[s]:ys[s];
        int i=rng()%10==0?rng()%size:menu[rng()%menu.size()];
        int j=rng()%size;
        if(a[i].id<0 || a[i].v==a[j].v || a[i].t==a[j].t ||
            a[i].v>a[j].t || a[j].v>a[i].t)continue;
        if(a[i].j+a[j].j!=g[s].joint(x,a[i].t,a[j].v)+g[s].joint(x,a[j].t,a[i].v))continue;
        vector<Mask> sx(L),sy(L);
        for(int r=0;r<L;r++){
            auto &p=g[r];
            sx[r]=p.sx;sy[r]=p.sy;
            p.log.clear();p.save=true;p.swapRows(x,i,j);p.fillAll();p.save=false;
        }
        auto val=score();
        if(val<best || (val==best && rng()%6==0)){
            changed=true;accepts++;
            if(val<best){best=val;show(iter);}
        }else{
            for(int r=0;r<L;r++){
                auto &p=g[r];
                for(auto t=p.log.rbegin();t!=p.log.rend();++t)p.adjust(t->x,t->y,-t->d);
                p.swapRows(x,i,j);p.sx=sx[r];p.sy=sy[r];
            }
            assert(score()==best);
        }
    }
    show(-1);record();cerr<<"Accepted "<<accepts<<"\n";
}

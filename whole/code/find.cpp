#include "residual.hpp"
struct Search: Residual {
    void run(int seed,int limit,const string &prefix){
        rng.seed(seed);
        int accepted=0,best=left,stale=0,iter=0;
        vector<int> xs,ys;
        bool updated=true;
        cerr<<"start "<<left<<"\n";
        for(;iter<limit && left;iter++){
            if(updated){
                back();
                xs=sx.members();ys=ry.members();
                updated=false;
            }
            bool side=(rng()%2)==0;
            auto&g=side?X:Y;
            auto&list=side?xs:ys;
            int i=(rng()%8==0)?rng()%g.size():list[rng()%list.size()];
            int j=rng()%g.size();
            auto &a=g[i],&b=g[j];
            if(a.id<0 || b.id<0 || a.v==b.v || a.t==b.t || a.t<b.v || b.t<a.v)continue;
            if(a.j+b.j!=joint(side,a.t,b.v)+joint(side,b.t,a.v))continue;
            int old=left;log.clear();
            Mask s0=sx,s1=sy;
            save=true;swapRows(side,i,j);fillAll();save=false;
            if(left<old || (left==old && rng()%8==0)){
                updated=true;accepted++;
                if(left<best){
                    best=left;stale=iter;record(prefix);
                    cerr<<iter<<" switched "<<(side?'X':'Y')<<" "<<i<<" "<<j<<" left "<<left
                        <<" cut "<<xs.size()<<" "<<ys.size()<<" updates "<<accepted<<"\n";
                }
            }else{
                // Undo paths, restore adjacency and all flow on the old support.
                for(auto t=log.rbegin();t!=log.rend();t++)adjust(t->x,t->y,-t->d);
                sx=s0;sy=s1;
                swapRows(side,i,j);
                assert(left==old);
            }
            if(iter-stale>420000)break;
        }
        cerr<<"done "<<iter<<" best "<<best<<" updates "<<accepted<<"\n";
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    Search s;s.init();s.record(argv[3]);s.run(atoi(argv[1]),atoi(argv[2]),argv[3]);
}

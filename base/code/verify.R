# Independent exact checks. No Python functions used. All integer sums < 2^53.
options(warn=2,scipen=999)
arg <- commandArgs(trailingOnly=TRUE)
stopifnot(length(arg)==3, requireNamespace("jsonlite", quietly=TRUE))
dat <- read.csv(arg[1],stringsAsFactors=FALSE)
os <- read.csv(gzfile(arg[2]), check.names=FALSE)
OS <- os[os$Experiment=="daf2_age1_25C",]
sel <- dat[dat$archive=="O",]
stopifnot(identical(which(os$Experiment=="daf2_age1_25C"),sel$line-1L),
          all(round(OS$expansion*1e6)==sel$T),
          all(round(OS$slow_age*1e6)==sel$V),
          all(round(OS$movement_cessation*1e6)==sel$movement),
          all((OS$group=="QZ120")==(sel$arm=="X")))
root <- arg[3]
readTab <- function(k) read.csv(file.path(root,k),stringsAsFactors=FALSE)
res <- readTab('optima.csv')
sc <- readTab('separate.csv')
ind <- readTab('summary.csv')
frac <- function(x){
  part <- as.numeric(strsplit(as.character(x),"/",fixed=TRUE)[[1]])
  if(length(part)==1)c(part,1) else part
}
match_rational <- function(z,num,den){
  f <- frac(z)
  stopifnot(abs(num*f[2])<2^53,abs(den*f[1])<2^53,num*f[2]==den*f[1])
}
witness <- function(tag,mode) jsonlite::fromJSON(file.path(root,'witness',paste0(tag,'_',mode,'.json')))
paired <- function(tag,arm){
  r <- dat[dat$archive==substr(tag,1,1)&dat$arm==arm,]
  if (tag=="Opos") r <- subset(r,V>0)
  if (tag=="Ostill"){
    r <- subset(r,movement>=V & movement<=T)
    r$T <- r$movement
  }
  if(!startsWith(tag,'Sall')) r <- subset(r,flagged==0)
  if(tag %in% c('S','O','Opos','Ostill')) r <- subset(r,V>=0)
  if (startsWith(tag,"S") && tag!="S"){
    fill <- endsWith(tag,"hi")== (arm=="X")
    r[r$flagged==1,c("T","V")] <- if(fill)1e9 else 0
    mr <- r$V<0
    r$V[mr] <- if(fill)r$T[mr] else 0
  }
  cbind(T=as.numeric(r$T),V=as.numeric(r$V))
}
relink <- function(x,rule) {
  if(rule=='rows') return(x)
  if(rule!='order') return(cbind(T=sort(x[,1]),V=sort(x[,2],decreasing=(rule=='free'))))
  # Choose the earliest eligible remaining death, processing V from largest down.
  t <- sort(x[,1])
  v <- sort(x[,2],decreasing=TRUE)
  o <- rep(NA_real_,length(t))
  for(b in v){
    j <- which(is.na(o)&t>=b)[1]
    stopifnot(!is.na(j))
    o[j] <- b
  }
  cbind(T=t,V=o)
}
big <- function(a,b) (a-b>=1e6)&(10*a>=11*b)
pairScore <- function(x,y) outer(x,y,function(a,b) 1*big(a,b)-1*big(b,a))
check <- function(w,z,ref){
  r <- w$plan[,1]+1
  s <- w$plan[,2]+1
  wgt <- as.double(w$plan[,3])
  den <- as.double(w$total)
  n <- nrow(z)
  m <- ncol(z)
  stopifnot(sum(wgt)==den,all(wgt>0),all(wgt==round(wgt)),
            all(r>=1 & r<=n),all(s>=1 & s<=m),length(w$u)==n,length(w$v)==m)
  a <- rowsum(wgt,r)
  b <- rowsum(wgt,s)
  stopifnot(nrow(a)==n,nrow(b)==m,all(n*a==den),all(m*b==den))
  num <- sum(z[cbind(r,s)]*wgt)
  stopifnot(all(outer(w$u,w$v,"+")<=z),
    num==(den/n)*sum(w$u)+(den/m)*sum(w$v))
  match_rational(ref,num,den)
}
for(idx in seq_len(nrow(res))) {
  row <- res[idx,]
  tag <- row$study
  mode <- row$rule
  x <- relink(paired(tag,"X"),mode)
  y <- relink(paired(tag,"Y"),mode)
  n <- nrow(x)
  m <- nrow(y)
  stopifnot(n==row$n,m==row$m)
  Tscore <- pairScore(x[,1],y[,1])
  Vscore <- pairScore(x[,2],y[,2])
  z <- pmin(Tscore,Vscore)
  w <- witness(tag,mode)
  check(w$net,z,row$B)
  check(w$win,pmax(z,0),row$W)
  a <- c(row$a_t,row$a_v)
  b <- c(row$b_t,row$b_v)
  stopifnot(all(a<=b))
  xx <- function(at) sum(x[,1]>=at[1]&x[,2]>=at[2])
  H <- function(at) !big(y[,1],at[1]) & !big(y[,2],at[2])
  J <- H(a)&big(b[1],y[,1])&big(b[2],y[,2])
  stopifnot(xx(a)==row$A,xx(b)==row$Bcount,sum(J)==row$J,sum(H(b))==row$H)
  match_rational(row$B,(xx(a)+xx(b))*m+(sum(J)+sum(H(b)))*n-3*n*m,n*m)
  if (mode=='rows') {
    j <- ind[ind$study==tag,]
    match_rational(j$independent,sum(z),n*m)
    match_rational(j$independentWin,sum(z==1),n*m)
    for(key in c("T","V")){
      f <- sc[sc$study==tag&sc$endpoint==key,]
      if(nrow(f)){
        mat <- if(key=="T") Tscore else Vscore
        wt <- witness(tag,key)
        check(wt$net,mat,f$B)
        check(wt$negLoss,pmin(mat,0),paste0("-",f$maxLoss))
        check(wt$win,pmax(mat,0),f$minWin)
      }
    }
  }
  cat(tag,mode,"OK",row$B,row$W,"\n")
}
stopifnot(nrow(res)==17,nrow(sc)==6)
cat("Verified",2*nrow(res)+3*nrow(sc),"primal/dual certificates and",nrow(res),"rectangular witnesses.\n")

# Preserve block order in the source and reconstruct the feasible opposite
# linkage using increasing T, taking the latest eligible V at each step.
inBlocks <- function(arm,unit){
  g <- dat[dat$archive=="O"&dat$arm==arm,]
  out <- lapply(unique(g[[unit]]),function(k){
    r <- g[g[[unit]]==k,]
    t <- sort(as.numeric(r$T))
    v <- sort(as.numeric(r$V))
    a <- vector("numeric",length(t))
    for(i in seq_along(t)){
      j <- max(which(v<=t[i]))
      a[i] <- v[j]
      v <- v[-j]
    }
    # Match the certificate indices (descending V and then ascending T).
    cbind(T=t,V=a)[order(-a,t),,drop=FALSE]
  })
  do.call(rbind,out)
}
nets <- readTab("network.csv")
for (unit in c('device','plate')){
  a <- inBlocks("X",unit)
  b <- inBlocks("Y",unit)
  f <- jsonlite::fromJSON(file.path(root,'rank',paste0(unit,'.json')))
  s <- pmin(pairScore(a[,1],b[,1]),pairScore(a[,2],b[,2]))
  check(f,s,nets$value[nets$study=='O'&nets$blocks==unit])
  cat(unit,"block lower OK\n")
}
# The stress calculations use 84 ticks per microday. Reproduce every edge
# on either side and at contact using nonoverflowing integer arithmetic in doubles.
linkedStress <- function(tag,mode,arm){
  if(mode=="plate")return(inBlocks(arm,"plate"))
  x <- paired(tag,arm)
  if(mode!='order')return(relink(x,mode))
  z <- relink(x,'order')
  z[order(z[,1],-z[,2]),,drop=FALSE]
}
limits <- readTab('limits.csv')
for(j in seq_len(nrow(limits))){
  r <- limits[j,]
  law <- function(side)84*linkedStress(r$study,r$rule,side)
  x <- law("X")
  y <- law("Y")
  wit <- jsonlite::fromJSON(file.path(root,'stress',paste0(r$study,'_',r$rule,'.json')))
  stopifnot(r$ticks%%2==0, r$direction==if(substr(r$study,1,1)=='O') -1 else 1)
  match_rational(r$days,r$ticks,84e6)
  match_rational(r$hours,24*r$ticks,84e6)
  fn <- function(a,b) {
    win <- function(v,w) (v-w>=84e6)&(10*v>=11*w)
    outer(a,b,function(v,w)1*win(v,w)-1*win(w,v))
  }
  for(k in 1:3){
    dx <- r$direction*(r$ticks+k-2)
    tx <- pmax(x+dx,0)
    ty <- pmax(y-dx,0)
    mat <- pmin(fn(tx[,1],ty[,1]),fn(tx[,2],ty[,2]))
    key <- c('left','at','right')[k]
    check(wit[[key]],mat,r[[key]])
  }
  stopifnot(r$direction*frac(r$left)[1]<0,r$direction*frac(r$right)[1]>=0)
  cat(r$study,r$rule,"timing OK",r$hours,"\n")
}
stopifnot(nrow(limits)==9)
cat('Additional 2 block and 27 timing certificates verified.\n')

agg <- readTab("aggregation.csv")
exact_total <- 0
pair_mat <- function(x,y){
  t <- pairScore(x[,1],y[,1])
  v <- pairScore(x[,2],y[,2])
  list(T=t,V=v,net=pmin(t,v),sum=t+v,gap=abs(t-v))
}
for(i in seq_len(nrow(agg))){
  r <- agg[i,]
  tag <- r$study
  if (r$variable=="Y" && r$rule=="rows"){
    prev <- agg[agg$study==tag & agg$variable=="X" & agg$rule=="rows",]
    stopifnot(prev$min==r$min,prev$mean==r$mean)
    next
  }
  key <- if(r$rule=='rows')paste0(tag,'_base') else paste(tag,r$variable,r$rule,sep='_')
  f <- jsonlite::fromJSON(file.path(root,'aggregation',paste0(key,'.json')))
  side <- function(g) linkedStress(tag,if(g==r$variable)r$rule else "rows",g)
  a <- pair_mat(side("X"),side("Y"))
  check(f$net,a$net,r$min)
  mval <- frac(r$mean)
  check(f$twiceMean,a$sum,paste0(2*mval[1],"/",mval[2]))
  exact_total <- exact_total+2
}
stopifnot(exact_total==20)
cat('Verified 20 additional comparison certificates for changes in one arm.\n')
atVal <- function(v) {p <- frac(v); p[1]/p[2]}
mass <- function(w,mat){
  f <- w$plan
  sum(mat[cbind(f[,1]+1,f[,2]+1)]*as.numeric(f[,3]))
}
 both <- jsonlite::fromJSON(file.path(root,"switch.json"))
curve <- readTab("path.csv")
knots <- 0
segments <- 0
for(tag in c("O","S")){
  x <- paired(tag,"X")
  y <- paired(tag,"Y")
  sets <- pair_mat(x,y)
  u <- both[[tag]]
  Z <- u$pairs
  cells <- matrix(0,nrow=3,ncol=3)
  signs <- -1:1
  denom <- u$common$T$total
  for(a in seq_len(nrow(Z))){
    h <- frac(Z[a,3])
    stopifnot((denom*h[1])%%h[2]==0)
    cells[as.numeric(Z[a,1])+2,as.numeric(Z[a,2])+2] <- denom*h[1]/h[2]
  }
  stopifnot(all(cells>=0), sum(cells)==denom)
  for(key in c("T","V")){
    plan <- u$common[[key]]
    price <- sets[[key]]
    axis <- sc[sc$study==tag&sc$endpoint==key,]
    stopifnot(plan$total==denom)
    cnt <- vapply(signs,function(a)mass(plan,price==a),numeric(1))
    stopifnot(all(cnt==if(key=='T')rowSums(cells) else colSums(cells)))
    match_rational(axis$maxLoss,cnt[1],denom)
    match_rational(axis$B,cnt[3]-cnt[1],denom)
    check(plan,price+pmin(price,0),paste0(cnt[3]-2*cnt[1],"/",denom))
  }
  vn <- sum(cells*outer(signs,signs,pmin))
  vm <- sum(cells*outer(signs,signs,"+"))
  match_rational(u$free_low,vn,denom)
  match_rational(u$free_mean,vm,2*denom)
  match_rational(res$B[res$study==tag&res$rule=='free'],vn,denom)
  if(tag=="S"){
    match_rational(u$free_root,-2*vn,vm-2*vn)
    p <- frac(u$linked$root)
    cost <- (2*p[2])*sets$net + p[1]*sets$gap
    f <- u$linked$witness
    check(f,cost,"0")
    stopifnot(mass(f,sets$gap)>0)
    cat('Checked scores for free linkage, common plans and both switch points.\n')
  }
  parts <- curve[curve$study==tag,]
  stopifnot(parts$left[1]=="0",tail(parts$right,1)=="1")
  for(j in seq_len(nrow(parts))){
    r <- parts[j,]
    stopifnot(r$part==j-1,atVal(r$left)<atVal(r$right))
    if(j>1)stopifnot(parts$right[j-1]==r$left,parts$vright[j-1]==r$vleft,
                     atVal(parts$slope[j-1])>atVal(r$slope))
    plan <- jsonlite::fromJSON(file.path(root,'path',paste0(tag,'_L',j-1,'.json')))
    stopifnot(all(plan[,3]>0),all(plan[,3]==round(plan[,3])),sum(plan[,3])==denom)
    sums <- function(col,n) {
      a <- rowsum(1.0*plan[,3],plan[,col])
      stopifnot(nrow(a)==n,all(n*a==denom))
    }
    sums(1,nrow(x));sums(2,nrow(y))
    stopifnot(all(plan[,1]>=0 & plan[,1]<nrow(x)), all(plan[,2]>=0 & plan[,2]<nrow(y)))
    f <- list(plan=plan)
    b <- mass(f,sets$net)
    g <- mass(f,sets$gap)
    match_rational(r$intercept,b,denom)
    match_rational(r$slope,g,2*denom)
    segments <- segments+1
    for(h in 0:1){
      px <- frac(if(h==0)r$left else r$right)
      result <- if(h==0)r$vleft else r$vright
      cost <- 2*px[2]*sets$net + px[1]*sets$gap
      achieved <- 2*px[2]*b+px[1]*g
      match_rational(result,achieved,2*px[2]*denom)
      if(h==0 || j==nrow(parts)){
        node <- jsonlite::fromJSON(file.path(root,'path',paste0(tag,'_K',r$part+h,'.json')))
        check(node,cost,paste0(achieved,"/",denom))
        knots <- knots+1
      }
    }
  }
}
stopifnot(knots==8,segments==6)
cat("Verified 114 primal-dual pairs in total and",segments,"continuous path pieces from",knots,"vertices.\n")

for (tag in c("O","S")){
  x <- paired(tag,"X")
  y <- paired(tag,"Y")
  data <- list(x[,1],x[,2],y[,1],y[,2])
  q <- jsonlite::fromJSON(file.path(root,"chronology",paste0(tag,".json")),simplifyVector=FALSE)
  N <- as.double(q$total)
  stopifnot(length(q$groups)==9)
  z <- do.call(rbind,lapply(q$groups,function(g){
    if(length(g)) do.call(rbind,lapply(g,unlist)) else NULL
  }))
  v <- z[,5]
  stopifnot(ncol(z)==5,all(v>0),sum(v)==N,all(z==round(z)))
  vals <- lapply(1:4,function(k){
     dates <- data[[k]]
     keys <- sort(unique(dates))
     index <- z[,k]+1
     stopifnot(all(index>=1 & index<=length(keys)))
     counts <- rowsum(as.double(v),index,reorder=TRUE)
     stopifnot(nrow(counts)==length(keys))
     stopifnot(all(counts*length(dates)==N*tabulate(match(dates,keys),nbins=length(keys))))
     keys[index]
  })
  stopifnot(all(vals[[2]]<=vals[[1]]),all(vals[[4]]<=vals[[3]]))
  signs <- function(a,b) 1*big(a,b)-1*big(b,a)
  t <- signs(vals[[1]],vals[[3]])
  m <- signs(vals[[2]],vals[[4]])
  stopifnot(all(3*(t+1)+(m+1)==rep(0:8,times=vapply(q$groups,length,integer(1)))))
  match_rational(sc$B[sc$study==tag&sc$endpoint=="T"],sum(v*t),N)
  match_rational(sc$B[sc$study==tag&sc$endpoint=="V"],sum(v*m),N)
  num <- sum(v*pmin(t,m))
  match_rational(res$B[res$study==tag&res$rule=="order"],num,N)
  if(tag=="S")match_rational("288978/312985",-2*num,sum(v*(t+m))-2*num)
  cat(tag,"chronological plan with",nrow(z),"support entries reproduces all four margins and all three minima.\n")
}

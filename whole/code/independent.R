# Checks from raw source fields, without importing any optimization routine.
# No packages beyond base R. Exact integer-valued doubles are sufficient here.
options(scipen=999,warn=2)
arg <- commandArgs(trailingOnly=TRUE)
stopifnot(length(arg)==3)
base <- arg[1]
S <- read.csv(arg[2],na.strings='NA')
Oall <- read.csv(gzfile(arg[3]),check.names=FALSE)
idx <- which(Oall$Experiment=='daf2_age1_25C')
O <- data.frame(line=idx+1L, strain=Oall$group[idx],T=Oall$expansion[idx],
                V=Oall$slow_age[idx], flag=Oall$Censored[idx])
stopifnot(nrow(S)==3258, sum(S$flag==1)==1320, sum(S$flag==0 & is.na(S$V))==39)
stopifnot(nrow(O)==1825, all(O$flag==0), length(unique(Oall$e_wrm))==23585)
S <- S[S$flag==0 & !is.na(S$V),]
sources <- list(S=S,O=O)
source_rows <- function(study,s){
  tab <- sources[[study]]
  name <- if(study=='O') c('QZ120','wildtype live 25') else c('e1368','N2')
  d <- tab[tab$strain==name[if(s=='X')1 else 2],]
  stopifnot(all(d$V<=d$T),anyDuplicated(d$line)==0)
  d$V <- round(1e6*d$V)
  d$T <- round(1e6*d$T)
  d
}
# Extract optimal one-dimensional signed margins by enumerating every pair of cuts.
# Independently compute the four joint counts by greedy relinking from largest V down.
threshold <- function(t)pmax(10*(t+1e6),11*t)
signum <- function(x,y)1*(10*x>=threshold(y))-1*(10*y>=threshold(x))
one <- function(x,y,u,v) {
  a <- sort(unique(x))
  n <- length(x)
  m <- length(y)
  top <- u*(n-findInterval(a-1,sort(x)))
  safe <- v*findInterval(threshold(a)-1,10*sort(y))
  wins <- v*findInterval(10*a,sort(threshold(y)))
  best <- -Inf
  for (j in seq_along(a)){
      prior <- seq_len(j)
      # Restrict top potential to 1. The extra unmatched row takes price zero.
      bound <- top[j]+safe[j]+max(top[prior]+pmin(safe[prior],wins[j]))
      if(bound>best)best <- bound
  }
  best-u*n-2*v*m
}
extreme <- function(d) {
    t <- sort(d$T)
    v <- sort(d$V,decreasing=TRUE)
    target <- numeric(length(t))
    for(i in seq_along(v)) {
        j <- which(t>=v[i])[1]
        stopifnot(!is.na(j))
        target[i] <- t[j]
        t <- t[-j]
    }
    cbind(target,v)
}
joint <- function(x,y,u,v,cuts){
  a <- cuts[1:2]; b <- cuts[3:4]
  ax <- rowSums(sweep(x,2,a,">="))==2
  bx <- rowSums(sweep(x,2,b,">="))==2
  ya <- rowSums(sweep(y*10,2,threshold(a),"<"))==2
  yb <- rowSums(sweep(y*10,2,threshold(b),"<"))==2
  ok <- rowSums(sweep(matrix(threshold(y),ncol=2),2,10*b,"<="))==2
  rx <- 1*ax+1*bx-1
  ry <- 1*(ya & ok)+1*yb-2
  # No silent integer overflow. Directly check all score cells in the extreme pair arrays.
  mat <- pmin(outer(x[,1],y[,1],signum),outer(x[,2],y[,2],signum))
  stopifnot(all(outer(rx,ry,"+")<=mat),max(ry)<=0)
  sum(rx)*u+sum(ry)*v
}
cuts <- list(S_full=c(31331308,30682789,39664641,38331308),
     S_inject=c(31365845,30682789,39664641,38331308),
     O_full=c(8812500,6437480,10812510,8395880),
     O_inject=c(8812500,6437480,10812510,8437470))
gcd2 <- function(a,b){while(b!=0){v<-a%%b;a<-b;b<-v};a}
for(k in names(cuts)){
    tag <- substr(k,1,1)
    X <- source_rows(tag,"X"); Y <- source_rows(tag,"Y")
    n <- nrow(X);m <- nrow(Y)
    stopifnot(c(n,m)==if(tag=='O')c(906,919) else c(768,1131))
    full <- endsWith(k,'full')
    u <- if(full)m/gcd2(m,n) else 1
    v <- if(full)n/gcd2(m,n) else 1
    calc <- c(one(X$T,Y$T,u,v),one(X$V,Y$V,u,v),
            joint(extreme(X),extreme(Y),u,v,cuts[[k]]))
    namesNow <- if(tag=='S') c(k,paste0(k,'_alt')) else k
    if(full) namesNow <- c(namesNow,paste0(k,'_support'))
    for(z in namesNow){
        f <- function(nm)read.csv(file.path(base,z,paste0(nm,'.csv')))
        l <- f('links')
        merge_side <- function(arm,raw){
            r <- l[l$arm==arm,]
            stopifnot(nrow(r)==nrow(raw),
                      identical(sort(raw$line),sort(r$T_line)),
                      identical(sort(raw$line),sort(r$V_line)))
            t <- raw$T[match(r$T_line,raw$line)]
            a <- raw$V[match(r$V_line,raw$line)]
            stopifnot(all(a<=t))
            data.frame(line=r$T_line,T=t,V=a)
        }
        x <- merge_side('X',X);y <- merge_side('Y',Y)
        p <- f('pairs')
        w <- as.double(p$weight)
        i <- match(p$X_line,x$line);j <- match(p$Y_line,y$line)
        stopifnot(all(w>0),all(w==round(w)),sum(w)==n*u,
                 all(!is.na(i)),all(!is.na(j)),anyDuplicated(i*m+j)==0)
        rs <- rowsum(w,i);cs <- rowsum(w,j)
        stopifnot(nrow(rs)==n,all(rs==u),all(cs==v),nrow(cs)==if(full)m else n)
        sgT <- signum(x$T[i],y$T[j])
        sgV <- signum(x$V[i],y$V[j])
        obs <- c(sum(sgT*w),sum(sgV*w),sum(pmin(sgT,sgV)*w))
        stopifnot(all(obs==calc))
        A <- 2*obs[3]
        B <- obs[1]+obs[2]-A
        if(k=='S_full')stopifnot(A*312985+288978*B==0, B>0)
        if(k=='S_inject')stopifnot(A==-1022,B==862,A+B<0)
        if(tag=='O')stopifnot(A>0,B>0)
        cat(z,'arm sizes',n,m,'matched totals',obs,'denominator',n*u,'OK\n')
        filename <- file.path(base,z,'rounds.csv.gz')
        if(file.exists(filename)){
            allpairs <- as.matrix(read.csv(gzfile(filename),header=FALSE))
            keys <- as.numeric(allpairs[1,-1])
            stopifnot(identical(sort(keys),sort(as.double(x$line))))
            matchings <- matrix(as.numeric(allpairs[-1,-1]),ncol=n)
            stopifnot(nrow(matchings)==u,all(apply(matchings,1,anyDuplicated)==0))
            paired <- (rep(match(keys,x$line),each=u)-1)*m+match(matchings,y$line)
            slots <- match(paired,(i-1)*m+j)
            stopifnot(!anyNA(slots),all(tabulate(slots,nbins=length(w))==w))
            cat('Checked all',u,'one-use matchings against edge multiplicities.\n')
        }
    }
}
cat('PASS independent R, both sources and both weighting conventions\n')

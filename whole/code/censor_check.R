# Direct R check of the six conditional sensitivity optima, using the independent
# workbook read. All integer products bounded by 2^53.
options(warn=2)
a <- commandArgs(trailingOnly=TRUE)
d <- read.csv(a[2],na.strings='NA')
d$T <- round(as.double(d$T)*1e6)
d$V <- round(as.double(d$V)*1e6)
stopifnot(nrow(d)==3258,all(d$T[d$flag==1]==d$V[d$flag==1]),all(d$T<80e6))
tab <- read.csv(file.path(a[1],"sensitivity.csv"))
sgn <- function(u,v) 1*(u>=v+1e6 & 10*u>=11*v) - 1*(v>=u+1e6 & 10*v>=11*u)
for (j in seq_len(nrow(tab))){
    r <- tab[j,]
    fill <- function(arm){
       z <- d[d$strain==arm,]
       fav <- (arm=='e1368')==startsWith(r$case,'high')
       miss <- is.na(z$V)
       z$V[miss] <- if(fav)z$T[miss]else 0
       if(fav){
           ix <- which(z$flag==1)
           z$T[ix] <- 100e6
           idx <- head(ix[order(z$V[ix],z$line[ix])],r$k)
           z$V[idx] <- 100e6
       }
       stopifnot(all(z$V<=z$T))
       z
    }
    X <- fill('e1368');Y <- fill('N2')
    w <- jsonlite::fromJSON(file.path(a[1],paste0(r$case,'.json')))
    V <- pmin(outer(X$T,Y$T,sgn),outer(X$V,Y$V,sgn))
    stopifnot(all(V>=outer(w$u,w$v,"+")))
    q <- w$plan
    u <- q[,1]+1
    v <- q[,2]+1
    h <- as.double(q[,3])
    stopifnot(all(h==round(h)&h>0),sum(h)==w$total,all(u>=1&u<=nrow(X)),all(v>=1&v<=nrow(Y)),
       nrow(rowsum(h,u))==nrow(X),nrow(rowsum(h,v))==nrow(Y),all(rowsum(h,u)*nrow(X)==w$total),
       all(rowsum(h,v)*nrow(Y)==w$total))
    num <- sum(h*V[cbind(u,v)])
    den <- w$total
    stopifnot(num==den/nrow(X)*sum(w$u)+den/nrow(Y)*sum(w$v))
    p <- as.numeric(strsplit(r$net,"/",fixed=TRUE)[[1]])
    if(length(p)==1)p <- c(p,1)
    stopifnot(num*p[2]==den*p[1])
    cat(r$case,r$net,'OK\n')
}
stopifnot(sum(d$strain=='e1368' & d$flag==1 & d$V<24719954)==350)
cat('First positive at',min(which((0:350)*223>63329))-1,'under favorable movement release\n')

# Recompute all seven match totals from Statzer's inclusive workbook export.
# Only integer-valued doubles are used before the SRS probability check.
options(warn=2)
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==2)
root <- args[1]
s <- read.csv(args[2],na.strings='NA')
d <- s[s$flag==0 & !is.na(s$V),]
d$T <- round(d$T*1e6)
d$V <- round(d$V*1e6)
stopifnot(nrow(d)==1899,anyDuplicated(d$line)==0,all(d$V<=d$T))
x <- d[d$strain=='e1368',]
y <- d[d$strain=='N2',]
n <- nrow(x)
m <- nrow(y)
stopifnot(n==768,m==1131)
g <- function(z)pmax(10*(z+1e6),11*z)
sgn <- function(a,b)as.numeric(10*a>=g(b))-as.numeric(10*b>=g(a))
scalar <- function(A,B,a,b){
  j <- 10*B<g(a) & g(B)<=10*b
  h <- 10*B<g(b)
  list(intercept=sum(A>=a)+sum(A>=b)-n,price=j+h-2)
}
t <- scalar(x$T,y$T,32824120,39664641)
v0 <- scalar(x$V,y$V,25407454,30682789)
v1 <- scalar(x$V,y$V,26261678,31740787)
v2 <- scalar(x$V,y$V,25057789,30261678)
stopifnot(t$intercept==342,sum(t$price)==-334,
          v0$intercept==233,sum(v0$price)==-419,
          v1$intercept==186,sum(v1$price)==-356,
          v2$intercept==253,sum(v2$price)==-452)
# Independent reversal of the greedy construction replaces the two list subtractions.
ordered <- function(z) {
  t <- sort(z$T)
  v <- sort(z$V,decreasing=TRUE)
  out <- numeric(nrow(z))
  for (k in seq_along(v)) {
    i <- which(t>=v[k])[1]
    out[k] <- t[i]
    t <- t[-i]
  }
  data.frame(T=out,V=v)
}
a <- c(31331308,30682789)
b <- c(39664641,38331308)
ox <- ordered(x)
oy <- ordered(y)
jprice <- function(z) {
  ja <- 10*z$T<g(a[1]) & 10*z$V<g(a[2]) & g(z$T)<=10*b[1] & g(z$V)<=10*b[2]
  hb <- 10*z$T<g(b[1]) & 10*z$V<g(b[2])
  ja+hb-2
}
iprice <- function(z)(z$T>=a[1]&z$V>=a[2])+(z$T>=b[1]&z$V>=b[2])-1
stopifnot(sum(iprice(ox))== -113,sum(jprice(oy))== -398)
check <- function(folder,file,r,k,q=NA){
  w <- read.csv(file.path(root,folder,'links.csv'))
  make <- function(z,arm) {
    f <- w[w$arm==arm,]
    stopifnot(identical(sort(f$T_line),sort(z$line)),identical(sort(f$V_line),sort(z$line)))
    z$V <- z$V[match(f$V_line[match(z$line,f$T_line)],z$line)]
    stopifnot(all(z$V<=z$T))
    z
  }
  X <- make(x,'X')
  Y <- make(y,'Y')
  stopifnot(sum(iprice(X))== -113,sum(jprice(Y))== -398)
  f <- read.csv(file.path(root,folder,paste0(file,'.csv')))
  i <- match(f$X_line,X$line)
  j <- match(f$Y_line,Y$line)
  w <- as.numeric(f$weight)
  stopifnot(!anyNA(i),!anyNA(j),all(w>0),all(w==round(w)),max(w)<=r,
            !anyDuplicated(data.frame(i,j)),sum(w)==r*n,all(tapply(w,i,sum)==r),
            length(unique(i))==n,all(tapply(w,j,sum)<=k))
  if(!is.na(q)){
    stopifnot(length(unique(j))==q,all(tapply(w,j,sum)==k),q*k==n*r)
    missed <- setdiff(y$line,Y$line[j])
    wanted <- if(q==1130)427 else y$line[order(y$T,y$V,y$line)][seq_len(m-q)]
    tab <- read.csv(file.path(root,folder,'links.csv'))
    sub <- tab[tab$arm=='Y' & tab$T_line%in%missed,]
    stopifnot(setequal(missed,wanted),all(sub$T_line==sub$V_line))
  }
  a <- sgn(X$T[i],Y$T[j])
  b <- sgn(X$V[i],Y$V[j])
  totals <- c(sum(w*a),sum(w*b),sum(w*pmin(a,b)))
  expected <- c(342*r-334*k,max(233*r-419*k,186*r-356*k),-113*r-398*k)
  stopifnot(all(expected==totals))
  cat(folder,file,totals,'\n')
}
check('low','left',377,256,1131)
check('low','right',63,47)
check('mid','left',63,47)
check('mid','right',13,11)
check('low','keep1130',565,384,1130)
check('keep1004','pairs',251,192,1004)
check('keep1003','pairs',1003,768,1003)
z <- v2$price-v0$price
u <- v1$price-v0$price
stopifnot(all(z%in%c(-1,0)),all(u%in%c(0,1)),all(z*u==0),sum(z)== -33,sum(u)==63)
# Condition on the second band first. This is a numeric cross-check only.
delta <- 0
for(j in 0:63) {
  i <- 0:33
  pi <- dhyper(i,33,m-96,n-j)
  delta <- delta+dhyper(j,63,m-63,n)*sum(pi*pmax(0,20-i,j-47))
}
lower <- (-288978+312985*.923)/579072+.923*delta/(2*n)
stopifnot(abs(delta-0.44189548171238)<1e-11,lower>0.0001052)
cat('PASS independent R. Inclusion caps, 7 tables and SRS check, delta',format(delta,digits=14),'\n')

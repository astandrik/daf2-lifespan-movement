# Independent check at the recorded-pair mean cutoff. Standard R only.
options(warn=2)
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==2)
folder <- args[1]
d <- read.csv(args[2],na.strings='NA')
d <- d[d$flag==0 & !is.na(d$V),]
d$T <- round(1e6*d$T)
d$V <- round(1e6*d$V)
x <- d[d$strain=='e1368',]
y <- d[d$strain=='N2',]
stopifnot(nrow(x)==768,nrow(y)==1131,all(d$V<=d$T))
cost <- function(t,u){
    win <- function(s,r) (s-r)>=pmax(1e6,r/10)
    outer(t,u,function(a,b)as.numeric(win(a,b))-as.numeric(win(b,a)))
}
c <- cost(x$T,y$T)+cost(x$V,y$V)
price <- read.csv(file.path(folder,'prices.csv'))
lookup <- function(g,s){
    rows <- price[price$arm==s,]
    stopifnot(identical(sort(g$line),sort(rows$line)))
    rows$price[match(g$line,rows$line)]
}
a <- lookup(x,'X')
b <- lookup(y,'Y')
stopifnot(sum(a)==580,sum(b)== -741,all(b<=0),all(outer(a,b,'+')<=c))
test <- function(key,rows,cap,q,num){
   table <- read.csv(file.path(folder,paste0(key,'.csv')))
   i <- match(table$X_line,x$line)
   j <- match(table$Y_line,y$line)
   w <- table$weight
   stopifnot(!anyNA(i),!anyNA(j),all(w>0),all(w==round(w)),all(tapply(w,i,sum)==rows),
             length(unique(i))==768,all(tapply(w,j,sum)<=cap))
   if(q>0)stopifnot(length(unique(j))==q,rows*768==q*cap,
            setequal(unique(j),tail(order(y$T,y$V,y$line),q)))
   z <- sum(c[cbind(i,j)]*w)
   stopifnot(z==num,z==580*rows-741*cap)
   cat(key,z,2*768*rows,'\n')
}
test('outer',115,88,0,1492)
test('zero',741,580,0,0)
test('q981',327,256,981,-36)
test('q982',491,384,982,236)
cat('PASS recorded pairs, all dual cells and four assignment tables\n')

import Blend
import Prices
import Seven
import Link

open Blend Prices

example (p q t v c : Int) (hp : 0 ≤ p) (hq : p ≤ q)
    (ht : 43430 ≤ t) (hv : -19423 ≤ v) (hc : -144489 ≤ c) :
    312985 * p - 288978 * q ≤ (2*(q-p))*c + p*(t+v) := by
  rw [← primary p q]
  exact monotone p q t v c _ _ _ hp hq ht hv hc

example (p q : Int) (hq : 0 < q) (hpq : p ≤ q) :
    (2*(q-p))*(-511) + p*(8+(-168)) < 0 := (once p q hq hpq).2

example (r k : Nat) (h : r > 0) (hb : 768*r = 1131*k) :
    r ≥ 377 ∧ 377 ∣ r ∧ 256 ∣ k := balanced r k h hb

example (rs : List (Int × Int)) (h : ∀ r ∈ rs, -768 ≤ r.1 ∧ r.1 ≤ 768)
    (hn : (rs.map Prod.fst).sum ≠ 0)
    (hz : (rs.map (fun r ↦ 24007*r.1 + 144489*r.2)).sum = 0) :
    (∃ r ∈ rs, 24007*r.1 + 144489*r.2 < 0) ∧
    (∃ r ∈ rs, 24007*r.1 + 144489*r.2 > 0) :=
  signChange rs h hn hz

example (x y a b : Pair) (h : b.1 ≥ a.1 ∧ b.2 ≥ a.2) :
    row x a b + col y a b ≤ min (score x.1 y.1) (score x.2 y.2) :=
  price x y a b h

example (a b : Pair) (h : ge b a) (es : List Match) :
    (es.map (credit a b)).sum + (es.map (fun e ↦ col e.2 a b)).sum ≤
       (es.map paid).sum := atoms a b h es

example (t v z : Int) (L H : Prop) [Decidable L] [Decidable H]
    (hv : v ≤ t) (ht : t < z → L) :
    bit (t < z) - bit (v < z ∧ ¬H) ≤ bit (L ∧ H) := yCut t v z L H hv ht

example (x a : Pair) (h : x.2 ≤ x.1) :
    bit (x.2 ≥ a.2) - bit (a.2 ≤ x.1 ∧ x.1 < a.1) ≤ bit (ge x a) := xCut x a h

example (i j : Seven.X) (s t : Seven.Y) (h : Seven.vX j ≤ Seven.tX i)
    (k : Seven.vY t ≤ Seven.tY s) :
    Seven.lower Seven.lowB i j s t ≤ Seven.C i j s t + 2*Seven.S i j s t :=
  (Seven.point i j s t h k).2.2.2

example (p c s : Int) (h : p = 0 ∨ p = 4)
    (a : Seven.total Seven.lowA p ≤ c + 2*s) (b : Seven.total Seven.lowB p ≤ c + 2*s) :
    -3 ≤ c + 2*s := Seven.unsplit p c s h a b

example (m n c s : Int) (hm : m ≤ n) (hn : 4*n ≤ 5*m)
    (a : 1 ≤ s) (b : -3 ≤ c + 2*s) :
    -10*n + 11*m ≤ 2*(n-m)*c + m*s := Seven.late m n c s hm hn a b

example (es : List Link.Atom) (d : Int) (ok : Link.Feasible es d) :
    max (-7*d) (-5*d - Link.z es) ≤ Link.cTotal es ∧
    max d (Link.z es - 2*d) ≤ Link.sTotal es := Link.profile es d ok

example : Link.knot Link.zero 0 ∧ Link.knot Link.two 2 ∧ Link.knot Link.third 3 ∧
    Link.knot Link.last 4 := Link.witnesses

example (es : List Link.Atom) (d : Int) (ok : Link.Feasible es d)
    (hc : Link.cTotal es = -7*d) (hs : Link.sTotal es = d) :
    2*d ≤ Link.z es ∧ Link.z es ≤ 3*d := Link.necessary es d ok hc hs

example (r d : Int) (hd : 0 < d) (hr : 0 ≤ r) (hu : r ≤ 4*d) :
    ∃ es, Link.Feasible es (2*d) ∧ Link.fixed es ∧ Link.z es = 2*r ∧
      Link.cTotal es = 2 * max (-7*d) (-5*d-r) ∧
      Link.sTotal es = 2 * max d (r-2*d) := Link.attain r d hd hr hu

example (r d : Int) (hd : 0 < d) :
    (24007 * max (-7*d) (-5*d-r) + 144489 * max d (r-2*d) < 0 ↔
     24454*d < 24007*r ∧ 144489*r < 457027*d) := Link.strictGap r d hd


#print axioms Seven.point
#print axioms Seven.tallies
#print axioms Seven.unsplit
#print axioms Seven.early
#print axioms Seven.late
#print axioms Seven.differentSigns
#print axioms Blend.monotone
#print axioms Blend.primary
#print axioms Blend.crosses
#print axioms Blend.once
#print axioms Blend.other
#print axioms Blend.balanced
#print axioms Blend.isolated
#print axioms Blend.allZero
#print axioms Blend.signChange
#print axioms Prices.lower
#print axioms Prices.good
#print axioms Prices.top
#print axioms Prices.combine
#print axioms Prices.price
#print axioms Prices.nonpositive
#print axioms Prices.xCut
#print axioms Prices.yCut
#print axioms Prices.atoms
#print axioms Prices.counted
#print axioms Prices.countedOnce
#print axioms Link.added
#print axioms Link.add
#print axioms Link.scale
#print axioms Link.sumX
#print axioms Link.sumY
#print axioms Link.totalPrice
#print axioms Link.compare
#print axioms Link.profile
#print axioms Link.fromCheck
#print axioms Link.witnesses
#print axioms Link.wholeLinks
#print axioms Link.necessary
#print axioms Link.strictGap
#print axioms Link.combine
#print axioms Link.replicate
#print axioms Link.mix
#print axioms Link.attain

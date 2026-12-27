import Envelope
import Cuts

/-! Independent uses of the public discrete inequalities. -/
open Envelope

example (xs ys : List Point) (h : Concord xs ys) (a b : Nat → Nat)
    (ha : Increasing a) (hb : Increasing b) :
    weight xs (fun z ↦ min (a z.1) (b z.2)) ≤ weight ys (fun z ↦ min (a z.1) (b z.2)) :=
  roofOrder xs ys h a b ha hb

example {Y : Type} (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (d : Nat) (hd : Defect r d) (p z : Point) (hz : below p z) :
    h z ≤ min (h (z.1,p.2)) (h (p.1,z.2)) ∧
      min (h (z.1,p.2)) (h (p.1,z.2)) ≤ h z + d :=
  sandwich r h u d hd p z hz

example {Y : Type} (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (d : Nat) (hd : Defect r d) (bs : List Block) :
    ((bs.map (fun b ↦ (b.old.map h).sum)).sum + bs.length * d) ≤
      (bs.map (fun b ↦ (b.after.map h).sum)).sum +
        (bs.map (fun b ↦ b.after.length)).sum * d :=
  partition r h u d hd bs

example (v : Nat → Nat → Nat)
    (hv : ∀ i j p q, i ≤ p → j ≤ q → p ≤ 2 → q ≤ 2 → v i j ≤ v p q)
    (i j k r n : Nat) (hi : i < 2) (hj : j < 2) (hk : k ≤ n) (hr : r ≤ n) :
    min (v i 2) (v 2 j) ≤
      v (if r < k then 2 else i) (if n-r < n+1-k then 2 else j) :=
  Cuts.informative v hv i j k r n hi hj hk hr

example (n b d flat price result old : Nat) (hb : b ≤ n)
    (h₁ : (n-b) * (price+d) + b*flat ≤ old)
    (h₂ : result ≤ (n-b)*price + b*flat) :
    result + n*d ≤ old + b*d :=
  Cuts.budget n b d flat price result old hb h₁ h₂

example (t v x y : Nat) (hx : x ≤ t) (hy : y ≤ v) :
    (t ≤ x+y ∧ x+y ≤ v) ↔ (x ≤ v-y ∧ t-x ≤ y) :=
  Cuts.selected t v x y hx hy

example (m a l : Nat) (ha : a ≤ m) (hs : l ≤ 3*m-a)
    (hb : l ≤ 2*m+a) : 2*l ≤ 5*m :=
  Cuts.obstruction m a l ha hs hb

example (a b j h : Bool) (s : Int) (ba : b = true → a = true)
    (jh : j = true → h = true) (low : -1 ≤ s)
    (aj : a = true → j = true → 0 ≤ s)
    (bh : b = true → h = true → 0 ≤ s)
    (bj : b = true → j = true → s = 1) :
    Cuts.bit a + Cuts.bit b + Cuts.bit j + Cuts.bit h - 3 ≤ s :=
  Cuts.four a b j h s ba jh low aj bh bj

#print axioms Envelope.boundSum
#print axioms Envelope.boundedRoof
#print axioms Envelope.truncated
#print axioms Envelope.recover
#print axioms Envelope.roofOrder
#print axioms Envelope.monotoneHeight
#print axioms Envelope.sandwich
#print axioms Envelope.slack
#print axioms Envelope.freeUnit
#print axioms Envelope.oneBlock
#print axioms Envelope.partition
#print axioms Cuts.surpass
#print axioms Cuts.informative
#print axioms Cuts.contact
#print axioms Cuts.cycle
#print axioms Cuts.budget
#print axioms Cuts.exchange
#print axioms Cuts.four
#print axioms Cuts.selected
#print axioms Cuts.fill
#print axioms Cuts.obstruction
#print axioms Cuts.indivisible

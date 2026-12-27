import Std

/-! A four-count lower bound from the original separate lists. One day = 10^6 ticks. -/
namespace Prices

abbrev Pair := Int × Int

def win (a b : Int) : Prop := a ≥ b + 1000000 ∧ 10 * a ≥ 11 * b
instance (a b : Int) : Decidable (win a b) := by unfold win; infer_instance

def score (a b : Int) : Int := if win a b then 1 else if win b a then -1 else 0

def ge (x a : Pair) : Prop := x.1 ≥ a.1 ∧ x.2 ≥ a.2

def safe (y a : Pair) : Prop := ¬win y.1 a.1 ∧ ¬win y.2 a.2

def gain (b y : Pair) : Prop := win b.1 y.1 ∧ win b.2 y.2

def joint (x y : Pair) : Int := min (score x.1 y.1) (score x.2 y.2)

instance (x a : Pair) : Decidable (ge x a) := by unfold ge; infer_instance
instance (x a : Pair) : Decidable (safe x a) := by unfold safe; infer_instance
instance (x a : Pair) : Decidable (gain x a) := by unfold gain; infer_instance

def bit (p : Prop) [Decidable p] : Int := if p then 1 else 0

def row (x a b : Pair) : Int := bit (ge x a) + bit (ge x b) - 1

def col (y a b : Pair) : Int := bit (safe y a ∧ gain b y) + bit (safe y b) - 2

theorem lower (a b : Int) : -1 ≤ score a b := by
  unfold score
  split
  · omega
  · split <;> omega

theorem good (x y a : Pair) (hx : ge x a) (hy : safe y a) : 0 ≤ joint x y := by
  have q (i j k : Int) (h : i ≥ k) (s : ¬win j k) : 0 ≤ score i j := by
    have e : ¬ win j i := by unfold win at *; omega
    unfold score
    rw [ite_eq_right e]
    split <;> omega
  have u := q _ _ _ hx.1 hy.1
  have v := q _ _ _ hx.2 hy.2
  unfold joint
  omega

theorem top (x y b : Pair) (hx : ge x b) (hy : gain b y) : joint x y = 1 := by
  have q (i j k : Int) (h : i ≥ k) (s : win k j) : score i j = 1 := by
    have e : win i j := by unfold win at *; omega
    exact ite_eq_left e
  unfold joint
  rw [q _ _ _ hx.1 hy.1, q _ _ _ hx.2 hy.2]
  rfl

theorem combine (p q r t : Prop) [Decidable p] [Decidable q] [Decidable r] [Decidable t]
    (s : Int) (qp : q → p) (rt : r → t) (lo : -1 ≤ s)
    (pr : p → r → 0 ≤ s) (qt : q → t → 0 ≤ s) (qr : q → r → s = 1) :
    bit p + bit q - 1 + (bit r + bit t - 2) ≤ s := by
  by_cases a : p <;> by_cases b : q <;> by_cases c : r <;> by_cases d : t <;>
    simp [bit,a,b,c,d] at * <;> omega

theorem price (x y a b : Pair) (ab : ge b a) :
    row x a b + col y a b ≤ joint x y := by
  have nest : ge x b → ge x a := by unfold ge at *; omega
  have incl : safe y a ∧ gain b y → safe y b := by
    unfold ge safe gain win at *
    omega
  have u := lower x.1 y.1
  have v := lower x.2 y.2
  exact combine _ _ _ _ (joint x y) nest incl (by unfold joint; omega)
    (fun p r ↦ good x y a p r.1) (fun q t ↦ good x y b q t) (fun q r ↦ top x y b q r.2)

theorem nonpositive (y a b : Pair) : col y a b ≤ 0 := by
  unfold col bit
  split <;> split <;> omega

theorem xCut (x a : Pair) (h : x.2 ≤ x.1) :
    bit (x.2 ≥ a.2) - bit (a.2 ≤ x.1 ∧ x.1 < a.1) ≤ bit (ge x a) := by
  unfold bit ge
  split <;> split <;> split <;> omega

theorem yCut (t v z : Int) (L H : Prop) [Decidable L] [Decidable H]
    (hv : v ≤ t) (ht : t < z → L) :
    bit (t < z) - bit (v < z ∧ ¬H) ≤ bit (L ∧ H) := by
  unfold bit
  by_cases k : t < z
  · have := ht k
    have j : v < z := by omega
    by_cases h : H <;> simp [k,j,h,this]
  · simp only [ite_eq_right k]
    split <;> split <;> omega


/-- A missing mutant endpoint models a control left out of an injection. -/
abbrev Match := Option Pair × Pair

def paid (e : Match) : Int :=
  match e.1 with
  | none => 0
  | some x => joint x e.2

def credit (a b : Pair) (e : Match) : Int :=
  match e.1 with
  | none => 0
  | some x => row x a b

theorem atoms (a b : Pair) (ab : ge b a) (ls : List Match) :
    (ls.map (credit a b)).sum + (ls.map (fun e ↦ col e.2 a b)).sum ≤
    (ls.map paid).sum := by
  induction ls with
  | nil => exact Int.le_refl _
  | cons e ls ih =>
    have step : credit a b e + col e.2 a b ≤ paid e := by
      unfold credit paid
      cases e.1 with
      | none => simpa using nonpositive e.2 a b
      | some x => exact price x e.2 a b ab
    simp only [List.map_cons, List.sum_cons]
    omega

/-- Arithmetic lower bound from the source-list count certificate of study S. -/
theorem counted (n m r s : Int) (hn : n = 768) (hm : m = 1131)
    (hr : 439-3 + (226-7) - n ≤ r) (hs : 805-8 + (1071-4) - 2*m ≤ s) :
    -144489 ≤ 377*r + 256*s := by
  omega

theorem countedOnce (r s : Int) (hr : 439-4 + (226-7) - 768 ≤ r)
    (hs : 806-8 + (1071-4) - 2*1131 ≤ s) : -511 ≤ r+s := by
  omega

end Prices

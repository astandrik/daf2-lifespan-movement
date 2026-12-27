import Std

/-!
Rank witnesses for the finite bound, a local rectangle certificate and a
pointwise test for the selected endpoint. Sign indices 0,1,2 mean loss, tie, win.
-/
namespace Cuts

/-- Rows indexed from 1 on the old antidiagonal clear one of every two cuts. -/
theorem surpass (k r n : Nat) (hk : k ≤ n) (hr : r ≤ n) :
    r < k ∨ n - r < n + 1 - k := by
  omega

def grade (base cut level : Nat) : Nat := if cut < level then 2 else base

theorem informative (a : Nat → Nat → Nat)
    (ma : ∀ i j p q, i ≤ p → j ≤ q → p ≤ 2 → q ≤ 2 → a i j ≤ a p q)
    (i j k r n : Nat) (hi : i < 2) (hj : j < 2) (hk : k ≤ n) (hr : r ≤ n) :
    min (a i 2) (a 2 j) ≤ a (grade i r k) (grade j (n-r) (n+1-k)) := by
  have h := surpass k r n hk hr
  have mi := ma i 2 2 2 (by omega) (by omega) (by omega) (by omega)
  have mj := ma 2 j 2 2 (by omega) (by omega) (by omega) (by omega)
  unfold grade
  split <;> split <;> omega

theorem contact (a : Nat → Nat → Nat) (i j r n : Nat) :
    a (grade i r r) (grade j (n-r) (n-r)) = a i j := by
  simp [grade]

/-- Equality of the multisets of second ranks in one cycled block. -/
theorem cycle (n m : Nat) :
    (List.range (m+1)).map (fun k ↦ n-k) =
      n :: (List.range m).map (fun k ↦ n-(k+1)) := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [List.range_succ, List.map_append, ih, List.range_succ (n:=m), List.map_append]
    rfl

theorem budget (n b d flat price after before : Nat) (hb : b ≤ n)
    (low : (n-b) * (price+d) + b * flat ≤ before)
    (high : after ≤ (n-b) * price + b * flat) :
    after + n*d ≤ before + b*d := by
  have part : (n-b)*d + b*d = n*d := by rw [← Nat.add_mul, Nat.sub_add_cancel hb]
  rw [Nat.mul_add] at low
  omega

/-- An exchange at the two minimizing columns makes the height supermodular. -/
theorem exchange (l r a b c d h k p q : Int)
    (swap : min (a+b) (c+d) ≤ l+r)
    (h₁ : h ≤ a+p) (h₂ : k ≤ b+q) (h₃ : h ≤ c+q) (h₄ : k ≤ d+p) :
    h+k ≤ (l+p)+(r+q) := by
  omega

/-- Indicator of a Boolean as a signed integer. -/
def bit (b : Bool) : Int := if b then 1 else 0

/-- A pointwise dual certificate. J implies no loss on the first row layer
and a win on the second. H prevents a loss on the second. -/
theorem four (a b j h : Bool) (s : Int) (nested : b = true → a = true)
    (incl : j = true → h = true) (lower : -1 ≤ s)
    (guard₁ : a = true → j = true → 0 ≤ s)
    (guard₂ : b = true → h = true → 0 ≤ s)
    (win : b = true → j = true → s = 1) :
    bit a + bit b + bit j + bit h - 3 ≤ s := by
  cases a <;> cases b <;> cases j <;> cases h <;>
    simp [bit] at * <;> omega

/-- Two one-dimensional stochastic-order tests expressed as prefix capacities. -/
theorem selected (t v rt rv : Nat) (ht : rt ≤ t) (hv : rv ≤ v) :
    (t ≤ rt+rv ∧ rt+rv ≤ v) ↔ (rt ≤ v-rv ∧ t-rt ≤ rv) := by
  omega

/-- Opposite residual masses in the two conditional completions. -/
theorem fill (w t v : Nat) (total : t+v = w) : (w-v=t) ∧ (w-t=v) := by
  omega

/-- The two counting obstructions in the six-cycle example, with a common
denominator. a groups of type A and m-a groups of type B are replicated. -/
theorem obstruction (m a losses : Nat) (h : a ≤ m) (small : losses ≤ 3*m-a)
    (large : losses ≤ 2*m+a) : 2*losses ≤ 5*m := by
  omega

theorem indivisible (a losses : Nat) (h : a ≤ 1) (small : losses ≤ 3-a)
    (large : losses ≤ 2+a) : losses ≤ 2 := by
  omega

end Cuts

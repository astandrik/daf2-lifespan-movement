import Std

/-!
A separate seven-record example. Dates are integer half-days.
For clarity, the three X positions and the four Y positions have distinct types.
-/
namespace Seven

inductive X where
  | a | b | c
  deriving DecidableEq

inductive Y where
  | h | i | j | k
  deriving DecidableEq

open X Y

def three (v w z : Int) : X → Int
  | a => v
  | b => w
  | c => z

def four (v w z u : Int) : Y → Int
  | h => v
  | i => w
  | j => z
  | k => u

def tX := three 10 12 14
def vX := three 4 7 9
def tY := four 3 9 11 13
def vY := four 1 3 6 9

def sign (s t : Int) : Int :=
  if s ≥ t+2 ∧ 10*s ≥ 11*t then 1 else if t ≥ s+2 ∧ 10*t ≥ 11*s then -1 else 0

structure Prices where
  p : X → Int
  q : X → Int
  r : Y → Int
  s : Y → Int
  delta : Int

def lowC : Prices :=
  ⟨three (-1) (-1) (-1), three (-1) 0 0, four 2 1 1 0, four 0 0 0 (-1), 0⟩

def lowS : Prices :=
  ⟨three 0 1 1, three (-1) 0 0, four 1 1 0 0, four 0 0 (-1) (-2), 0⟩

def lowA : Prices :=
  ⟨three (-1) 1 1, three (-2) 0 1, four 3 2 0 0, four 0 0 (-2) (-4), -1⟩

def lowB : Prices :=
  ⟨three (-2) 0 0, three (-3) 0 0, four 6 3 1 0, four (-1) (-1) (-1) (-4), 2⟩

def extra (t v : X) : Int := if t = a ∧ v = c then 1 else 0

def lower (d : Prices) (t v : X) (u w : Y) :=
  d.p t + d.q v + d.r u + d.s w + d.delta * extra t v

def C (t v : X) (u w : Y) := min (sign (tX t) (tY u)) (sign (vX v) (vY w))
def S (t v : X) (u w : Y) := sign (tX t) (tY u) + sign (vX v) (vY w)

def check (t v : X) (u w : Y) : Prop :=
  vX v ≤ tX t → vY w ≤ tY u →
  lower lowC t v u w ≤ C t v u w ∧ lower lowS t v u w ≤ S t v u w ∧
  lower lowA t v u w ≤ C t v u w + 2*S t v u w ∧
  lower lowB t v u w ≤ C t v u w + 2*S t v u w

instance (t v : X) (u w : Y) : Decidable (check t v u w) := by unfold check; infer_instance

theorem point (t v : X) (u w : Y) : check t v u w := by
  cases t <;> cases v <;> cases u <;> cases w <;> decide

def total (d : Prices) (p : Int) :=
  4*(d.p a + d.p b + d.p c + d.q a + d.q b + d.q c) +
  3*(d.r h + d.r i + d.r j + d.r k + d.s h + d.s i + d.s j + d.s k) + d.delta*p

theorem tallies (p : Int) :
    total lowC p = -7 ∧ total lowS p = 1 ∧ total lowA p = -3-p ∧
    total lowB p = -11+2*p := by
  simp [total, lowC, lowS, lowA, lowB, three, four]
  omega

theorem unsplit (p cSum sSum : Int) (h : p = 0 ∨ p = 4)
    (ha : total lowA p ≤ cSum + 2*sSum) (hb : total lowB p ≤ cSum + 2*sSum) :
    -3 ≤ cSum + 2*sSum := by
  obtain ⟨_,_,hA,hB⟩ := tallies p
  omega

def num (m n cSum sSum : Int) := 2*(n-m)*cSum + m*sSum

theorem early (m n cSum sSum : Int) (hm : 0 ≤ m) (hn : 5*m ≤ 4*n)
    (hc : -7 ≤ cSum) (hs : -3 ≤ cSum + 2*sSum) :
    -14*n + 16*m ≤ num m n cSum sSum := by
  have t := Int.mul_le_mul_of_nonneg_left hc (show 0 ≤ 4*n-5*m by omega)
  have u := Int.mul_le_mul_of_nonneg_left hs hm
  simp only [num, Int.sub_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm] at *
  rw [Int.mul_left_comm n (4 : Int) cSum, Int.mul_left_comm m (5 : Int) cSum] at t
  rw [Int.mul_left_comm m (2 : Int) sSum] at u
  omega

theorem late (m n cSum sSum : Int) (hm : m ≤ n) (hn : 4*n ≤ 5*m)
    (hs : 1 ≤ sSum) (hc : -3 ≤ cSum + 2*sSum) :
    -10*n + 11*m ≤ num m n cSum sSum := by
  have t := Int.mul_le_mul_of_nonneg_left hs (show 0 ≤ 5*m-4*n by omega)
  have u := Int.mul_le_mul_of_nonneg_left hc (show 0 ≤ 2*(n-m) by omega)
  simp only [num, Int.sub_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm] at *
  rw [Int.mul_left_comm m (5 : Int) sSum, Int.mul_left_comm n (4 : Int) sSum] at t
  omega

theorem differentSigns :
    num 288978 312985 (-7) 1 < 0 ∧
    min (num 288978 312985 (-7) 2) (num 288978 312985 (-5) 1) > 0 := by
  decide

end Seven

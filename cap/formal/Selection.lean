import Std

/-!
Scale the scoring weight u/v and inclusion cap k/r by positive denominators.
These claims concern the algebra of the two prices and their consequences.
They do not assume an optimizer and do not verify the empirical match tables.
-/
namespace Selection

def score (u v k r : Int) : Int :=
  2 * (v - u) * (-113 * r - 398 * k) +
    u * ((342 * r - 334 * k) + max (233 * r - 419 * k) (186 * r - 356 * k))

theorem sections (u v k r : Int) (hu : 0 ≤ u) :
    score u v k r =
      max ((801 * u - 226 * v) * r - (796 * v - 43 * u) * k)
          ((754 * u - 226 * v) * r - (796 * v - 106 * u) * k) := by
  let a := 233 * r - 419 * k
  let b := 186 * r - 356 * k
  let f := fun z : Int => 2 * (v - u) * (-113 * r - 398 * k) +
    u * ((342 * r - 334 * k) + z)
  have ordered (x y : Int) (h : x ≤ y) : f x ≤ f y :=
    Int.add_le_add_left (Int.mul_le_mul_of_nonneg_left (Int.add_le_add_left h _) hu) _
  have hm : f (max a b) = max (f a) (f b) := by
    rcases Int.le_total a b with h | h
    · rw [Int.max_eq_right h, Int.max_eq_right (ordered a b h)]
    · rw [Int.max_eq_left h, Int.max_eq_left (ordered b a h)]
  change f (max a b) = _
  rw [hm]
  congr 1 <;> dsimp [f, a, b] <;> grind

theorem signTest (u v k r : Int) (hu : 0 ≤ u) (hv : 0 < v) (h : u ≤ v) :
    0 < 796 * v - 43 * u ∧ 0 < 796 * v - 106 * u ∧
    (0 < score u v k r ↔
      (796 * v - 43 * u) * k < (801 * u - 226 * v) * r ∨
      (796 * v - 106 * u) * k < (754 * u - 226 * v) * r) ∧
    (score u v k r < 0 ↔
      (801 * u - 226 * v) * r < (796 * v - 43 * u) * k ∧
      (754 * u - 226 * v) * r < (796 * v - 106 * u) * k) := by
  rw [sections u v k r hu]
  omega

theorem switch (r k : Int) :
    (186 * r - 356 * k ≤ 233 * r - 419 * k ↔ 63 * k ≤ 47 * r) := by
  omega

theorem extreme (u v : Int) (hu : 0 ≤ u) (hv : 0 < v) (h : u ≤ v) :
    score u v 256 377 = 312985 * u - 288978 * v ∧ score u v 11 13 < 0 := by
  rw [sections u v 256 377 hu, sections u v 11 13 hu]
  omega

theorem fullMean (r k : Int) (hr : 0 < r) :
    (0 < score 1 1 k r ↔ 115 * k < 88 * r) ∧
    (score 1 1 k r = 0 ↔ 115 * k = 88 * r) := by
  rw [sections 1 1 k r (by decide)]
  omega

theorem omitted (q : Int) (hq : 0 < q) :
    (0 < score 1 1 768 q ↔ 1004 ≤ q) ∧ (score 1 1 768 q < 0 ↔ q ≤ 1003) := by
  have h := fullMean q 768 hq
  omega

theorem rounded :
    0 < score 9233 10000 256 377 ∧ score 9233 10000 384 565 < 0 ∧
    score 288978 312985 256 377 = 0 := by decide

theorem capPrices (pairs : List (Int × Int)) (b : Int)
    (h : ∀ x ∈ pairs, x.1 ≤ 0 ∧ x.2 ≤ b) :
    (pairs.map (fun x => x.1)).sum * b ≤ (pairs.map (fun x => x.1*x.2)).sum := by
  induction pairs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [List.map_cons, List.sum_cons, Int.add_mul]
    exact Int.add_le_add (Int.mul_le_mul_of_nonpos_left hx.1 hx.2) ht

end Selection

import Std

/-!
All totals below are integers on the common denominator of matched mass.
For lambda p/q the numerator is scaled by 2q. Existence of the required
tables and their input counts are checked outside these declarations.
-/
namespace Blend

def value (p q t v c : Int) : Int := (2 * (q-p)) * c + p * (t+v)

theorem monotone (p q t v c a b h : Int) (hp : 0 ≤ p) (hq : p ≤ q)
    (ht : a ≤ t) (hv : b ≤ v) (hc : h ≤ c) :
    value p q a b h ≤ value p q t v c := by
  exact Int.add_le_add (Int.mul_le_mul_of_nonneg_left hc (by omega))
    (Int.mul_le_mul_of_nonneg_left (Int.add_le_add ht hv) hp)

theorem primary (p q : Int) :
    value p q 43430 (-19423) (-144489) = 312985*p - 288978*q := by
  unfold value
  omega

theorem crosses (p q : Int) :
    (0 < value p q 43430 (-19423) (-144489) ↔ 288978*q < 312985*p) ∧
    (value p q 43430 (-19423) (-144489) = 0 ↔ 288978*q = 312985*p) := by
  rw [primary]
  omega

theorem once (p q : Int) (hq : 0 < q) (hpq : p ≤ q) :
    value p q 8 (-168) (-511) = -1022*q + 862*p ∧ value p q 8 (-168) (-511) < 0 := by
  unfold value
  omega

theorem other (p q : Int) (hp : 0 ≤ p) (hq : 0 < q) :
    value p q 546562 462998 285102 = 570204*q + 439356*p ∧
    value p q 594 503 309 = 618*q + 479*p ∧
    value p q 546562 462998 285102 > 0 ∧ value p q 594 503 309 > 0 := by
  unfold value
  omega

/-- For these sizes, balance over equal rounds forces a multiple of 377. -/
theorem balanced (r k : Nat) (hr : 0 < r) (he : 768*r = 1131*k) :
    377 ≤ r ∧ 377 ∣ r ∧ 256 ∣ k := by
  omega

/-- No single round can cross at the aggregate zero. A wholly flat zero is allowed. -/
theorem isolated (c s : Int) (h₁ : -768 ≤ c) (h₂ : c ≤ 768)
    (hz : 24007*c + 144489*s = 0) : c = 0 ∧ s = 0 := by
  have eq : c = 144489 * (-(3115*c + 18748*s)) := by omega
  have small : -(3115*c + 18748*s) = 0 := by omega
  rw [small] at eq
  omega

/-- Nonnegativity on each round and aggregate zero force every term to vanish. -/
theorem allZero (xs : List Int) (hn : ∀ x ∈ xs, 0 ≤ x) (hs : xs.sum = 0) :
    ∀ x ∈ xs, x = 0 := by
  have aux (ys : List Int) (h : ∀ x ∈ ys, 0 ≤ x) : 0 ≤ ys.sum := by
    induction ys with
    | nil => exact Int.le_refl _
    | cons y ys ih =>
      have t := ih (fun x hx ↦ h x (by simp [hx]))
      have u := h y (by simp)
      rw [List.sum_cons]
      omega
  induction xs with
  | nil => simp
  | cons y ys ih =>
    rw [List.sum_cons] at hs
    have h := hn y (by simp)
    have rest : ∀ x ∈ ys, 0 ≤ x := fun x hx ↦ hn x (by simp [hx])
    have u := aux ys rest
    intro x hx
    rcases List.mem_cons.mp hx with rfl | hx
    · omega
    · exact ih rest (by omega) x hx


abbrev Round := Int × Int

def atZero (r : Round) : Int := 24007 * r.1 + 144489 * r.2

theorem signChange (rs : List Round) (bound : ∀ r ∈ rs, -768 ≤ r.1 ∧ r.1 ≤ 768)
    (nonzero : (rs.map Prod.fst).sum ≠ 0) (total : (rs.map atZero).sum = 0) :
    (∃ r ∈ rs, atZero r < 0) ∧ (∃ r ∈ rs, atZero r > 0) := by
  have h : ¬ (∀ r ∈ rs, atZero r = 0) := by
    intro hyp
    apply nonzero
    have all (r) (hr : r ∈ rs) : r.1 = 0 :=
      (isolated _ _ (bound r hr).1 (bound r hr).2 (hyp r hr)).1
    have aux (ys : List Round) (hy : ∀ r ∈ ys, r.1 = 0) : (ys.map Prod.fst).sum = 0 := by
      induction ys with
      | nil => rfl
      | cons y ys ih =>
        rw [List.map_cons, List.sum_cons, hy y (by simp), ih (fun r hr ↦ hy r (by simp [hr]))]
        rfl
    exact aux rs all
  constructor
  · apply Classical.byContradiction
    intro contra
    apply h
    have hp : ∀ x ∈ rs.map atZero, 0 ≤ x := by
      intro x hx
      obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hx
      exact Int.le_of_not_gt (fun a ↦ contra ⟨r,hr,a⟩)
    exact fun r hr ↦ allZero _ hp total _ (List.mem_map.mpr ⟨r,hr,rfl⟩)
  · apply Classical.byContradiction
    intro contra
    apply h
    have hp : ∀ x ∈ rs.map (fun r ↦ -atZero r), 0 ≤ x := by
      intro x hx
      obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hx
      have u : ¬ 0 < atZero r := fun a ↦ contra ⟨r,hr,a⟩
      omega
    have neg (l : List Round) : (l.map (fun r ↦ -atZero r)).sum = -(l.map atZero).sum := by
      induction l with
      | nil => rfl
      | cons y ys ih =>
        rw [List.map_cons, List.map_cons, List.sum_cons, List.sum_cons, ih]
        omega
    have eq := neg rs
    rw [total] at eq
    intro r hr
    have z := allZero _ hp eq (-atZero r) (List.mem_map.mpr ⟨r,hr,rfl⟩)
    omega

end Blend

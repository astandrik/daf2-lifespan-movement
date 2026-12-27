import Std

/-!
Finite nonnegative dual heights. Ranks and sign indices increase with goodness.
A common shift makes integral comparison tables and dual offsets nonnegative.
The assumption on rectangular counts is stated directly on the two lists.
-/

namespace Envelope

abbrev Point := Nat × Nat

def weight {α : Type} (xs : List α) (f : α → Nat) : Nat := (xs.map f).sum

def Increasing (g : Nat → Nat) : Prop := ∀ i j, i ≤ j → g i ≤ g j

def Upper (p : Nat → Bool) : Prop := ∀ i j, i ≤ j → p i = true → p j = true

def box (p q : Nat → Bool) (z : Point) : Nat := if p z.1 && q z.2 then 1 else 0

def Concord (xs ys : List Point) : Prop :=
  ∀ p q, Upper p → Upper q → weight xs (box p q) ≤ weight ys (box p q)

def roof (a b : Nat → Nat) (z : Point) : Nat := min (a z.1) (b z.2)

theorem boundSum {α : Type} (xs : List α) (f g : α → Nat)
    (h : ∀ x ∈ xs, f x ≤ g x) : weight xs f ≤ weight xs g := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons x xs ih =>
    have h1 := h x (by simp)
    have h2 := ih (fun y hy ↦ h y (by simp [hy]))
    exact Nat.add_le_add h1 h2

theorem boundedRoof (xs : List Point) (a b : Nat → Nat) (k : Nat) :
    weight xs (fun z ↦ min (roof a b z) (k + 1)) =
      weight xs (fun z ↦ min (roof a b z) k) +
      weight xs (box (fun i ↦ decide (k < a i)) (fun j ↦ decide (k < b j))) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [weight, List.map_cons, List.sum_cons, box, Bool.and_eq_true, decide_eq_true_eq,
      roof] at ih ⊢
    split <;> omega

theorem truncated (xs ys : List Point) (h : Concord xs ys) (a b : Nat → Nat)
    (ha : Increasing a) (hb : Increasing b) (k : Nat) :
    weight xs (fun z ↦ min (roof a b z) k) ≤ weight ys (fun z ↦ min (roof a b z) k) := by
  induction k with
  | zero =>
    have zero (zs : List Point) : weight zs (fun z ↦ min (roof a b z) 0) = 0 := by
      induction zs with
      | nil => rfl
      | cons z zs hi => simp [weight] at hi ⊢; exact hi
    rw [zero xs, zero ys]
    exact Nat.le_refl 0
  | succ k ih =>
    have upper (f : Nat → Nat) (hf : Increasing f) : Upper (fun i ↦ decide (k < f i)) := by
      intro i j hij hi
      simp only [decide_eq_true_eq] at hi ⊢
      exact Nat.lt_of_lt_of_le hi (hf i j hij)
    rw [boundedRoof, boundedRoof]
    exact Nat.add_le_add ih (h _ _ (upper a ha) (upper b hb))

theorem recover (zs : List Point) (f : Point → Nat) (k : Nat)
    (le : ∀ z ∈ zs, f z ≤ k) : weight zs (fun z ↦ min (f z) k) = weight zs f := by
  induction zs with
  | nil => rfl
  | cons z zs ih =>
    have eq := ih (fun y hy ↦ le y (by simp [hy]))
    have e : min (f z) k = f z := Nat.min_eq_left (le z (by simp))
    simp only [weight, List.map_cons, List.sum_cons] at eq ⊢
    rw [eq, e]

theorem roofOrder (xs ys : List Point) (h : Concord xs ys) (a b : Nat → Nat)
    (ha : Increasing a) (hb : Increasing b) : weight xs (roof a b) ≤ weight ys (roof a b) := by
  let k := ((xs ++ ys).map (roof a b)).sum
  have hk (z) (hz : z ∈ xs ++ ys) : roof a b z ≤ k := by
    have helper (n : Nat) (l : List Nat) (mm : n ∈ l) : n ≤ l.sum := by
      induction l with
      | nil => simp at mm
      | cons v vs hi =>
        simp only [List.mem_cons] at mm
        rw [List.sum_cons]
        rcases mm with rfl | hvs
        · omega
        · have := hi hvs; omega
    exact helper _ _ (List.mem_map.mpr ⟨z,hz,rfl⟩)
  have s := truncated xs ys h a b ha hb k
  rw [recover xs _ k (fun z hz ↦ hk z (by simp [hz])),
      recover ys _ k (fun z hz ↦ hk z (by simp [hz]))] at s
  exact s


structure Table (Y : Type) where
  val : Nat → Nat → Nat
  mono : ∀ i j a b, i ≤ a → j ≤ b → a ≤ 2 → b ≤ 2 → val i j ≤ val a b
  t : Nat → Y → Nat
  v : Nat → Y → Nat
  tmono : ∀ y, Increasing (fun i ↦ t i y)
  vmono : ∀ y, Increasing (fun i ↦ v i y)
  tmax : ∀ i y, t i y ≤ 2
  vmax : ∀ i y, v i y ≤ 2
  w : Y → Nat

variable {Y : Type}

def price (r : Table Y) (z : Point) (y : Y) : Nat :=
  r.val (r.t z.1 y) (r.v z.2 y) + r.w y

def Tight (r : Table Y) (h : Point → Nat) : Prop :=
  (∀ z y, h z ≤ price r z y) ∧ (∀ z, ∃ y, price r z y = h z)

def Defect (r : Table Y) (d : Nat) : Prop :=
  ∀ i j, i ≤ 2 → j ≤ 2 → min (r.val i 2) (r.val 2 j) ≤ r.val i j + d

theorem monotoneHeight (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (x z : Point) (ht : x.1 ≤ z.1) (hv : x.2 ≤ z.2) : h x ≤ h z := by
  obtain ⟨y,hy⟩ := u.2 z
  rw [← hy]
  exact Nat.le_trans (u.1 x y) (Nat.add_le_add_right
    (r.mono _ _ _ _ (r.tmono y _ _ ht) (r.vmono y _ _ hv) (r.tmax _ y) (r.vmax _ y)) _)

def cover (h : Point → Nat) (p : Point) : Point → Nat :=
  roof (fun i ↦ h (i,p.2)) (fun j ↦ h (p.1,j))

def below (p z : Point) : Prop := z.1 ≤ p.1 ∧ z.2 ≤ p.2

theorem sandwich (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (d : Nat) (defect : Defect r d) (p z : Point) (hz : below p z) :
    h z ≤ cover h p z ∧ cover h p z ≤ h z + d := by
  have low₁ := monotoneHeight r h u z (z.1,p.2) (Nat.le_refl _) hz.2
  have low₂ := monotoneHeight r h u z (p.1,z.2) hz.1 (Nat.le_refl _)
  obtain ⟨y,hy⟩ := u.2 z
  have high₁ := u.1 (z.1,p.2) y
  have high₂ := u.1 (p.1,z.2) y
  have t := r.tmax z.1 y
  have v := r.vmax z.2 y
  have a := r.mono _ _ _ _ (Nat.le_refl _) (r.vmax p.2 y) t (Nat.le_refl 2)
  have b := r.mono _ _ _ _ (r.tmax p.1 y) (Nat.le_refl _) (Nat.le_refl 2) v
  have e := defect _ _ t v
  simp only [cover, roof, price] at *
  omega

theorem slack {α : Type} (xs : List α) (f g : α → Nat) (d : Nat)
    (h : ∀ x ∈ xs, f x ≤ g x + d) :
    weight xs f ≤ weight xs g + xs.length * d := by
  induction xs with
  | nil => simp [weight]
  | cons x xs ih =>
    have hx := h x (by simp)
    have t := ih (fun y hy ↦ h y (by simp [hy]))
    simp only [List.length_cons, Nat.succ_mul, weight, List.map_cons, List.sum_cons] at *
    omega

theorem freeUnit {α : Type} (xs : List α) (f g : α → Nat) (d : Nat)
    (h : ∀ x ∈ xs, f x ≤ g x + d) (w : ∃ x ∈ xs, f x ≤ g x) :
    weight xs f + d ≤ weight xs g + xs.length * d := by
  induction xs with
  | nil => simp at w
  | cons x xs ih =>
    have hx := h x (by simp)
    have t : ∀ y ∈ xs, f y ≤ g y + d := fun y hy ↦ h y (by simp [hy])
    obtain ⟨z,hz,eq⟩ := w
    simp only [List.length_cons, Nat.succ_mul, weight, List.map_cons, List.sum_cons]
    rcases List.mem_cons.mp hz with rfl | hz
    · have step := slack xs f g d t
      simp only [weight] at step
      omega
    · have step := ih t ⟨z,hz,eq⟩
      simp only [weight] at step
      omega

structure Block where
  old : List Point
  after : List Point
  top : Point
  count : old.length = after.length
  support₁ : ∀ z ∈ old, below top z
  support₂ : ∀ z ∈ after, below top z
  face : ∃ z ∈ after, z.1 = top.1
  concord : Concord old after

theorem oneBlock (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (d : Nat) (defect : Defect r d) (b : Block) :
    weight b.old h + d ≤ weight b.after h + b.after.length * d := by
  let f := cover h b.top
  have q : weight b.old h ≤ weight b.old f := boundSum _ _ _ fun x hx ↦
    (sandwich r h u d defect b.top x (b.support₁ x hx)).1
  have k : weight b.old f ≤ weight b.after f :=
    roofOrder _ _ b.concord (fun i ↦ h (i,b.top.2)) (fun j ↦ h (b.top.1,j))
      (fun i j hij ↦ monotoneHeight r h u (i,b.top.2) (j,b.top.2) hij (Nat.le_refl _))
      (fun i j hij ↦ monotoneHeight r h u (b.top.1,i) (b.top.1,j) (Nat.le_refl _) hij)
  have g : ∃ z ∈ b.after, f z ≤ h z := by
    obtain ⟨⟨i,j⟩,hz,hz'⟩ := b.face
    change i = b.top.1 at hz'
    subst i
    exact ⟨(b.top.1,j),hz,Nat.min_le_right _ _⟩
  have p := freeUnit b.after f h d
    (fun z hz ↦ (sandwich r h u d defect _ _ (b.support₂ z hz)).2) g
  omega

theorem partition (r : Table Y) (h : Point → Nat) (u : Tight r h)
    (d : Nat) (defect : Defect r d) (bs : List Block) :
    weight bs (fun b ↦ weight b.old h) + bs.length * d ≤
      weight bs (fun b ↦ weight b.after h) + weight bs (fun b ↦ b.after.length) * d := by
  induction bs with
  | nil => simp [weight]
  | cons b bs ih =>
    have a := oneBlock r h u d defect b
    simp only [weight, List.map_cons, List.sum_cons, List.length_cons,
      Nat.succ_mul, Nat.add_mul] at *
    omega

end Envelope

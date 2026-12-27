import Seven

/-! Integer multiplicities at an arbitrary common scale. The link under study is
the first X lifespan date with the third X movement date. -/
namespace Link
open Seven Seven.X Seven.Y

def lowerC : Prices :=
  ⟨three 0 0 0, three (-1) (-1) 0, four 1 0 0 0, four 0 0 0 0, -1⟩

def lowerS : Prices :=
  ⟨three (-1) 0 0, three (-1) 0 0, four 2 1 0 0, four 0 0 0 (-1), 1⟩

theorem added (x v : X) (y w : Y) (hx : vX v ≤ tX x) (hy : vY w ≤ tY y) :
    lower lowerC x v y w ≤ C x v y w ∧ lower lowerS x v y w ≤ S x v y w := by
  revert hx hy
  cases x <;> cases v <;> cases y <;> cases w <;> decide

structure Atom where
  t : X
  v : X
  u : Y
  w : Y
  size : Int

def weight (es : List Atom) (f : Atom → Int) : Int := (es.map fun e => e.size * f e).sum

theorem add (es : List Atom) (f g : Atom → Int) :
    weight es (fun e => f e + g e) = weight es f + weight es g := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    simp only [weight, List.map_cons, List.sum_cons, Int.mul_add] at *
    omega

theorem scale (es : List Atom) (k : Int) (f : Atom → Int) :
    weight es (fun e => k * f e) = k * weight es f := by
  induction es with
  | nil => simp [weight]
  | cons e es ih =>
    simp only [weight, List.map_cons, List.sum_cons, Int.mul_add] at *
    grind

def histX (es : List Atom) (axis : Atom → X) (x : X) :=
  weight es (fun e => if axis e = x then 1 else 0)

def histY (es : List Atom) (axis : Atom → Y) (y : Y) :=
  weight es (fun e => if axis e = y then 1 else 0)

theorem sumX (es : List Atom) (axis : Atom → X) (p : X → Int) :
    weight es (fun e => p (axis e)) =
      p a * histX es axis a + p b * histX es axis b + p c * histX es axis c := by
  have split : (fun e => p (axis e)) = fun e =>
      p a * (if axis e = a then 1 else 0) + p b * (if axis e = b then 1 else 0) +
        p c * (if axis e = c then 1 else 0) := by
    funext e
    cases h : axis e <;> simp
  rw [split, add, add, scale, scale, scale]
  rfl

theorem sumY (es : List Atom) (axis : Atom → Y) (p : Y → Int) :
    weight es (fun e => p (axis e)) =
      p h * histY es axis h + p i * histY es axis i +
        p j * histY es axis j + p k * histY es axis k := by
  have split : (fun e => p (axis e)) = fun e =>
      p h * (if axis e = h then 1 else 0) + p i * (if axis e = i then 1 else 0) +
        p j * (if axis e = j then 1 else 0) + p k * (if axis e = k then 1 else 0) := by
    funext e
    cases eq : axis e <;> simp
  rw [split, add, add, add, scale, scale, scale, scale]
  rfl

def Good (e : Atom) : Prop :=
  0 ≤ e.size ∧ vX e.v ≤ tX e.t ∧ vY e.w ≤ tY e.u

structure Feasible (es : List Atom) (d : Int) : Prop where
  good : ∀ e ∈ es, Good e
  xt : ∀ x, histX es Atom.t x = 4*d
  xv : ∀ x, histX es Atom.v x = 4*d
  yu : ∀ y, histY es Atom.u y = 3*d
  yw : ∀ y, histY es Atom.w y = 3*d

def z (es : List Atom) := weight es fun e => extra e.t e.v
def cTotal (es : List Atom) := weight es fun e => C e.t e.v e.u e.w
def sTotal (es : List Atom) := weight es fun e => S e.t e.v e.u e.w

theorem totalPrice (es : List Atom) (d : Int) (ok : Feasible es d) (p : Prices) :
    weight es (fun e => lower p e.t e.v e.u e.w) =
    d * total p 0 + p.delta * z es := by
  unfold lower
  rw [add, add, add, add, sumX, sumX, sumY, sumY, scale]
  simp only [ok.xt, ok.xv, ok.yu, ok.yw, total, z]
  grind

theorem compare (es : List Atom) (f g : Atom → Int) (ok : ∀ e ∈ es, Good e)
    (bound : ∀ e, Good e → f e ≤ g e) : weight es f ≤ weight es g := by
  induction es with
  | nil => exact Int.le_refl 0
  | cons e es ih =>
    have he := ok e (by simp)
    have hs := ih (fun y hy => ok y (by simp [hy]))
    exact Int.add_le_add (Int.mul_le_mul_of_nonneg_left (bound e he) he.1) hs

theorem profile (es : List Atom) (d : Int) (ok : Feasible es d) :
    max (-7*d) (-5*d - z es) ≤ cTotal es ∧ max d (z es - 2*d) ≤ sTotal es := by
  have cert (p : Prices) (g : Atom → Int)
      (cut : ∀ e, Good e → lower p e.t e.v e.u e.w ≤ g e) :
      d * total p 0 + p.delta * z es ≤ weight es g := by
    rw [← totalPrice es d ok p]
    exact compare es _ _ ok.good cut
  have lc : d * total lowC 0 + lowC.delta * z es ≤ cTotal es :=
    cert lowC (fun e => C e.t e.v e.u e.w)
      (fun e f => (point e.t e.v e.u e.w f.2.1 f.2.2).1)
  have lc' : d * total lowerC 0 + lowerC.delta * z es ≤ cTotal es :=
    cert lowerC (fun e => C e.t e.v e.u e.w)
      (fun e f => (added e.t e.v e.u e.w f.2.1 f.2.2).1)
  have ls : d * total lowS 0 + lowS.delta * z es ≤ sTotal es :=
    cert lowS (fun e => S e.t e.v e.u e.w)
      (fun e f => (point e.t e.v e.u e.w f.2.1 f.2.2).2.1)
  have ls' : d * total lowerS 0 + lowerS.delta * z es ≤ sTotal es :=
    cert lowerS (fun e => S e.t e.v e.u e.w)
      (fun e f => (added e.t e.v e.u e.w f.2.1 f.2.2).2)
  change d * (-7) + 0 * z es ≤ _ at lc
  change d * (-5) + (-1) * z es ≤ _ at lc'
  change d * 1 + 0 * z es ≤ _ at ls
  change d * (-2) + 1 * z es ≤ _ at ls'
  omega


def control : Y → Y
  | h => i
  | i => k
  | j => j
  | k => h

def fixed (es : List Atom) : Prop := ∀ e ∈ es, e.w = control e.u

def knot (es : List Atom) (r : Int) : Prop :=
  Feasible es 1 ∧ fixed es ∧ z es = r ∧
  cTotal es = max (-7) (-5-r) ∧ sTotal es = max 1 (r-2)

def checked (es : List Atom) (r : Int) : Bool :=
  es.all (fun e => decide (0 ≤ e.size ∧ vX e.v ≤ tX e.t ∧ vY e.w ≤ tY e.u ∧ e.w = control e.u)) &&
  [a,b,c].all (fun x => decide (histX es Atom.t x = 4 ∧ histX es Atom.v x = 4)) &&
  [h,i,j,k].all (fun y => decide (histY es Atom.u y = 3 ∧ histY es Atom.w y = 3)) &&
  decide (z es = r ∧ cTotal es = max (-7) (-5-r) ∧ sTotal es = max 1 (r-2))

theorem fromCheck (es : List Atom) (r : Int) (p : checked es r = true) : knot es r := by
  simp only [checked, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at p
  obtain ⟨⟨⟨he,hx⟩,hy⟩,hs⟩ := p
  have xx (x : X) := hx x (by cases x <;> simp)
  have yy (y : Y) := hy y (by cases y <;> simp)
  exact ⟨⟨fun e f => ⟨(he e f).1,(he e f).2.1,(he e f).2.2.1⟩,
    fun x => (xx x).1, fun x => (xx x).2, fun y => (yy y).1, fun y => (yy y).2⟩,
    fun e f => (he e f).2.2.2, hs⟩

def zero : List Atom :=
  [⟨a,b,i,k,3⟩, ⟨a,b,k,h,1⟩, ⟨b,a,h,i,1⟩, ⟨b,a,j,j,3⟩, ⟨c,c,h,i,2⟩, ⟨c,c,k,h,2⟩]

def two : List Atom :=
  [⟨a,b,i,k,1⟩, ⟨a,b,k,h,1⟩, ⟨a,c,k,h,2⟩, ⟨b,a,j,j,3⟩, ⟨b,c,h,i,1⟩,
   ⟨c,a,h,i,1⟩, ⟨c,b,i,k,2⟩, ⟨c,c,h,i,1⟩]

def third : List Atom :=
  [⟨a,b,i,k,1⟩, ⟨a,c,k,h,3⟩, ⟨b,a,j,j,3⟩, ⟨b,b,h,i,1⟩, ⟨c,a,h,i,1⟩,
   ⟨c,b,i,k,2⟩, ⟨c,c,h,i,1⟩]

def last : List Atom :=
  [⟨a,c,h,i,1⟩, ⟨a,c,k,h,3⟩, ⟨b,a,h,i,1⟩, ⟨b,a,j,j,3⟩, ⟨c,b,h,i,1⟩, ⟨c,b,i,k,3⟩]

theorem witnesses : knot zero 0 ∧ knot two 2 ∧ knot third 3 ∧ knot last 4 := by
  exact ⟨fromCheck _ _ (by decide), fromCheck _ _ (by decide),
         fromCheck _ _ (by decide), fromCheck _ _ (by decide)⟩

def perm0 : X → X
  | a => b
  | b => a
  | c => c

def perm4 : X → X
  | a => c
  | b => a
  | c => b

theorem wholeLinks :
    (∀ e ∈ zero, e.v = perm0 e.t) ∧ (∀ e ∈ last, e.v = perm4 e.t) ∧
    (∀ x y, perm0 x = perm0 y → x = y) ∧ (∀ x y, perm4 x = perm4 y → x = y) ∧
    (∀ x y, control x = control y → x = y) := by
  refine ⟨?_,?_,?_,?_,?_⟩
  · simp [zero,perm0]
  · simp [last,perm4]
  all_goals intro x y; cases x <;> cases y <;> decide

theorem necessary (es : List Atom) (d : Int) (ok : Feasible es d)
    (hc : cTotal es = -7*d) (hs : sTotal es = d) :
    2*d ≤ z es ∧ z es ≤ 3*d := by
  obtain ⟨hc',hs'⟩ := profile es d ok
  omega

theorem strictGap (r d : Int) (hd : 0 < d) :
    (24007 * max (-7*d) (-5*d-r) + 144489 * max d (r-2*d) < 0 ↔
     24454*d < 24007*r ∧ 144489*r < 457027*d) := by
  omega


def repeatTable (d : Nat) (es : List Atom) : List Atom := (List.replicate d es).flatten

theorem combine (es fs : List Atom) (d e : Int)
    (ha : Feasible es d ∧ fixed es) (hb : Feasible fs e ∧ fixed fs) :
    (Feasible (es ++ fs) (d+e) ∧ fixed (es ++ fs)) ∧
    z (es ++ fs) = z es + z fs ∧ cTotal (es ++ fs) = cTotal es + cTotal fs ∧
    sTotal (es ++ fs) = sTotal es + sTotal fs := by
  have ap (f : Atom → Int) : weight (es ++ fs) f = weight es f + weight fs f := by
    simp [weight]
  refine ⟨⟨⟨?_,?_,?_,?_,?_⟩,?_⟩,ap _,ap _,ap _⟩
  · intro a ha'
    rcases List.mem_append.mp ha' with h1 | h2
    · exact ha.1.good a h1
    · exact hb.1.good a h2
  · intro x
    unfold histX
    rw [ap, ← histX.eq_def, ← histX.eq_def, ha.1.xt, hb.1.xt, Int.mul_add]
  · intro x
    unfold histX
    rw [ap, ← histX.eq_def, ← histX.eq_def, ha.1.xv, hb.1.xv, Int.mul_add]
  · intro y
    unfold histY
    rw [ap, ← histY.eq_def, ← histY.eq_def, ha.1.yu, hb.1.yu, Int.mul_add]
  · intro y
    unfold histY
    rw [ap, ← histY.eq_def, ← histY.eq_def, ha.1.yw, hb.1.yw, Int.mul_add]
  · intro a f
    rcases List.mem_append.mp f with h1 | h2
    · exact ha.2 a h1
    · exact hb.2 a h2

theorem replicate (es : List Atom) (d : Nat) (ha : Feasible es 1 ∧ fixed es) :
    (Feasible (repeatTable d es) d ∧ fixed (repeatTable d es)) ∧
    z (repeatTable d es) = d * z es ∧ cTotal (repeatTable d es) = d * cTotal es ∧
    sTotal (repeatTable d es) = d * sTotal es := by
  induction d with
  | zero =>
    refine ⟨⟨⟨?_,?_,?_,?_,?_⟩,?_⟩,?_,?_,?_⟩ <;>
      simp [repeatTable,z,histX,histY,cTotal,sTotal,weight,fixed]
  | succ d ih =>
    obtain ⟨ok,l,m,h⟩ := combine es (repeatTable d es) 1 d ha ih.1
    have he : repeatTable (d+1) es = es ++ repeatTable d es := by
      simp [repeatTable,List.replicate_succ]
    rw [he, Int.natCast_succ]
    rw [Int.add_comm 1] at ok
    refine ⟨ok,?_,?_,?_⟩ <;> simp only [Int.add_mul, Int.one_mul] <;> omega

theorem mix (es fs : List Atom) (x y i j : Int)
    (ha : knot es i) (hb : knot fs j) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    ∃ gs, Feasible gs (x+y) ∧ fixed gs ∧ z gs = x*i + y*j ∧
       cTotal gs = x * max (-7) (-5-i) + y * max (-7) (-5-j) ∧
       sTotal gs = x * max 1 (i-2) + y * max 1 (j-2) := by
  obtain ⟨a,za,ca,sa⟩ := replicate es x.toNat ⟨ha.1,ha.2.1⟩
  obtain ⟨b,zb,cb,sb⟩ := replicate fs y.toNat ⟨hb.1,hb.2.1⟩
  obtain ⟨ok,l,m,n⟩ := combine _ _ _ _ a b
  rw [Int.toNat_of_nonneg hx,Int.toNat_of_nonneg hy] at ok
  refine ⟨_,ok.1,ok.2,?_,?_,?_⟩
  · rw [l,za,zb,ha.2.2.1,hb.2.2.1,Int.toNat_of_nonneg hx,Int.toNat_of_nonneg hy]
  · rw [m,ca,cb,ha.2.2.2.1,hb.2.2.2.1,Int.toNat_of_nonneg hx,Int.toNat_of_nonneg hy]
  · rw [n,sa,sb,ha.2.2.2.2,hb.2.2.2.2,Int.toNat_of_nonneg hx,Int.toNat_of_nonneg hy]

/-- A rational weight r/d may use denominator 2d to interpolate the first two knots. -/
theorem attain (r d : Int) (hd : 0 < d) (hr : 0 ≤ r) (hu : r ≤ 4*d) :
    ∃ es, Feasible es (2*d) ∧ fixed es ∧ z es = 2*r ∧
      cTotal es = 2 * max (-7*d) (-5*d-r) ∧ sTotal es = 2 * max d (r-2*d) := by
  obtain ⟨a,b,c,f⟩ := witnesses
  by_cases hlo : r ≤ 2*d
  · obtain ⟨t,ok,hp,x,y,w⟩ := mix _ _ (2*d-r) r _ _ a b (by omega) hr
    rw [show 2*d-r+r = 2*d by omega] at ok
    refine ⟨t,ok,hp,?_⟩
    simp only [Int.max_def] at y w
    simp at y w
    omega
  by_cases hmid : r ≤ 3*d
  · obtain ⟨t,ok,hp,x,y,w⟩ := mix _ _ (6*d-2*r) (2*r-4*d) _ _ b c (by omega) (by omega)
    rw [show 6*d-2*r+(2*r-4*d) = 2*d by omega] at ok
    refine ⟨t,ok,hp,?_⟩
    simp only [Int.max_def] at y w
    simp at y w
    omega
  obtain ⟨t,ok,hp,x,y,w⟩ := mix _ _ (8*d-2*r) (2*r-6*d) _ _ c f (by omega) (by omega)
  rw [show 8*d-2*r+(2*r-6*d) = 2*d by omega] at ok
  refine ⟨t,ok,hp,?_⟩
  simp only [Int.max_def] at y w
  simp at y w
  omega

end Link

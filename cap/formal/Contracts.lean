import Selection
open Selection

example (u v k r : Int) (hu : 0 ≤ u) (hv : 0 < v) (h : u ≤ v) :
    0 < 796 * v - 43 * u ∧ 0 < 796 * v - 106 * u ∧
    (0 < 2 * (v - u) * (-113 * r - 398 * k) +
        u * ((342 * r - 334 * k) + max (233 * r - 419 * k) (186 * r - 356 * k)) ↔
      (796 * v - 43 * u) * k < (801 * u - 226 * v) * r ∨
      (796 * v - 106 * u) * k < (754 * u - 226 * v) * r) ∧
    (2 * (v - u) * (-113 * r - 398 * k) +
        u * ((342 * r - 334 * k) + max (233 * r - 419 * k) (186 * r - 356 * k)) < 0 ↔
      (801 * u - 226 * v) * r < (796 * v - 43 * u) * k ∧
      (754 * u - 226 * v) * r < (796 * v - 106 * u) * k) := signTest u v k r hu hv h

example (r k : Int) (hr : 0 < r) :
    (0 < score 1 1 k r ↔ 115 * k < 88 * r) ∧
    (score 1 1 k r = 0 ↔ 115 * k = 88 * r) := fullMean r k hr

example (q : Int) (hq : 0 < q) :
    (0 < score 1 1 768 q ↔ 1004 ≤ q) ∧ (score 1 1 768 q < 0 ↔ q ≤ 1003) :=
    omitted q hq

example : 0 < score 9233 10000 256 377 ∧ score 9233 10000 384 565 < 0 ∧
    score 288978 312985 256 377 = 0 := rounded

example (rows : List (Int × Int)) (cap : Int)
    (h : ∀ x ∈ rows, x.1 ≤ 0 ∧ x.2 ≤ cap) :
    (rows.map (fun x => x.1)).sum * cap ≤ (rows.map (fun x => x.1*x.2)).sum :=
  capPrices rows cap h

#print axioms Selection.sections
#print axioms Selection.signTest
#print axioms Selection.switch
#print axioms Selection.extreme
#print axioms Selection.fullMean
#print axioms Selection.omitted
#print axioms Selection.rounded
#print axioms Selection.capPrices

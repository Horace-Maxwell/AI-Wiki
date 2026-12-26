/** Work in the same coordinates as chain-rule-and-branch-sum.json. L is a scalar
 * objective. It can be negative. For the difference check vary only w. */
export function branchExample(w: number, x: number) {
  const u = w * x,
    a = u * u,
    b = 3 * u,
    L = a + b;
  const throughA = 2 * u * x,
    throughB = 3 * x,
    dw = throughA + throughB;
  const evaluate = (v: number) => (v * x) ** 2 + 3 * v * x;
  const h = 0.01,
    left = evaluate(w - h),
    right = evaluate(w + h);
  return {
    w,
    x,
    u,
    a,
    b,
    L,
    throughA,
    throughB,
    dw,
    h,
    left,
    right,
    estimate: (right - left) / (2 * h),
  };
}
export function branchCaptions(zh: boolean) {
  return zh
    ? [
        '固定输入 x = 2，权重 w = 1。先算出 u = 2，再把它分给两条路。上路得 4，下路得 6，加起来是 10。',
        '沿上路倒着走。L 对 a 的导数是 1，a 对 u 的导数是 2u，也就是 4。上路给 u 传回 4。',
        '下路再传回 3。在 u 处把它们加起来，得到 7。最后乘上 x = 2，权重的梯度就是 14。',
        '漏了下路就只能算出 8。把 w 从 0.99 改到 1.01，输出增加 0.28。用 0.28 除以 0.02，斜率是 14。',
      ]
    : [
        'With w = 1 and x = 2, both paths use u = 2. Add the square and triple to get 4 + 6 = 10.',
        'Follow the square back. L rises by 1 per unit of a. The slope of u² is 2u, or 4 here.',
        'The lower path adds 3. At u we have 4 + 3 = 7. Multiply by x = 2 to get the gradient at w, 14.',
        'Skip the lower path and you’d get 8. Check with w = 0.99 and 1.01. The output rises by 0.28 over 0.02, a slope of 14.',
      ];
}

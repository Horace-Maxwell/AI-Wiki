import { test, expect, type Page } from '@playwright/test';
import { timeline } from '../../src/data/timeline';

async function expectHistory(page: Page, decade: number, direction?: string, category?: string) {
  const expected = timeline
    .filter(
      (event) =>
        (event.endYear ?? event.year) >= decade &&
        event.year < decade + 10 &&
        (!direction || event.directions.some((value) => value === direction)) &&
        (!category || event.category === category),
    )
    .map((event) => event.id)
    .sort();
  await expect
    .poll(() =>
      page
        .locator('.history-entry:visible')
        .evaluateAll((nodes) => nodes.map((node) => node.id).sort()),
    )
    .toEqual(expected);
}
test('learning foundations preserve complete bilingual reading, search and numerical examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['machine-learning', '本程序推断只使用已拟合参数；重新学习需要显式调用fit并提供配对经验。', 2],
    ['empirical-risk', '不是。精确优化样本目标不保证总体最优。', 6],
    ['generalization', '21%；变化来自混合权重。', 4],
    ['polynomial-regression', '多项式匹配这些观测响应，新输入表现仍需评估。', 5],
    ['elastic-net', 'lambda=1，l1_ratio=0.3。', 4],
    ['multinomial-logistic', '概率和本章斜率惩罚均不变。', 6],
    ['overfitting', '它对独立新标签的错误仍为二分之一，选择可以产生完美验证分数。', 6],
    ['generalized-linear-models', '预期次数6，实际次数仍有随机性。', 5],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'machine-learning') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-machine-learning-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'elastic-net')
      await page.screenshot({ path: '/tmp/ai-wiki-elastic-net-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('ERM');
  await page.locator('.search-results a[href="/zh/wiki/empirical-risk/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/empirical-risk\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/generalization/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/generalization\/$/);
  expect(errors).toEqual([]);
});

test('learning theory and discriminants preserve bilingual reading, numerical models and history', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['pac-learning', '在规定假设下，训练产生总体错误超过 20% 输出的概率至多为 5%。', 6],
    ['nearest-centroid', '每个点都平局，全部交给训练中先出现的类别。', 3],
    ['linear-discriminant-analysis', '能；对数先验改变分数截距。', 5],
    ['quadratic-discriminant', '协方差为 I 的类；二维中后验为 4/5。', 5],
    ['robust-regression', '不能，回归得分仍把截断残差乘以预测变量。', 5],
    ['quantile-regression', '分别拟合的直线可能交叉，优化成功不保证分位顺序或条件覆盖。', 4],
    ['vc-dimension', '没有。一组不共线三角形被打散就提供下界，上界需要排除每个四点集。', 6],
    ['online-learning', '1，比较的是整段序列中固定的一位专家。', 6],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'quadratic-discriminant') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-qda-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'online-learning')
      await page.screenshot({ path: '/tmp/ai-wiki-online-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('VC');
  await page.locator('.search-results a[href="/zh/wiki/vc-dimension/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/vc-dimension\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/pac-learning/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/pac-learning\/$/);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1970');
  await expect(page.locator('#regression-quantiles-1978 [data-date-precision="month"]')).toHaveText(
    '1978-01 · 精度: 月',
  );
  await page.locator('#regression-quantiles-1978 a[href="/zh/wiki/quantile-regression/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/quantile-regression\/$/);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1980');
  await expect(
    page.locator('#valiant-learnable-journal-1984 [data-date-precision="month"]'),
  ).toHaveText('1984-11 · 精度: 月');
  expect(errors).toEqual([]);
});

test('tree ensembles and cost decisions preserve bilingual reading and numerical models', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['cart', '1/24，因为收缩少三个叶子。', 5],
    ['id3-c45', '弱传感器，因为稀有分裂低于平均增益。', 4],
    ['bagging', '1/3：只有记录 2 缺席。', 6],
    ['random-forests', '不说明。拟合模型与并列规则可以把全部功劳分给两个冗余信号中的一个。', 6],
    ['adaboost', '停止，不添加它，也不改变样本权重。', 6],
    ['cost-sensitive-learning', '预测正类：期望代价0.8，低于预测负类的1.8。', 4],
    ['imbalanced-learning', '从 4/9 降为 76/571。', 4],
    ['extra-trees', '4/5，因为间隙占总范围的十分之八。', 5],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'random-forests') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-forest-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'cost-sensitive-learning')
      await page.screenshot({ path: '/tmp/ai-wiki-cost-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('AdaBoost');
  await page.locator('.search-results a[href="/zh/wiki/adaboost/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/adaboost\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/online-learning/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/online-learning\/$/);
  expect(errors).toEqual([]);
});

test('boosting, stacking and kernels preserve bilingual reading and numerical models', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['stacking', '不是。这是元模型的训练成绩，应在独立数据上评价整个组合。', 5],
    ['isolation-forest', '1/2，因为分母是 c(4)=13/6。', 4],
    ['kernel-trick', '不够，每个有限 Gram 矩阵还必须是 PSD。', 6],
    ['gradient-boosting', '每次较小更新都会改变后续树的拟合残差。', 6],
    ['xgboost', '1/4，通过净增益严格为正的检查。', 5],
    ['svm', '不必。该约束来自对自由且未惩罚的截距最小化。', 8],
    ['catboost', '不足以。它证明一项具体依赖被排除，不是普遍统计保证。', 4],
    ['lightgbm', '不，平方均值等于 64 加估计方差。', 5],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'stacking') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-stacking-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'kernel-trick') await page.screenshot({ path: '/tmp/ai-wiki-kernel-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('OOF');
  await page.locator('.search-results a[href="/zh/wiki/stacking/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/stacking\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/ridge-regression/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/ridge-regression\/$/);
  expect(errors).toEqual([]);
});

test('kernel models and clustering preserve bilingual reading and numerical models', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['kernel-ridge', 'n 倍 lambda。', 6],
    ['support-vector-regression', '不，边界系数可以为零，主例 C=2 就展示了这一点。', 6],
    ['one-class-svm', '不违反：1/4 ≤ 3/8 ≤ 1/2。', 5],
    ['unsupervised-learning', '不能。它们完整的可观测分布相同。', 4],
    ['kmeans-initialization', '不能。它约束规定随机选择下的平方距离成本期望。', 4],
    ['hierarchical-clustering', '不包含，真实高度 √27 大于 5，应比较 27 与 25。', 4],
    ['dbscan', '不必。它可能有两种边界归属，但不能继续密度扩展。', 4],
    ['hdbscan', '合格子分量延续父簇身份，离开的点记录退出时刻。', 6],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'dbscan') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-dbscan-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'hierarchical-clustering')
      await page.screenshot({ path: '/tmp/ai-wiki-hierarchical-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('DBSCAN');
  await page.locator('.search-results a[href="/zh/wiki/dbscan/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dbscan\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/unsupervised-learning/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/unsupervised-learning\/$/);
  expect(errors).toEqual([]);
});

test('cluster evaluation and representation methods preserve bilingual reading and numerical models', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['gaussian-mixtures', '没有。实际例子从分开的均值出发得到更高似然。', 5],
    ['cluster-evaluation', '筛选规则和保留覆盖率，因为被评估的人群变了。', 4],
    ['spectral-clustering', '返回的特征对近似满足矩阵方程。', 6],
    ['local-outlier-factor', '259/24，即邻居平均密度除以自身密度。', 4],
    ['manifold-learning', '选定矩阵分解准确，但图仍可能编码了错误几何。', 6],
    ['kernel-pca', 'v 除以 lambda 的平方根。', 6],
    ['ica', '只能说明不区分正负号的方向检查通过，输出仍可能依赖。', 4],
    ['nmf', '可行因子满足一阶 KKT 条件，但联合改变因子仍能降低损失。', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'cluster-evaluation') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-cluster-evaluation-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'spectral-clustering')
      await page.screenshot({ path: '/tmp/ai-wiki-spectral-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('ARI');
  await page.locator('.search-results a[href="/zh/wiki/cluster-evaluation/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/cluster-evaluation\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/unsupervised-learning/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/unsupervised-learning\/$/);
  expect(errors).toEqual([]);
});

test('computing foundations and manifold methods preserve bilingual reading and numerical models', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['tsne', '只满足所述驻点停止条件；实际另一初始化的 KL 更低。', 4],
    ['umap', '0.64，使用模糊并集，之后不做全局归一化。', 4],
    ['python-ai', '列出的改变都不允许：倒序 CSV 行或修改留出标签。', 4],
    ['algorithms-complexity', '非空输入随 n 增长时为 Theta(n)。', 4],
    ['data-structures', '(0,10)：没有活跃记录，但堆内存储十项。', 3],
    ['recursion-dynamic-programming', '不能；上一步影响合法后续，必须在状态中表示。', 4],
    ['numpy-arrays', '向量按 (1,3) 对齐，两个单例轴分别扩展。', 2],
    ['dataframes', '2、1、0、0', 2],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'numpy-arrays') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-numpy-arrays-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'dataframes')
      await page.screenshot({ path: '/tmp/ai-wiki-dataframes-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('ndarray');
  await page.locator('.search-results a[href="/zh/wiki/numpy-arrays/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/numpy-arrays\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/dataframes/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dataframes\/$/);
  expect(errors).toEqual([]);
});

test('reproducible computing workflows preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['vectorization', '它限制距离临时存储，同时保留编译后的内层操作。', 4],
    ['random-seeds', '完整 getstate 结果及兼容的实现上下文。', 2],
    ['data-formats', '明确写出 reading:null，并提供其他必需字段。', 2],
    ['sql-ai', '不能：发生与可用时间都必须早于预测。', 3],
    ['git-reproducibility', '不必；执行结果还依赖已跟踪快照之外的数据。', 2],
    ['environments', '身份不同；实际工作负载在单独记录的解释器下通过。', 2],
    ['testing-numerical-code', '两者可能局部一致，但都不符合预定目标。', 4],
    ['debugging-models', '更新是否作用于预测真正使用的参数。', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'sql-ai') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-sql-ai-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'debugging-models')
      await page.screenshot({ path: '/tmp/ai-wiki-debugging-models-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('SQL');
  await page.locator('.search-results a[href="/zh/wiki/sql-ai/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/sql-ai\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/dataframes/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dataframes\/$/);
  expect(errors).toEqual([]);
});

test('computing and tensor chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['profiling', 'build_and_query', 2],
    ['parallel-computing', '原输入位置或稳定ID。', 3],
    ['gpu-computing', '全组协作加载分块，并要求一致同步。', 3],
    ['notebook-practice', '不能；需要在新内核运行当前源码。', 2],
    ['matrix-calculus', 'd×p', 3],
    ['tensors', 'transpose(X,(1,0,2))', 3],
    ['tensor-products', 'B ⊗ A', 3],
    ['limits-continuity', '2', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'tensor-products') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-tensor-products-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'matrix-calculus')
      await page.screenshot({ path: '/tmp/ai-wiki-matrix-calculus-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('Kronecker');
  await page.locator('.search-results a[href="/zh/wiki/tensor-products/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/tensor-products\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/matrix-calculus/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/matrix-calculus\/$/);
  expect(errors).toEqual([]);
});

test('quadrature and optimization chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['integration', '2x³', 4],
    ['lagrange-multipliers', '不必，符号不受此限制。', 4],
    ['kkt', '可以。', 4],
    ['duality', '当前上下界尚未相遇，最优对偶间隙仍可能为零。', 4],
    ['newton-method', '不保证；需用线搜索等方式检查实际步长。', 4],
    ['coordinate-descent', '刚更新的 x。', 4],
    ['proximal-methods', 'tλ', 4],
    ['constrained-optimization', '不能；投影使用由约束决定的加法阈值。', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'integration') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-integration-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'constrained-optimization')
      await page.screenshot({ path: '/tmp/ai-wiki-constrained-optimization-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('Simpson');
  await page.locator('.search-results a[href="/zh/wiki/integration/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/integration\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/derivatives/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/derivatives\/$/);
  expect(errors).toEqual([]);
});

test('numerical and inference chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['finite-differences', '不会，舍入和求值噪声可能主导。', 3],
    ['fourier-transform', '更密频率采样，没有新观测。', 3],
    ['differential-equations', '不保证，稳定步长仍可能有较大近似误差。', 3],
    ['monte-carlo-integration', '乘以四。', 3],
    ['concentration-inequalities', '不能。', 3],
    ['credible-intervals', '声明模型下成功率的后验概率。', 3],
    ['p-values', '不给。', 3],
    ['statistical-power', '不等于。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'fourier-transform') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-fourier-transform-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'credible-intervals')
      await page.screenshot({ path: '/tmp/ai-wiki-credible-intervals-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('FFT');
  await page.locator('.search-results a[href="/zh/wiki/fourier-transform/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/fourier-transform\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/convolution/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/convolution\/$/);
  expect(errors).toEqual([]);
});

test('selection and information chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['multiple-testing', '到最后通过的名次。', 3],
    ['permutation-tests', '应计入，也计同样极端的并列。', 3],
    ['sampling-bias', '不会，可能更集中于错误目标。', 3],
    ['mutual-information', '可以，例如 XOR。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'multiple-testing') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-multiple-testing-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'sampling-bias')
      await page.screenshot({ path: '/tmp/ai-wiki-sampling-bias-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('Bonferroni');
  await page.locator('.search-results a[href="/zh/wiki/multiple-testing/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/multiple-testing\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/p-values/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/p-values\/$/);
  expect(errors).toEqual([]);
});

test('maximum entropy and graphical chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['maximum-entropy', '没有，这些选择定义问题。', 3],
    ['bayesian-networks', '不会，特殊参数可增加独立性。', 3],
    ['markov-random-fields', '不必，全局归一化。', 3],
    ['factor-graphs', '会，形成四边环。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'factor-graphs') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-factor-graphs-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'bayesian-networks')
      await page.screenshot({ path: '/tmp/ai-wiki-bayesian-networks-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('sum-product');
  await page.locator('.search-results a[href="/zh/wiki/factor-graphs/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/factor-graphs\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/markov-random-fields/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/markov-random-fields\/$/);
  expect(errors).toEqual([]);
});

test('message passing and stochastic inference chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['belief-propagation', '不能。', 3],
    ['expectation-maximization', '不能。', 3],
    ['markov-chains', '不能，周期翻转链就是反例。', 3],
    ['mcmc', '不能，链可能以错误分布为目标。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'belief-propagation') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-belief-propagation-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'mcmc') await page.screenshot({ path: '/tmp/ai-wiki-mcmc-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('loopy BP');
  await page.locator('.search-results a[href="/zh/wiki/belief-propagation/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/belief-propagation\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/markov-random-fields/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/markov-random-fields\/$/);
  expect(errors).toEqual([]);
});

test('importance weighting, variational inference and Bayesian prediction chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['importance-sampling', '观察权重相同；仍可能漏掉未访问区域。', 3],
    ['variational-inference', '协方差为零，而非1/12。', 3],
    ['gaussian-processes', '它另含1/4的独立观察噪声方差。', 3],
    ['bayesian-decision-theory', '完美检查，风险1/2。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'importance-sampling') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-importance-sampling-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'gaussian-processes')
      await page.screenshot({ path: '/tmp/ai-wiki-gaussian-processes-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('SNIS');
  await page.locator('.search-results a[href="/zh/wiki/importance-sampling/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/importance-sampling\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/sampling-bias/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/sampling-bias\/$/);
  expect(errors).toEqual([]);
});

test('semi-supervised, survival, ranking and active learning chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['semi-supervised-learning', '不能；收敛的捷径图仍把节点3分错。', 3],
    ['survival-analysis', '存活率估计保持5/12。', 3],
    ['learning-to-rank', '成对分数差及其logistic损失。', 3],
    ['active-learning', '在无噪假设下只剩一个阈值。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'semi-supervised-learning') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-semi-supervised-learning-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'survival-analysis')
      await page.screenshot({ path: '/tmp/ai-wiki-survival-analysis-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('label propagation');
  await page.locator('.search-results a[href="/zh/wiki/semi-supervised-learning/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/semi-supervised-learning\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/spectral-clustering/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/spectral-clustering\/$/);
  expect(errors).toEqual([]);
});

test('multi-label, multi-task and transfer chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['multi-label-learning', '不需要；加法风险取决于边缘概率。', 3],
    ['multi-task-learning', '两个拟合均值的平均。', 3],
    ['transfer-learning', '源表示只保留第一坐标。', 3],
    ['domain-adaptation', '目标标签机制改变，尽管输入比例相同。', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'multi-label-learning') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-multi-label-learning-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'transfer-learning')
      await page.screenshot({ path: '/tmp/ai-wiki-transfer-learning-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('binary relevance');
  await page.locator('.search-results a[href="/zh/wiki/multi-label-learning/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/multi-label-learning\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/bernoulli-binomial/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/bernoulli-binomial\/$/);
  expect(errors).toEqual([]);
});

test('neuron, MLP, approximation and activation chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['artificial-neuron', '3/4', 3],
    ['multilayer-perceptron', '绝对差值 |x1−x2|', 3],
    ['universal-approximation', '6', 3],
    ['sigmoid-tanh', '伯努利交叉熵', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'artificial-neuron') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-artificial-neuron-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'universal-approximation')
      await page.screenshot({ path: '/tmp/ai-wiki-universal-approximation-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('preactivation');
  await page.locator('.search-results a[href="/zh/wiki/artificial-neuron/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/artificial-neuron\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/chain-rule/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/chain-rule\/$/);
  expect(errors).toEqual([]);
});

test('rectifiers, smooth gates, forward batches and binary loss chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['relu', '1/16', 3],
    ['gelu-silu', '门控输出的方差', 3],
    ['forward-pass', '3×2', 3],
    ['binary-cross-entropy', '1/2', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'relu') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-relu-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'binary-cross-entropy')
      await page.screenshot({ path: '/tmp/ai-wiki-binary-cross-entropy-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('rectified linear unit');
  await page.locator('.search-results a[href="/zh/wiki/relu/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/relu\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/artificial-neuron/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/artificial-neuron\/$/);
  expect(errors).toEqual([]);
});

test('initialization, moment scaling and vanishing gradient chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['initialization', '不必然，梯度包含输出权重', 3],
    ['xavier-initialization', '1/2和3/2', 3],
    ['he-initialization', '二阶矩', 3],
    ['vanishing-gradients', '能，方向很重要', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'initialization') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-initialization-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'he-initialization')
      await page.screenshot({ path: '/tmp/ai-wiki-he-initialization-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('parameter initialization');
  await page.locator('.search-results a[href="/zh/wiki/initialization/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/initialization\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/multilayer-perceptron/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/multilayer-perceptron\/$/);
  expect(errors).toEqual([]);
});

test('gradient growth, clipping, minibatches and training counter chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['exploding-gradients', '能，如三角矩阵例子', 3],
    ['gradient-clipping', '不能，标量反例结果不同', 3],
    ['minibatches', '是，尽管所选值存在依赖', 3],
    ['epochs-steps', '4', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'exploding-gradients') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-exploding-gradients-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'epochs-steps')
      await page.screenshot({ path: '/tmp/ai-wiki-epochs-steps-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('gradient explosion');
  await page.locator('.search-results a[href="/zh/wiki/exploding-gradients/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/exploding-gradients\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/vanishing-gradients/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/vanishing-gradients\/$/);
  expect(errors).toEqual([]);
});

test('weight decay, dropout, early stopping and batch normalization chapters preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['weight-decay', 'P为单位矩阵且系数约定相同', 3],
    ['dropout', '9/2', 3],
    ['early-stopping', '第2轮的7/8', 3],
    ['batch-normalization', '2/3', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'weight-decay') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-weight-decay-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'batch-normalization')
      await page.screenshot({ path: '/tmp/ai-wiki-batch-normalization-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('weight decay');
  await page.locator('.search-results a[href="/zh/wiki/weight-decay/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/weight-decay\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/regularization/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/regularization\/$/);
  expect(errors).toEqual([]);
});

test('normalization axes, channel groups and residual gradient paths preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['layer-normalization', '(D,)', 3],
    ['group-normalization', '4', 3],
    ['residual-connections', '合并返回输入本身', 3],
    ['skip-connections', '0', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'layer-normalization') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-layer-normalization-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'group-normalization')
      await page.screenshot({ path: '/tmp/ai-wiki-group-normalization-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('LayerNorm');
  await page.locator('.search-results a[href="/zh/wiki/layer-normalization/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/layer-normalization\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/batch-normalization/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/batch-normalization\/$/);
  expect(errors).toEqual([]);
});

test('shared parameters, embedding tables, receptive fields and pooling preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['parameter-sharing', '12', 3],
    ['embedding-layers', '(0,-2/3)', 3],
    ['receptive-fields', '0,2,4', 3],
    ['pooling', '2', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'parameter-sharing') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-parameter-sharing-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'pooling') await page.screenshot({ path: '/tmp/ai-wiki-pooling-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('tied weights');
  await page.locator('.search-results a[href="/zh/wiki/parameter-sharing/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/parameter-sharing\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/backpropagation/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/backpropagation\/$/);
  expect(errors).toEqual([]);
});

test('RNN, BPTT, LSTM and GRU state computations preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['rnn', '在参数不变时传递终态', 3],
    ['bptt', '77/48', 3],
    ['lstm', '27/64', 3],
    ['gru', '(1/2,3/4)', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'rnn') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-rnn-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'gru') await page.screenshot({ path: '/tmp/ai-wiki-gru-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('RNN');
  await page.locator('.search-results a[href="/zh/wiki/rnn/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/rnn\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/parameter-sharing/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/parameter-sharing\/$/);
  expect(errors).toEqual([]);
});

test('bidirectional context, debugging, learning curves and momentum methods preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['bidirectional-rnn', '原位置1的反向状态', 3],
    ['neural-network-debugging', '声明的更新是否实际执行', 3],
    ['learning-curves', '指定划分之间的波动', 3],
    ['sgd', '不保证；它是期望恒等式', 3],
    ['momentum', '后续优化轨迹', 3],
    ['nesterov', '前瞻坐标p', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    if (slug === 'nesterov') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-nesterov-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'learning-curves') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-learning-curves-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('NAG');
  await page.locator('.search-results a[href="/zh/wiki/nesterov/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/nesterov\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/momentum/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/momentum\/$/);
  expect(errors).toEqual([]);
});

test('adaptive optimizer state and learning-rate schedules preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['adagrad', '各坐标的梯度平方', 3],
    ['rmsprop', '乘以rho衰减', 3],
    ['adam', '能，一阶矩可能保留此前梯度', 3],
    ['adamw', '它对矩历史的贡献', 3],
    ['learning-rate-schedules', '索引2，即第三次更新', 3],
    ['warmup', '不能，后续乘子仍不稳定', 3],
    ['cosine-annealing', '调度相位，保留权重', 3],
    ['cyclical-learning-rates', '上升长度加下降长度', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'adagrad') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-adagrad-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'cyclical-learning-rates') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-cyclical-learning-rates-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('AdaGrad');
  await page.locator('.search-results a[href="/zh/wiki/adagrad/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/adagrad\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/sgd/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/sgd\/$/);
  expect(errors).toEqual([]);
});

test('search budgets and training workflow semantics preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['hyperparameter-search', '验证数据', 3],
    ['bayesian-optimization', '未查询候选上的期望改进', 3],
    ['population-based-training', '接收成员先前的计算', 3],
    ['mixed-precision', '在反向乘法丢失数值之前', 3],
    ['gradient-accumulation', '各微批次权重质量占总质量的比例', 3],
    ['activation-checkpointing', '相关前向函数与状态', 3],
    ['curriculum-learning', '每个检查点都算相同最终目标损失', 3],
    ['label-smoothing', '是，在1−ε之外还分到ε/K', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'population-based-training') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-population-based-training-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'activation-checkpointing') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-activation-checkpointing-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('PBT');
  await page.locator('.search-results a[href="/zh/wiki/population-based-training/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/population-based-training\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/momentum/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/momentum\/$/);
  expect(errors).toEqual([]);
});

test('augmentation, interpolation and neural architecture experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['mixup', '在混合输入上', 3],
    ['cutmix', '真正替换的裁剪后区域', 3],
    ['sam-optimization', '更新近似中省略该导数', 3],
    ['loss-landscapes', '坐标Hessian锐度', 3],
    ['double-descent', '设计矩阵中的小奇异值', 3],
    ['neural-tangent-kernel', '初始Jacobian J₀', 3],
    ['lottery-ticket', '把保留值恢复到原始初始化', 3],
    ['neural-architecture-search', '在声明种子间平均的验证数据结果', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'mixup') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-mixup-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'double-descent') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-double-descent-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('Mixup');
  await page.locator('.search-results a[href="/zh/wiki/mixup/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/mixup\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/label-smoothing/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/label-smoothing\/$/);
  expect(errors).toEqual([]);
});

test('efficient architectures, selective scans and graph experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['efficient-architectures', '中间没有非线性，且普通核满足分解形式', 3],
    ['mixture-of-experts', '全部路由分数', 3],
    ['expert-routing', '分配计数、接收计数和溢出', 3],
    ['state-space-models', '线性系数固定且初始状态为零', 3],
    ['mamba', '仿射映射复合具有结合律', 3],
    ['graph-neural-networks', '一致重编号特征与边，输出相应重编号', 3],
    ['graph-convolutions', '增广度数的平方根', 3],
    ['graph-attention', '共同可用邻居键的排序', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'graph-attention') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-graph-attention-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'mamba') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-mamba-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('GAT');
  await page.locator('.search-results a[href="/zh/wiki/graph-attention/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/graph-attention\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/graph-convolutions/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/graph-convolutions\/$/);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('2020');
  await page.getByLabel('事件类型', { exact: true }).selectOption('research');
  await page.getByLabel('技术方向', { exact: true }).selectOption('language');
  await expectHistory(page, 2020, 'language', 'research');
  const event = page.locator('#mamba3-preprint-2026');
  await expect(event.locator('[data-date-precision="day"]')).toHaveText('2026-03-16 · 精度: 日');
  await event.getByRole('link', { name: 'Mamba-3首版预印本提交', exact: true }).click();
  await expect(page).toHaveURL(/#mamba3-preprint-2026$/);
  await page.goto('/en/history/#mamba3-preprint-2026');
  await expect(page.locator('#mamba3-preprint-2026 [data-date-precision="day"]')).toHaveText(
    '2026-03-16 · Precision: day',
  );
  await page.locator('#mamba3-preprint-2026 a[href="/en/wiki/mamba/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/mamba\/$/);
  expect(errors).toEqual([]);
});

test('geometric structure, neural dynamics and representation experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['message-passing', '只连接图ID相同的节点', 3],
    ['equivariant-networks', '整体缩放两倍', 3],
    ['neural-odes', '指定求解器与步数产生的映射', 3],
    ['capsule-networks', '一个低层胶囊对所有父胶囊的系数', 3],
    ['energy-based-networks', '共同能量平移不改变归一化概率或NLL', 3],
    ['representation-learning', '它丢弃了承载标签的坐标', 3],
    ['distributed-representations', '共享真实因素且拟合设计满秩', 3],
    ['autoencoders', '每个输入的重建', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'message-passing') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-message-passing-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'representation-learning') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-representation-learning-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MPNN');
  await page.locator('.search-results a[href="/zh/wiki/message-passing/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/message-passing\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/graph-neural-networks/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/graph-neural-networks\/$/);
  expect(errors).toEqual([]);
});

test('regularized autoencoders and self-supervised learning experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['denoising-autoencoders', '扰动前的干净输入', 3],
    ['sparse-autoencoders', '各隐藏单元在声明批次上的平均激活', 3],
    ['contractive-autoencoders', '这些输入上测得的局部编码灵敏度较小', 3],
    ['contrastive-learning', '它可能消去另一任务需要的信息', 3],
    ['infonce', '期望交叉熵损失非负', 3],
    ['simclr', '锚点自己', 3],
    ['moco', '对刚更新查询参数取EMA', 3],
    ['byol', '不能，匹配非零常向量也有零损失', 3],
    ['simsiam', '缓存固定目标数组，再扰动在线参数', 3],
    ['barlow-twins', '受惩罚的坍塌表示仍可能是驻点', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'infonce') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-infonce-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'barlow-twins') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-barlow-twins-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('InfoNCE');
  await page.locator('.search-results a[href="/zh/wiki/infonce/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/infonce\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/simclr/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/simclr\/$/);
  expect(errors).toEqual([]);
});

test('representation learning, masked reconstruction and metric experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['vicreg', '它仍可能是零梯度驻点', 3],
    ['dino', '减去逐输出维度的中心向量', 3],
    ['masked-autoencoders', '在可见图块处', 3],
    ['predictive-coding', '为固定观测更新 r 和 s', 3],
    ['metric-learning', '不同输入的距离可能为零', 3],
    ['triplet-loss', '4', 3],
    ['siamese-networks', '两路输入使用同一套编码器参数', 3],
    ['disentanglement', '与所选坐标块的对齐变差', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'vicreg') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-vicreg-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'masked-autoencoders') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await expect
        .poll(() =>
          page
            .locator('.article-prose figure:not([data-anim]) img')
            .evaluate((img: HTMLImageElement) => img.currentSrc),
        )
        .toContain('zh-mobile.svg');
      await page.screenshot({ path: '/tmp/ai-wiki-masked-autoencoders-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('VICReg');
  await page.locator('.search-results a[href="/zh/wiki/vicreg/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/vicreg\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/barlow-twins/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/barlow-twins\/$/);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('2020');
  await page.getByLabel('事件类型', { exact: true }).selectOption('research');
  await page.getByLabel('技术方向', { exact: true }).selectOption('vision');
  await expectHistory(page, 2020, 'vision', 'research');
  const event = page.locator('#dinov3-preprint-2025');
  await expect(event.locator('[data-date-precision="day"]')).toHaveText('2025-08-13 · 精度: 日');
  await event.getByRole('link', { name: 'DINOv3 首版预印本提交', exact: true }).click();
  await expect(page).toHaveURL(/#dinov3-preprint-2025$/);
  await page.goto('/en/history/#dinov3-preprint-2025');
  await expect(page.locator('#dinov3-preprint-2025 [data-date-precision="day"]')).toHaveText(
    '2025-08-13 · Precision: day',
  );
  await page.locator('#dinov3-preprint-2025 a[href="/en/wiki/dino/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/dino\/$/);
  expect(errors).toEqual([]);
});

test('representation audits, multi-view and semi-supervised experiments preserve bilingual reading and executable examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['representation-collapse', '它们仍可能只沿一个方向变化', 3],
    ['linear-probes', '在该协议下，所测读出可以访问标签信息', 3],
    ['embedding-evaluation', '0.5', 3],
    ['multiview-learning', '不够，对应行必须是配对观测', 3],
    ['clustering-self-supervision', '原型软质量平衡，但样本没有被区分', 3],
    ['pseudo-labeling', '只保留有标签损失与梯度', 3],
    ['consistency-regularization', '不能，常数预测器也满足', 3],
    ['self-distillation', '不保证，需要受控评估', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (await page.locator('.article-prose figure:not([data-anim]) img').count()) {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
    }
    await page.locator('[data-language-switch]').click();
    if (slug === 'embedding-evaluation') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-embedding-evaluation-desktop.png' });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'pseudo-labeling') {
      await page.locator('.article-prose figure:not([data-anim]) img').scrollIntoViewIfNeeded();
      expect(
        await page
          .locator('.article-prose figure:not([data-anim]) img')
          .evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
      ).toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-pseudo-labeling-mobile.png' });
    }
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MTEB');
  await page.locator('.search-results a[href="/zh/wiki/embedding-evaluation/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/embedding-evaluation\/$/);
  await page.locator('.article-prose a[href="/zh/wiki/linear-probes/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/linear-probes\/$/);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('2020');
  await page.getByLabel('事件类型', { exact: true }).selectOption('research');
  await page.getByLabel('技术方向', { exact: true }).selectOption('evaluation');
  await expectHistory(page, 2020, 'evaluation', 'research');
  const event = page.locator('#mteb-preprint-2022');
  await expect(event.locator('[data-date-precision="day"]')).toHaveText('2022-10-13 · 精度: 日');
  await event.getByRole('link', { name: 'MTEB 首版预印本提交', exact: true }).click();
  await expect(page).toHaveURL(/#mteb-preprint-2022$/);
  await page.goto('/en/history/#mteb-preprint-2022');
  await expect(page.locator('#mteb-preprint-2022 [data-date-precision="day"]')).toHaveText(
    '2022-10-13 · Precision: day',
  );
  await page.locator('#mteb-preprint-2022 a[href="/en/wiki/embedding-evaluation/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/embedding-evaluation\/$/);
  expect(errors).toEqual([]);
});

test('thought history and representation geometry preserve bilingual reading and BCE chronology', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['representation-geometry', '中心化列都张成了整个相同的样本子空间', 3],
    ['ancient-logic', '全称陈述为真，但不能推出存在性', 0],
    ['leibniz-calculus', '事实前提，以及规则是否适用于情境', 0],
    ['babbage-lovelace', '她考虑了对适当表示的非数值关系进行操作', 0],
    ['hilbert-program', '该推导遵循指定公理与规则', 0],
    ['godel-incompleteness', '不矛盾，形式系统已经改变', 0],
    ['church-lambda-history', '它们除束缚变量重命名外相同', 0],
    ['hebb-history', '指定刺激协议下记录响应的持久变化', 0],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.locator('[data-language-switch]').click();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose h2').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'representation-geometry') {
      const chart = page.locator('.article-prose figure:not([data-anim]) img');
      await chart.scrollIntoViewIfNeeded();
      await expect
        .poll(() => chart.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0))
        .toBe(true);
      await page.screenshot({ path: '/tmp/ai-wiki-representation-geometry-mobile.png' });
    }
    if (slug === 'church-lambda-history')
      await page.screenshot({ path: '/tmp/ai-wiki-church-history-mobile.png' });
    await expect(page.locator('astro-error-overlay,.katex-error')).toHaveCount(0);
  }
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('bce');
  await expect(page.locator('.history-entry:visible')).toHaveCount(2);
  await expect(page.locator('#aristotle-syllogistic [data-date-precision="range"]')).toHaveText(
    '公元前400–301年 · 精度: 年份区间',
  );
  await expect(page.locator('#later-mohist-dialectics [data-date-precision="range"]')).toHaveText(
    '公元前400–201年 · 精度: 年份区间',
  );
  await page.getByLabel('事件类型', { exact: true }).selectOption('research');
  await expect(page.locator('#history-empty')).toBeVisible();
  await page.getByLabel('事件类型', { exact: true }).selectOption('ideas');
  await page.getByLabel('技术方向', { exact: true }).selectOption('logic');
  await expect(page.locator('.history-entry:visible')).toHaveCount(2);
  await page.screenshot({ path: '/tmp/ai-wiki-bce-history-desktop.png' });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('#aristotle-syllogistic').scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: '/tmp/ai-wiki-bce-history-mobile.png' });
  await page.locator('#aristotle-syllogistic h2 a').click();
  await expect(page).toHaveURL(/#aristotle-syllogistic$/);
  await page.goto('/en/history/#aristotle-syllogistic');
  await page.getByLabel('Filter by era').selectOption('bce');
  await expect(page.locator('#aristotle-syllogistic [data-date-precision="range"]')).toHaveText(
    '400–301 BCE · Precision: year range',
  );
  await page.locator('#aristotle-syllogistic a[href="/en/wiki/ancient-logic/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/ancient-logic\/$/);
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('CKA');
  await page.locator('.search-results a[href="/zh/wiki/representation-geometry/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/representation-geometry\/$/);
  expect(errors).toEqual([]);
});

test('early AI systems preserve bilingual evidence, evaluation denominators and project intervals', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['logic-theorist', '这次搜索在给定条件下没有找到证明'],
    ['general-problem-solver', '适当表示与领域专用操作符知识'],
    ['lisp-history', '其结构可以作为数据保存、检查或变换'],
    ['advice-taker', '一种提议架构及其预期优势'],
    ['eliza', '生成文字在某些表面方面贴合了互动'],
    ['shakey', '更新后的观察与对执行的重新判断'],
    ['dendral', '不能，还必须修复候选生成器的覆盖'],
    ['mycin', '八十份评审—病例判断中的可接受评价'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('.article-prose h2').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'mycin' || slug === 'dendral') {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(2);
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      if (slug === 'mycin') {
        await expect(page.locator('.article-prose table')).toContainText('52 / 80 = 65%');
        await expect(page.locator('.article-prose table')).toContainText('7 / 10 = 70%');
        await page.screenshot({ path: '/tmp/ai-wiki-mycin-mobile.png' });
        await page.setViewportSize({ width: 1536, height: 1024 });
        await page.locator('.article-prose table').scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/ai-wiki-mycin-desktop.png' });
      }
    }
    await expect(page.locator('astro-error-overlay,.katex-error')).toHaveCount(0);
  }
  await page.goto('/zh/wiki/advice-taker/');
  await expect(page.locator('.article-prose')).toContainText('1958 年 11 月');
  await page.goto('/zh/history/');
  await expect(
    page.locator('#advice-taker-presentation-1958 [data-date-precision="month"]'),
  ).toHaveText('1958-11 · 精度: 月');
  await page.getByLabel('事件类型', { exact: true }).selectOption('systems');
  await page.getByLabel('技术方向', { exact: true }).selectOption('control');
  for (const decade of ['1960', '1970']) {
    await page.getByLabel('年代筛选').selectOption(decade);
    await expect(page.locator('#shakey-project-1966-1972')).toBeVisible();
  }
  await expect(page.locator('#shakey-project-1966-1972 [data-date-precision="range"]')).toHaveText(
    '1966–1972 · 精度: 年份区间',
  );
  await page.getByLabel('年代筛选').selectOption('1980');
  await expect(page.locator('#shakey-project-1966-1972')).toBeHidden();
  await page.getByLabel('年代筛选').selectOption('1970');
  await page.locator('#shakey-project-1966-1972 h2 a').click();
  await expect(page).toHaveURL(/#shakey-project-1966-1972$/);
  await page.screenshot({ path: '/tmp/ai-wiki-shakey-interval-desktop.png' });
  await page.goto('/en/history/#shakey-project-1966-1972');
  await expect(
    page.locator('#advice-taker-presentation-1958 [data-date-precision="month"]'),
  ).toHaveText('1958-11 · Precision: month');
  await expect(page.locator('#shakey-project-1966-1972 [data-date-precision="range"]')).toHaveText(
    '1966–1972 · Precision: year range',
  );
  await page.locator('#shakey-project-1966-1972 a[href="/en/wiki/shakey/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/shakey\/$/);
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MYCIN');
  await page.locator('.search-results a[href="/zh/wiki/mycin/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/mycin\/$/);
  expect(errors).toEqual([]);
});

test('partial orders, task decompositions, PDDL and conformant plans preserve their scope', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['partial-order-planning', '扫描先于重置；重置不能被安排在 start 之前。', 4],
    ['htn-planning', '不能，还必须按顺序验证每个原子任务，失败后可回溯到其他方法。', 5],
    ['pddl', '这段序列在给定模型中不可执行；另一种顺序仍可能有效。', 2],
    ['planning-uncertainty', '不能：每个可能状态都必须满足可用性。', 6],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.goto(`/zh/wiki/${slug}/`);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    if (slug === 'pddl') {
      await page.setViewportSize({ width: 1536, height: 1024 });
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-pddl-desktop.png' });
    }
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('[data-language-switch]').click();
    const table = page.locator('.article-prose table').first();
    await (
      (await table.count()) ? table : page.locator('.article-prose .katex-display').first()
    ).scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'planning-uncertainty')
      await page.screenshot({ path: '/tmp/ai-wiki-planning-uncertainty-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1990');
  const event = page.locator('#pddl-1-2-manual-1998');
  await expect(event.locator('[data-date-precision="month"]')).toHaveText('1998-10 · 精度: 月');
  await event.locator('a[href="/zh/wiki/pddl/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/pddl\/$/);
  expect(errors).toEqual([]);
});

test('knowledge alternatives and planning models preserve their distinct guarantees', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto('/zh/wiki/temporal-logic/');
  await page.locator('.article-prose a[href="/zh/wiki/modal-epistemic-logic/"]').click();
  const cases: [string, string, number][] = [
    ['modal-epistemic-logic', '人人知道为真，但共同知识为假。', 5],
    ['classical-planning', 'unknown：仍有状态未展开，尚未证明无解。', 6],
    ['strips', '无计划；seal会删除仍被目标要求的painted，应当被回归的威胁检查排除。', 4],
    ['planning-graphs', '尚未排除这些目标，联合计划仍需证明。', 6],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.goto(`/zh/wiki/${slug}/`);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    if (slug === 'modal-epistemic-logic') {
      await page.locator('h1').scrollIntoViewIfNeeded();
      await page.screenshot({ path: '/tmp/ai-wiki-modal-desktop.png' });
    }
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('[data-language-switch]').click();
    const table = page.locator('.article-prose table').first();
    await (
      (await table.count()) ? table : page.locator('.article-prose .katex-display').first()
    ).scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'planning-graphs')
      await page.screenshot({ path: '/tmp/ai-wiki-planning-graphs-mobile.png' });
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1970');
  await page.locator('#strips-paper-1971 a[href="/zh/wiki/strips/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/strips\/$/);
  expect(errors).toEqual([]);
});

test('search becomes clickable only when its delayed component is ready', async ({ page }) => {
  let release!: () => void;
  const ready = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route('**/_astro/SearchDialog.*.js', async (route) => {
    await ready;
    await route.continue();
  });
  await page.goto('/zh/', { waitUntil: 'domcontentloaded' });
  const button = page.getByRole('button', { name: '搜索百科', exact: true });
  await expect(button).toBeDisabled();
  release();
  await expect(button).toBeEnabled();
  await button.click();
  await expect(page.getByRole('textbox', { name: '搜索词', exact: true })).toBeVisible();
});

test('revisable beliefs, explanations, case memory and infinite paths remain distinct', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/nonmonotonic-reasoning/');
  await page.locator('.article-prose a[href="/zh/wiki/default-logic/"]').click();
  const cases = [
    [
      'default-logic',
      '从当前构造推出前提，每项理由分别与固定最终候选E相容。',
      'Gamma',
      'def extensions',
    ],
    [
      'abductive-reasoning',
      '两者均为子集极小；主板解释基数最小，双故障解释费用最低，但都没有确认真实原因。',
      'subset',
      'from itertools import combinations',
    ],
    [
      'case-based-reasoning',
      '应存观察38并保留原误差2；再次命中展示记忆，不能计为留出预测成功。',
      'observed',
      'from fractions import Fraction',
    ],
    [
      'temporal-logic',
      '存在完成路径，且每个可达状态都保留完成可能，但并非每条路径最终完成。',
      'infinite',
      'class CTL',
    ],
  ];
  for (const [slug, answer, englishTerm, codeFragment] of cases) {
    await page.goto(`/zh/wiki/${slug}/`);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await expect(page.locator('.article-prose pre').first()).toContainText(codeFragment);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    if (await page.locator('.article-prose summary').count()) {
      await page.locator('.article-prose summary').first().click();
      await expect(page.locator('.article-prose details').first()).toContainText('答案');
    } else {
      await expect(page.locator('.article-prose strong').filter({ hasText: '答案' })).toHaveCount(
        4,
      );
    }
    await page.locator('h1').scrollIntoViewIfNeeded();
    if (slug === 'default-logic')
      await page.screenshot({ path: '/tmp/ai-wiki-default-logic-desktop.png' });
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose')).toContainText(englishTerm);
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('[data-language-switch]').click();
    const table = page.locator('.article-prose table').first();
    if (await table.count()) await table.scrollIntoViewIfNeeded();
    else await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
  }
  await page.goto('/en/wiki/temporal-logic/');
  await expect(page.locator('.article-prose')).toContainText('infinitely many occurrences');
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1990');
  const event = page.locator('#aamodt-plaza-cbr-cycle-1994');
  await expect(event.locator('[data-date-precision="month"]')).toHaveText('1994-03 · 精度: 月');
  await event.locator('a[href="/zh/wiki/case-based-reasoning/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/case-based-reasoning\/$/);
  expect(errors).toEqual([]);
});

test('knowledge representation separates typing, default provenance and script expectations', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/description-logics/');
  await page.locator('.article-prose a[href="/zh/wiki/ontologies/"]').click();
  await page
    .getByRole('radio', {
      name: '把 work7 推成两个类；不会把两个定义域当任选其一或自动报不一致。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('h1').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-ontologies-desktop.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/ontologies\/$/);
  await expect(page.locator('.article-prose')).toContainText('explicit');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-ontologies-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose summary').nth(2).click();
  await expect(page.locator('.article-prose details').nth(2)).toContainText('createdBy');
  await page.goto('/zh/wiki/semantic-networks/');
  await page
    .getByRole('radio', {
      name: '不能据此证明胶囊属于设备类，也不能证明它不属于；需要额外成员记录或合理规则。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await expect(page.locator('.article-prose table').last()).toContainText('(6,3,0)');
  await page.screenshot({ path: '/tmp/ai-wiki-semantic-networks-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await expect(
    page.locator('.article-prose a[href="/zh/catalogue/?q=knowledge-graphs#knowledge-graphs"]'),
  ).toContainText('待写');
  await page.goto('/zh/wiki/frames-scripts/');
  await page
    .getByRole('radio', { name: '保留两项来源，状态conflict，value为None。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await expect(page.locator('.article-prose table').last()).toContainText('conflict');
  await page.screenshot({ path: '/tmp/ai-wiki-frames-scripts-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('trailing optional event');
  await page.goto('/zh/wiki/nonmonotonic-reasoning/');
  await page
    .getByRole('radio', { name: '状态no-stable-model，两种查询字段都为None。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-nonmonotonic-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('one empty stable model');
  const math = await page
    .locator('.article-prose annotation[encoding="application/x-tex"]')
    .allTextContents();
  for (const cost of ['O(2^n(n+1)s)', 'O(s+k(n+1))', 'O(2^n(n+r+1))']) expect(math).toContain(cost);

  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1970');
  const event = page.locator('#minsky-frames-proposal-1974');
  await expect(event.locator('[data-date-precision="month"]')).toHaveText('1974-06 · 精度: 月');
  await event.locator('a[href="/zh/wiki/frames-scripts/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/frames-scripts\/$/);
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('rule languages preserve proof budgets, negative queries and actual Prolog examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/forward-chaining/');
  await page.locator('.article-prose a[href="/zh/wiki/backward-chaining/"]').click();
  await expect(page.locator('.article-prose')).toContainText('预算 0 至 6 返回');
  await page
    .getByRole('radio', {
      name: '在新的祖先限制下重新搜索；它此时可以由 approved 和 badge 证明。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('h1').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-backward-desktop.png' });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-backward-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose a[href="/zh/wiki/horn-clauses/"]').click();
  await page
    .getByRole('radio', {
      name: 'F不蕴含p；是否蕴含非p，还需检查F加事实p是否不可满足。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await expect(page.locator('.article-prose table').last()).toContainText('非灯测试');
  await page.screenshot({ path: '/tmp/ai-wiki-horn-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/prolog/');
  await expect(page.locator('.article-prose pre').first()).toContainText('route(X, Y, [X,Y])');
  // Coloured words carry a one-letter class (astro.config.mjs).
  await expect(
    page.locator('.article-prose pre').first().locator('.line span[class]'),
  ).not.toHaveCount(0);
  await expect(page.locator('.article-prose')).toContainText('npm run setup:prolog');
  await page
    .getByRole('radio', {
      name: '完整枚举被预算中止，部分答案袋已丢弃；不否定先前成功。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose pre').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-prolog-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/prolog\/$/);
  await expect(page.locator('.article-prose')).toContainText('base_first_all(unknown,[])');
  await expect(page.locator('.article-prose')).toContainText('wasm-emscripten');
  await page.locator('.article-prose summary').first().click();
  await expect(page.locator('.article-prose details').first()).toContainText(
    '[atrium,lab,garden,exit]',
  );
  await page.goto('/zh/wiki/description-logics/');
  await page
    .getByRole('radio', {
      name: '不推出：一个没有r后继的个体满足前者，却不满足后者。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-description-logics-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('#exercises').scrollIntoViewIfNeeded();
  await expect(page.locator('.article-prose')).toContainText('所以两元素模型也可行');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('TBox');
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('symbolic reasoning preserves scope, variable identity, refutations and queue status', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/propositional-logic/');
  await page.locator('.article-prose a[href="/zh/wiki/first-order-logic/"]').click();
  await expect(page).toHaveTitle(/一阶逻辑/);
  await page
    .getByRole('radio', { name: '∀x∃y Helps(x,y)为真，∃y∀x Helps(x,y)为假。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('h1').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-first-order-desktop.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText("scope {'value': False");
  await expect(page.locator('.article-prose')).toContainText('343');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-first-order-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose a[href="/zh/wiki/unification/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/unification\/$/);
  await page
    .getByRole('radio', { name: '应用已有绑定后得到Y=f(Y)，出现检查失败。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('#theory').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-unification-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText(
    "main: unified {('query', 'X'): 'wrap(a)'",
  );
  await expect(page.locator('.article-prose')).toContainText('actual (scope, name) pairs');
  await page.locator('.article-prose a[href="/en/wiki/resolution/"]').first().click();
  await page.locator('[data-language-switch]').click();
  await page
    .getByRole('radio', {
      name: '不合法；一次只消去一对，两个合法结果都永真，父句其实有两个模型。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-resolution-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/forward-chaining/');
  await page
    .getByRole('radio', { name: 'UNKNOWN：manual未出现，而且队列还没有处理完。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-forward-chaining-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose summary').first().click();
  await expect(page.locator('.article-prose details').first()).toContainText('complete=False');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('first justification');
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1960');
  const event = page.locator('#robinson-resolution-1965');
  await expect(event.locator('[data-date-precision="month"]')).toHaveText('1965-01 · 精度: 月');
  await event.locator('a[href="/zh/wiki/resolution/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/resolution\/$/);
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('logic chapters connect witnesses, learned clauses, integer meaning and proof checks', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('DPLL');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: 'DPLL' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dpll\/$/);
  await page
    .getByRole('radio', {
      name: 'UNKNOWN，停止原因budget；一条失败分支不足以证明UNSAT。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('h1').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-dpll-desktop.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('root propagation UNSAT 0 4');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-dpll-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose a[href="/zh/wiki/cdcl/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/cdcl\/$/);
  await page
    .getByRole('radio', { name: '回到第1层，撤销更高层赋值，再由该子句强制¬x4。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-cdcl-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('The first UIP is x₄');
  await page.goto('/zh/wiki/smt/');
  await page.getByRole('radio', { name: 'Y−X≤−4。', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('#theory').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-smt-mobile.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText("SAT {'$0': 0, 'A': -2, 'B': 0}");
  await page.goto('/zh/wiki/propositional-logic/');
  await page
    .getByRole('radio', {
      name: '结论被前提蕴含；这份证明不合检查器规则，两种结果可以同时成立。',
      exact: true,
    })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-propositional-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose summary').click();
  await expect(page.locator('.article-prose details')).toContainText('None');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('The empty dictionary');
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1960');
  const event = page.locator('#dpll-splitting-1962');
  await expect(event.locator('[data-date-precision="month"]')).toHaveText('1962-07 · 精度: 月');
  await event.locator('a[href="/zh/wiki/dpll/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dpll\/$/);
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('constraint filtering and SAT distinguish local support, witnesses and completion', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('SAT');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '布尔可满足性' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/sat\/$/);
  await expect(page).toHaveTitle(/布尔可满足性/);
  await expect(page.locator('.article-prose')).toContainText('NP完全问题');
  await page
    .getByRole('radio', { name: '已有合法见证，但还不能断言只有一个解。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('h1').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-sat-desktop.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText(
    'Unused variables need not be written in that certificate',
  );
  await page.locator('.article-prose summary').click();
  await expect(page.locator('.article-prose details')).toContainText('175');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('#theory').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-sat-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/constraint-satisfaction/');
  await page.locator('.article-prose').getByRole('link', { name: '弧一致性', exact: true }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/arc-consistency\/$/);
  await expect(page.locator('.article-prose')).toContainText('最大弧一致子域向量');
  await expect(page.locator('.article-prose table').first().locator('tbody tr')).toHaveCount(4);
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-arc-mobile.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText("12, 'pair_checks': 34");
  await page.goto('/zh/wiki/forward-checking/');
  await page
    .getByRole('radio', { name: 'exhausted；达到上限不妨碍已经证明搜索穷尽。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-forward-checking-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose').getByRole('link', { name: '约束传播', exact: true }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/constraint-propagation\/$/);
  await page
    .getByRole('radio', { name: '这些传播器达到共同固定点，但模型仍无解。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-propagation-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('8 combinations');
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1970');
  await page.getByLabel('技术方向', { exact: true }).selectOption('search');
  const event = page.locator('#mackworth-consistency-1977');
  await expect(event.locator('[data-date-precision="year"]')).toHaveText('1977 · 精度: 年');
  await event.locator('a[href="/zh/wiki/arc-consistency/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/arc-consistency\/$/);
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('agents, transposition tables and CSPs preserve model and stopping distinctions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('TT');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '置换表' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/transposition-tables\/$/);
  await expect(page).toHaveTitle(/置换表/);
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  await page.screenshot({ path: '/tmp/ai-wiki-tt-desktop.png' });
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await page
    .getByRole('radio', { name: '不能，下界没有确定窗口内的精确值。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText(
    'A table hit is not always a cache return',
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-tt-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/minimax/');
  await page.locator('.article-prose').getByRole('link', { name: '置换表', exact: true }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/transposition-tables\/$/);
  await page.goto('/zh/wiki/intelligent-agents/');
  await expect(page).toHaveTitle(/智能体/);
  await expect(page.locator('.article-prose')).toContainText('第七次请求被预算拒绝');
  await page
    .getByRole('radio', { name: '不能；停机与内部信念需要同真实结果分开核查', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('13/2');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-agents-mobile.png' });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('Its seventh request is denied');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/constraint-satisfaction/');
  await expect(page).toHaveTitle(/约束满足/);
  await page
    .getByRole('radio', { name: '不能，两条关系分别需要Y=1和Y=0，支持无法共同成立。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-csp-mobile.png' });
  await page.locator('.article-prose a[href="/zh/wiki/backtracking-csp/"]').first().click();
  await expect(page).toHaveURL(/\/zh\/wiki\/backtracking-csp\/$/);
  await expect(page.locator('.article-prose table').first()).toContainText('66');
  await page
    .getByRole('radio', { name: '这个解合法，但尚不能断言已经找到全部解。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-backtracking-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose summary').click();
  await expect(page.locator('.article-prose details')).toHaveAttribute('open', '');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText(
    'The budget excludes input validation',
  );
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1970');
  await page.getByLabel('技术方向', { exact: true }).selectOption('search');
  await expectHistory(page, 1970, 'search');
  const report = page.locator('#zobrist-report-1970');
  await expect(report.locator('[data-date-precision="month"]')).toHaveText('1970-04 · 精度: 月');
  await report.locator('a[href="/zh/wiki/transposition-tables/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/transposition-tables\/$/);
  expect(errors).toEqual([]);
});

test('game chapters connect guarantees, chance, evaluation, and bilingual board values', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('negamax');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: 'Minimax' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/minimax\/$/);
  await expect(page).toHaveTitle(/Minimax 博弈搜索/);
  await expect(page.locator('.article-prose strong').first()).toHaveText('Minimax（极小极大搜索）');
  await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  await page.screenshot({ path: '/tmp/ai-wiki-minimax-desktop-top.png' });
  const figure = page.locator('[data-minimax-figure]');
  await expect(figure.getByRole('listitem')).toHaveCount(18);
  await expect(
    figure.getByRole('listitem', { name: '格4：落子后X收益0，最佳选择', exact: true }),
  ).toHaveCount(1);
  await expect(
    figure.getByRole('listitem', { name: '格2：落子后X收益+1，最佳选择', exact: true }),
  ).toHaveCount(1);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-minimax-desktop.png' });
  await page
    .getByRole('radio', { name: 'O走中心格4可以保住平局；0是X视角价值，不是胜率。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/minimax\/$/);
  await expect(
    figure.getByRole('listitem', {
      name: 'Square 4: X utility 0 after this move, best choice',
      exact: true,
    }),
  ).toHaveCount(1);
  await expect(page.locator('.article-prose')).toContainText(
    'AIMA’s public function returns only an action',
  );
  await page.locator('.article-prose summary').click();
  await expect(page.locator('.article-prose details')).toContainText('All nine');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await figure.scrollIntoViewIfNeeded();
  const boards = figure.locator('.position');
  const first = await boards.nth(0).boundingBox();
  const second = await boards.nth(1).boundingBox();
  expect(second!.y).toBeGreaterThan(first!.y + first!.height);
  await page.screenshot({ path: '/tmp/ai-wiki-minimax-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page
    .locator('.article-prose')
    .getByRole('link', { name: 'Alpha–Beta剪枝', exact: true })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/alpha-beta\/$/);
  await page.getByRole('radio', { name: '不能，B返回的5可能只是上界。', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await expect(page.locator('.article-prose pre').last()).toContainText("'bound': 'upper'");
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-alpha-beta-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/expectimax/');
  await expect(page.locator('.article-prose')).toContainText('剩余深度');
  await page.locator('.article-prose summary').click();
  await expect(page.locator('.article-prose details')).toHaveAttribute('open', '');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/expectimax\/$/);
  await expect(page.locator('.article-prose')).toContainText('remaining depth');
  await page.goto('/zh/wiki/game-evaluation-functions/');
  await expect(page.locator('.article-prose table').last()).toContainText('0.994277');
  await page.locator('.article-prose table').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-game-evaluation-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1950');
  await page.getByLabel('技术方向', { exact: true }).selectOption('search');
  await expectHistory(page, 1950, 'search');
  await expect(page.locator('#shannon-chess-1950 [data-date-precision="month"]')).toHaveText(
    '1950-03 · 精度: 月',
  );
  await page
    .locator('#shannon-chess-1950')
    .getByRole('link', { name: /香农发表计算机下棋/ })
    .click();
  await expect(page).toHaveURL(/#shannon-chess-1950$/);
  await page.goto('/en/history/#knuth-moore-alpha-beta-1975');
  await expect(
    page.locator('#knuth-moore-alpha-beta-1975 [data-date-precision="year"]'),
  ).toHaveText('1975 · Precision: year');
  expect(errors).toEqual([]);
});

test('local-search group preserves certificates, EOS, and bilingual annealing diagrams', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/local-search/');
  await expect(page).toHaveTitle(/局部搜索与邻域设计/);
  await expect(page.locator('.article-prose table').first()).toContainText('budget');
  await page
    .getByRole('radio', { name: '它是已找到的可行分组，尚不一定有局部最优证明', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose').getByRole('link', { name: '爬山算法', exact: true }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/hill-climbing\/$/);
  await expect(page.locator('.article-prose')).toContainText("'solved': 101");
  await page
    .getByRole('radio', { name: '在这个单皇后移动邻域下，它是一个局部极小。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/zh/wiki/simulated-annealing/');
  await expect(page).toHaveTitle(/模拟退火/);
  await page.screenshot({ path: '/tmp/ai-wiki-annealing-desktop-top.png' });
  const figure = page.locator('[data-annealing-figure]');
  await expect(figure.locator('[data-landscape-state]')).toHaveCount(13);
  await expect(figure.getByRole('img')).toHaveAccessibleName(/势垒高度为7/);
  await expect(figure.locator('[data-temperature="4"]')).toContainText('77.9%');
  await expect(figure.locator('[data-temperature="0.25"]')).toContainText('1.8%');
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-annealing-desktop.png' });
  await page.getByRole('radio', { name: '同时保存当前状态与历来最好状态', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(figure.getByRole('img')).toHaveAccessibleName(/barrier of 7/);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  const chart = figure.getByRole('group');
  await chart.focus();
  await chart.press('ArrowRight');
  await expect.poll(() => chart.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  await figure.locator('svg').scrollIntoViewIfNeeded();
  await expect(figure.locator('.scroll-hint')).toBeVisible();
  await page.screenshot({ path: '/tmp/ai-wiki-annealing-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/beam-search/');
  await expect(page).toHaveTitle(/束搜索/);
  await expect(page.locator('.article-prose')).toContainText('包括刚生成的EOS结尾答案');
  await expect(page.locator('.article-prose')).toContainText(
    '数学上的分数保证不能消除这个数值限制',
  );
  await page
    .getByRole('radio', { name: '不保证，新加入分支的后代可能挤掉小束保留的好前缀', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-beam-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('In exact arithmetic');
  await page.goto('/zh/wiki/local-search/');
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-local-search-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1980');
  await page.getByLabel('技术方向', { exact: true }).selectOption('search');
  await expectHistory(page, 1980, 'search');
  await expect(page.locator('#annealing-1983')).toContainText('1983-05-13');
  await expect(page.locator('#hajek-cooling-1988')).toContainText('1988-05');
  await page
    .locator('#annealing-1983')
    .getByRole('link', { name: '模拟退火 →', exact: true })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/simulated-annealing\/$/);
  expect(errors).toEqual([]);
});

test('pattern database search, cost illustration and heuristic checks stay bilingual', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('PDB');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '模式数据库' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/pattern-databases\/$/);
  await expect(page).toHaveTitle(/模式数据库/);
  const figure = page.locator('[data-pdb-figure]');
  await expect(figure.getByRole('img')).toHaveCount(2);
  await expect(figure.locator('[data-puzzle-tile]')).toHaveCount(12);
  await expect(figure.getByRole('img').first()).toHaveAccessibleName(
    '只差一步: 1, 2, 3, 4, 空格, 5',
  );
  await expect(figure.locator('.totals')).toContainText('3 · 高估');
  await expect(figure.locator('.totals')).toContainText('1 · 下界');
  await page.screenshot({ path: '/tmp/ai-wiki-pdb-desktop-top.png' });
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-pdb-desktop.png' });
  await page.getByRole('radio', { name: '不能，同一动作被重复计费', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/pattern-databases\/$/);
  await expect(figure.getByRole('img').first()).toHaveAccessibleName(
    'One move away: 1, 2, 3, 4, blank, 5',
  );
  await page
    .locator('.article-prose')
    .getByRole('link', { name: 'Admissible heuristics', exact: true })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/admissible-heuristics\/$/);
  await page.getByRole('radio', { name: 'Take the maximum,4', exact: true }).check();
  await page.getByRole('button', { name: 'Check answer', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('Correct');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-heuristic-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/zh/wiki/pattern-databases/');
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-pdb-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-pdb-mobile-table.png' });
  await page.getByText('4. 查表有有限值，能证明完整棋盘可解吗？', { exact: true }).click();
  await expect(page.locator('details[open]')).toContainText('抽象解未必能还原为真实解');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('bidirectional layers and IDA contours retain direction, bounds and keyboard access', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/iterative-deepening/');
  await page.locator('.article-prose').getByRole('link', { name: 'IDA*专篇', exact: true }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/ida-star\/$/);
  await expect(page.locator('.article-prose table')).toContainText('下一阈值3');
  await page.getByRole('radio', { name: '先按阈值拒绝，继续寻找允许的路线', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/zh/wiki/bidirectional-search/');
  const figure = page.locator('[data-bidirectional-figure]');
  await expect(figure.locator('[data-wave-node]')).toHaveCount(6);
  await expect(figure.locator('[data-wave-edge]')).toHaveCount(6);
  await expect(figure.getByRole('img')).toHaveAccessibleName(/目前没有交集/);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-bidirectional-desktop.png' });
  await page.getByRole('radio', { name: 'G的入边前驱', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(figure.getByRole('img')).toHaveAccessibleName(/sets do not yet intersect/);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  const diagram = figure.getByRole('group');
  await diagram.focus();
  await diagram.press('ArrowRight');
  await expect.poll(() => diagram.evaluate((e) => e.scrollLeft)).toBeGreaterThan(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: '/tmp/ai-wiki-bidirectional-mobile.png' });
  await page.goto('/zh/wiki/ida-star/');
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-ida-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('depth search articles are discoverable and distinguish exhausted budgets', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('DFS');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '深度优先搜索' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/depth-first-search\/$/);
  await expect(page.locator('.article-prose pre')).toContainText(
    'stack = [(start, iter(graph.get(start, ())))]',
  );
  await page.getByRole('radio', { name: '不可以，还要计入所有已发现状态', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/depth-first-search\/$/);
  await page
    .locator('.article-prose')
    .getByRole('link', { name: 'Iterative deepening', exact: true })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/iterative-deepening\/$/);
  await expect(page.locator('.article-prose table').first()).toContainText('cutoff');
  await page.screenshot({ path: '/tmp/ai-wiki-iterative-desktop.png' });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.locator('.article-prose table').last().scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-iterative-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByRole('radio', { name: '不能，只能说预算内未判定', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await expect(page.locator('.article-prose pre')).toContainText("return 'limit', None, trace");
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('foundational history keeps bilingual evidence and usable mobile tables', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text());
  });
  await page.goto('/zh/wiki/boolean-logic-history/');
  await expect(page).toHaveTitle(/计算机之前的布尔逻辑/);
  await expect(page.locator('.article-tabs')).toContainText('贡献与方法');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await page.screenshot({ path: '/tmp/ai-wiki-boolean-desktop.png' });
  await page.getByRole('radio', { name: '0', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/boolean-logic-history\/$/);
  await expect(page.locator('.article-prose')).toContainText(
    '0 for a closed circuit and 1 for an open circuit',
  );
  await page.goto('/zh/wiki/turing-computability/');
  await expect(page.locator('.article-prose')).toContainText('1936年11月和12月');
  await page.getByRole('radio', { name: 'circular：指定输出数字有限', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/cybernetics-history/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(6);
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-cybernetics-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page
    .locator('.article-prose')
    .getByRole('link', { name: '马尔可夫决策过程', exact: true })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/markov-decision-processes\/$/);
  await page.goto('/en/wiki/perceptron-history/');
  await expect(page.locator('.article-prose')).toContainText('April 1980');
  await expect(page.locator('.article-prose pre')).toHaveCount(0);
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  expect(errors).toEqual([]);
});

test('historical events preserve month precision and include pre-AI eras', async ({ page }) => {
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('1850');
  await expectHistory(page, 1850);
  await page.getByLabel('年代筛选').selectOption('1950');
  await page.getByLabel('事件类型', { exact: true }).selectOption('research');
  await page.getByLabel('技术方向', { exact: true }).selectOption('learning');
  await expectHistory(page, 1950, 'learning', 'research');
  const report = page.locator('#rosenblatt-para-report');
  await expect(report).toBeVisible();
  await expect(report.locator('[data-date-precision="month"]')).toHaveText('1957-01 · 精度: 月');
  await report.getByRole('link', { name: '罗森布拉特的感知机可行性报告', exact: true }).click();
  await expect(page).toHaveURL(/#rosenblatt-para-report$/);
  await page.goto('/en/history/#church-unsolvable');
  await expect(page.locator('#church-unsolvable [data-date-precision="month"]')).toHaveText(
    '1936-04 · Precision: month',
  );
  await page
    .locator('#church-unsolvable')
    .getByRole('link', { name: /Turing and computability/ })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/turing-computability\/$/);
});

test('learning theory and neural chapters preserve computed values and bilingual choices', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/bias-variance/');
  const figure = page.locator('[data-bias-figure]');
  await expect(figure.getByRole('img')).toHaveCount(3);
  const middle = figure.locator('[data-shrink="1/3"]');
  await expect(middle.getByRole('img')).toHaveAccessibleName(
    /偏差平方 1\/9.*预测方差 1\/18.*MSE 7\/6/,
  );
  await expect(middle.locator('[data-term="variance"]')).toHaveAttribute('data-value', '1/18');
  const fractions = await middle
    .locator('[data-term]')
    .evaluateAll((elements) =>
      elements.map(
        (e) => e.getBoundingClientRect().width / e.parentElement!.getBoundingClientRect().width,
      ),
    );
  expect(fractions[0]).toBeCloseTo(2 / 3, 2);
  expect(fractions[1]).toBeCloseTo(2 / 27, 2);
  expect(fractions[2]).toBeCloseTo(1 / 27, 2);
  await page.getByRole('radio', { name: '不一定，方差也参与均方误差', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-bias-desktop.png', fullPage: false });
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/bias-variance\/$/);
  await expect(middle.getByRole('img')).toHaveAccessibleName(
    /Squared bias 1\/9.*Prediction variance 1\/18/,
  );
  await page.goto('/zh/wiki/regularization/');
  await expect(page.locator('.article-prose pre')).toContainText('F(49,15),F(4,3)');
  await page.getByRole('radio', { name: '惩罚值不增，训练数据损失不减', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/zh/wiki/perceptron/');
  await page
    .getByRole('radio', { name: '仍更新，因为要求严格正的带符号分数', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/en/wiki/activation-functions/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(6);
  await expect(page.locator('.article-prose')).toContainText(
    'The second moment halves; the variance generally does not.',
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/bias-variance/');
  await figure.screenshot({ path: '/tmp/ai-wiki-bias-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.goto('/zh/wiki/activation-functions/');
  await page.getByRole('radio', { name: '4/3', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  expect(errors).toEqual([]);
});

test('early history distinguishes proposals, partial records and logical-neuron assumptions', async ({
  page,
}) => {
  await page.goto('/zh/wiki/ai-origins/');
  await page
    .locator('.article-prose')
    .getByRole('link', { name: '达特茅斯夏季研究项目', exact: true })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/dartmouth\/$/);
  await expect(page.locator('.article-prose pre')).toHaveCount(0);
  await expect(page.locator('.article-prose')).toContainText('1955 年 8 月 31 日');
  await expect(page.locator('.article-prose')).toContainText('IR-00057');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await expect(page.locator('.article-prose a[href*="q=logic-theorist"]')).toContainText(
    '计划专篇',
  );
  await page.getByRole('radio', { name: '不矛盾，文件范围不同', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.article-prose')).toContainText('Friday, July 27, 1956');
  await expect(page.locator('.article-prose')).toContainText('summer 1956');
  await page.goto('/en/wiki/mcculloch-pitts/');
  await expect(page.locator('.article-prose pre')).toHaveCount(0);
  await expect(page.locator('.article-prose')).toContainText('December 1943');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await page.getByText('View technical check record (AI)', { exact: true }).click();
  await expect(page.locator('.review-record')).toContainText('page129');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('[data-language-switch]').click();
  await page.getByRole('radio', { name: '不能，缺少兴奋来源或额外编码条件', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-mcp-mobile.png', fullPage: false });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await expect(page.locator('.katex-error')).toHaveCount(0);
});
test('matrix articles show computed geometry, bilingual checks, and mobile factor shapes', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/determinants/');
  const diagram = page.locator('[data-matrix-geometry="determinant"]');
  await expect(diagram.getByRole('img')).toHaveCount(3);
  await expect(diagram.getByRole('img').nth(2)).toHaveAccessibleName(/行列式 -6，面积 6/);
  const area = await diagram
    .locator('polygon')
    .nth(1)
    .evaluate((element) => {
      const points = element
        .getAttribute('points')!
        .split(' ')
        .map((p) => p.split(',').map(Number));
      return (
        Math.abs(
          points.reduce((total, p, i) => {
            const next = points[(i + 1) % points.length];
            return total + p[0] * next[1] - next[0] * p[1];
          }, 0),
        ) /
        2 /
        (48 * 48)
      );
    });
  expect(area).toBe(6);
  await page.getByRole('radio', { name: '9', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(diagram.getByRole('img').nth(2)).toHaveAccessibleName(/determinant -6, area 6/);
  await diagram.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-determinant-desktop.png', fullPage: false });
  await page.goto('/zh/wiki/eigenvalues/');
  await page.getByRole('radio', { name: '得到了一个正确但非主导的特征对', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/zh/wiki/pseudoinverse/');
  await expect(page.locator('.article-prose pre')).toContainText('Fraction(13,10)');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/orthogonal-matrices/');
  const rotation = page.locator('[data-matrix-geometry="orthogonal"]');
  await expect(rotation.getByRole('img').nth(1)).toHaveAccessibleName(
    /向量为 \(-4, 3\)，欧氏长度为 5/,
  );
  await rotation.screenshot({ path: '/tmp/ai-wiki-orthogonal-mobile.png' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.goto('/zh/wiki/svd/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-svd-mobile.png', fullPage: false });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.goto('/en/wiki/positive-definite/');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page.getByText('View technical check record (AI)', { exact: true }).click();
  await expect(page.locator('.review-record')).toContainText('48 positive-definite matrices');
  expect(errors).toEqual([]);
});
test('reviewed sample articles preserve teaching evidence across languages and mobile layouts', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto('/zh/wiki/transformer/');
  await expect(page.locator('.learning-figure').getByRole('img')).toHaveAccessibleName(
    /未使用因果掩码/,
  );
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.learning-figure').getByRole('img')).toHaveAccessibleName(
    /no causal mask/,
  );
  await page.getByText('View technical check record (AI)', { exact: true }).click();
  await expect(page.locator('.review-record')).toContainText('cubic work');
  await page.goto('/zh/wiki/q-learning/');
  await expect(page.locator('.article-prose')).toContainText('有限次');
  await expect(
    page.locator('.article-prose').getByRole('link', { name: '作者勘误', exact: true }),
  ).toHaveAttribute('href', 'https://www.gatsby.ucl.ac.uk/~dayan/papers/cjcherr.pdf');
  await page.goto('/en/wiki/diffusion-models/');
  await expect(page.locator('.article-prose')).toContainText('time-dependent weights');
  await expect(page.locator('.katex-display')).toHaveCount(3);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/model-evaluation/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(6);
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-evaluation-mobile.png', fullPage: false });
  await page.goto('/zh/wiki/ai-origins/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await expect(page.locator('.article-prose')).toContainText('实际日程');
  await expect(page.locator('.article-prose pre')).toHaveCount(0);
  await page.goto('/zh/wiki/transformer/');
  await page.locator('.learning-figure').scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-transformer-sample-mobile.png', fullPage: false });
  expect(errors).toEqual([]);
});
test('attention and evaluation chapters keep bilingual exercises, formulas, and mobile tables usable', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/attention/');
  await page.getByRole('radio', { name: '8', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/attention\//);
  await expect(page.locator('.article-prose')).toContainText('convex hull');
  await page.getByRole('link', { name: 'Open interactive lab →', exact: true }).click();
  await expect(page).toHaveURL(/\/en\/labs\/attention\//);
  await page.goto('/en/wiki/self-attention/');
  await expect(page.locator('.katex-display')).toHaveCount(2);
  await expect(page.locator('.article-prose')).toContainText('permutation equivariance');
  await page.goto('/zh/wiki/hypothesis-testing/');
  await page
    .getByRole('radio', { name: '原假设模型下出现至少同样极端统计量的概率', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/encoder-decoder/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-encoder-mobile.png', fullPage: false });
  await page.goto('/zh/wiki/train-test-splits/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page.goto('/en/wiki/gradient-checking/');
  await expect(page.locator('.article-prose pre')).toContainText('wrong[1] += 0.1');
  expect(errors).toEqual([]);
});
test('historical chapters use historical navigation and distinguish predictions from evidence', async ({
  page,
}) => {
  await page.goto('/zh/wiki/backprop-history/');
  await expect(page.locator('.article-tabs')).toContainText('时间与证据');
  await expect(page.locator('.article-tabs')).not.toContainText('代码实现');
  await expect(page.locator('.article-prose pre')).toHaveCount(0);
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(5);
  await expect(page.locator('.article-prose')).toContainText('1986 年 10 月 9 日');
  await page
    .getByRole('radio', { name: '明确限制，文中形式不是可信的脑学习模型', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.goto('/zh/wiki/turing-test/');
  await page.getByRole('radio', { name: '对未来的预测', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/turing-test\//);
  await expect(page.locator('.article-tabs')).toContainText('Dates and evidence');
  await expect(page.locator('.article-prose')).toContainText('forecast, not a reported experiment');
  await page.screenshot({ path: '/tmp/ai-wiki-turing-desktop.png', fullPage: false });
});

test('search and decision articles expose assumptions, translations, and computed lab links', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/markov-decision-processes/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await expect(page.locator('.article-prose table')).toContainText('0.75');
  await page.getByRole('radio', { name: '2.75', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/markov-decision-processes\//);
  await expect(page.locator('.article-prose')).toContainText('working draft');
  await page.goto('/zh/wiki/bellman-equations/');
  await expect(page.locator('.katex-display')).toHaveCount(5);
  await page.getByRole('radio', { name: '0.2', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('#theory').scrollIntoViewIfNeeded();
  const formula = page.locator('.katex-display').first();
  await formula.focus();
  await page.keyboard.press('ArrowRight');
  await expect.poll(() => formula.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-bellman-mobile.png', fullPage: false });
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.goto('/en/wiki/gradient-descent/');
  await page.getByRole('link', { name: 'Open interactive lab →', exact: true }).click();
  await expect(page).toHaveURL(/\/en\/labs\/gradient-descent\//);
  await page.goto('/zh/wiki/uniform-cost-search/');
  await expect(page.locator('.article-prose')).toContainText('负边');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page.goto('/en/wiki/heuristic-search/');
  await expect(page.locator('.article-prose')).toContainText('101');
  await expect(page.locator('.article-prose')).toContainText('consistent');
  expect(errors).toEqual([]);
});
test('BFS and MDP aliases find the same topic in each language without a full-text index', async ({
  page,
}) => {
  await page.route('**/pagefind/**', (route) => route.abort());
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('BFS');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '广度优先搜索' })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/breadth-first-search\//);
  await page.locator('[data-language-switch]').click();
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('MDP');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: 'Markov decision processes' })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/markov-decision-processes\//);
});

test('probability articles render tables, math, bilingual checks, and narrow layouts', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/random-variables/');
  await expect(page.locator('.article-prose table')).toContainText('命中缓存');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
  await page.getByRole('radio', { name: '0.25', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/random-variables\//);
  await expect(page.locator('.article-prose table')).toContainText('Ordinary calculation');
  await page.goto('/en/wiki/independence/');
  await expect(page.locator('.article-prose table tbody tr')).toHaveCount(4);
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page.goto('/en/wiki/loss-functions/');
  await expect(page.locator('.article-prose pre')).toContainText('math.log1p');
  await page.getByRole('radio', { name: 'The number of valid positions', exact: true }).check();
  await page.getByRole('button', { name: 'Check answer', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('Correct');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/gaussian/#theory');
  await expect(page.locator('.katex').first()).toBeAttached();
  await expect(page.locator('.katex-display')).toHaveCount(3);
  const formula = page.locator('.katex-display').nth(1);
  await formula.scrollIntoViewIfNeeded();
  await formula.focus();
  await page.keyboard.press('ArrowRight');
  await expect.poll(() => formula.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-gaussian-mobile.png', fullPage: false });
  expect(errors).toEqual([]);
});
test('abbreviations and bilingual aliases remain searchable without Pagefind', async ({ page }) => {
  await page.route('**/pagefind/**', (route) => route.abort());
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MSE');
  await page.locator('.search-results').getByRole('link').filter({ hasText: '均方误差' }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/mean-squared-error\//);
  await page.locator('[data-language-switch]').click();
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('正态分布');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: 'Gaussian distributions' })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/gaussian\//);
});
test('calculus articles preserve repeated operands, translations, and mobile reading', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/computational-graphs/');
  const figure = page.locator('.computation-figure');
  await expect(figure).toContainText('u = xy = 6');
  await expect(figure).toContainText('v = u + x = 8');
  await expect(figure).toContainText('L = v × v = 64');
  await expect(figure.getByRole('img')).toHaveAccessibleName(/v 在乘法中使用两次/);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-computation-desktop.png', fullPage: false });
  await page.getByRole('radio', { name: '两个操作数位置各贡献 8，需要相加', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/computational-graphs\//);
  await expect(figure.getByRole('img')).toHaveAccessibleName(/final multiplication uses v twice/);
  await page.setViewportSize({ width: 390, height: 844 });
  await figure.scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-computation-mobile.png', fullPage: false });
  const scrollRegion = figure.getByRole('region', {
    name: 'Computational graph, horizontally scrollable',
  });
  await scrollRegion.focus();
  await page.keyboard.press('ArrowRight');
  await expect.poll(() => scrollRegion.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  await page.goto('/en/wiki/automatic-differentiation/');
  await expect(
    page.getByRole('heading', { name: 'Automatic differentiation', exact: true }),
  ).toBeVisible();
  await expect(page.locator('.article-prose pre')).toContainText('class Dual:');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  await page
    .locator('#prerequisites')
    .getByRole('link', { name: 'Computational graphs', exact: true })
    .click();
  await expect(page).toHaveURL(/\/en\/wiki\/computational-graphs\//);
  expect(errors).toEqual([]);
});
test('foundation articles connect prerequisites, objectives, checks, and review evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/matrix-multiplication/');
  await expect(page.getByRole('heading', { name: '矩阵乘法', exact: true })).toBeVisible();
  await expect(page.locator('.katex').first()).toBeVisible();
  await page.getByText('查看技术检查记录（AI）', { exact: true }).click();
  await expect(page.locator('.review-record')).toContainText('40,000/800');
  await expect(page.locator('.review-record')).toContainText('未经过独立人工同行评审');
  await page.getByRole('radio', { name: '7×2', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('答对了');
  await page
    .locator('#prerequisites')
    .getByRole('link', { name: '标量与向量', exact: true })
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/scalars-vectors\//);
  await page.locator('[data-language-switch]').click();
  await expect(
    page.getByRole('heading', { name: 'Scalars and vectors', exact: true }),
  ).toBeVisible();
  await expect(page.locator('#prerequisites')).toContainText('Learning objectives');
  await page.goto('/en/wiki/conditional-probability/');
  await expect(page.locator('.article-prose table')).toContainText('Healthy');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/matrix-multiplication/');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-foundation-mobile.png', fullPage: false });
  expect(errors).toEqual([]);
});
test('home, article, formulas, bilingual navigation, and reading progress', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/');
  await expect(page.getByRole('heading', { name: '从零学会 AI' })).toBeVisible();
  await page.screenshot({ path: '/tmp/ai-wiki-home.png', fullPage: false });
  await page.getByRole('link', { name: 'Transformer 在计算什么？' }).click();
  await expect(page).toHaveURL(/\/zh\/wiki\/transformer\//);
  await expect(page.locator('.katex').first()).toBeVisible();
  await expect(page.locator('.learning-figure')).toBeVisible();
  await page.screenshot({ path: '/tmp/ai-wiki-article.png', fullPage: false });
  await page.getByRole('button', { name: '收藏', exact: true }).click();
  await expect(page.getByRole('button', { name: '已收藏', exact: true })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  await page.getByRole('button', { name: '标记已读', exact: true }).click();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/transformer\//);
  await expect(page.getByRole('button', { name: 'Bookmarked', exact: true })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  await page.getByRole('link', { name: 'My learning', exact: true }).click();
  await expect(
    page.locator('.topic-list').getByRole('link', { name: 'Transformer' }),
  ).toBeVisible();
  expect(errors).toEqual([]);
});
test('full-text search and editorial status filters', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('decrease-key');
  await expect(
    page.locator('.search-results').getByRole('link').filter({ hasText: 'A* 搜索' }),
  ).toBeVisible();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('Transformer');
  await page.getByLabel('内容类型', { exact: true }).selectOption('article');
  await expect(
    page
      .locator('.search-results')
      .getByRole('link')
      .filter({ hasText: /^Transformer/ })
      .first(),
  ).toBeVisible();
  await expect(page.locator('.search-results')).not.toContainText('正文待编写');
  await page.getByRole('button', { name: '关闭搜索' }).click();
  await expect(page.getByRole('dialog')).not.toBeVisible();
  expect(errors).toEqual([]);
});
test('catalogue filters and timeline filters', async ({ page }) => {
  await page.goto('/zh/catalogue/?volume=math');
  await expect(page.locator('.topic-item:visible')).toHaveCount(45);
  await expect(page.locator('.topic-item:visible p').first()).not.toBeEmpty();
  await page.getByLabel('筛选主题', { exact: true }).fill('奇异值分解');
  await expect(page.locator('.topic-item#svd')).toBeVisible();
  await expect(page.locator('.topic-item#eigenvalues')).toBeHidden();
  await page.goto('/zh/history/');
  await page.getByLabel('年代筛选').selectOption('2010');
  await expectHistory(page, 2010);
});
test('lab sliders recompute and reset; checks explain answers', async ({ page }) => {
  await page.goto('/zh/labs/bayes/');
  await expect(page.locator('.xl-lab[data-ready=true]')).toBeVisible();
  const value = page.locator('.lab-stat strong').first();
  const before = await value.textContent();
  const slider = page.getByRole('slider', { name: '先验概率', exact: true });
  await slider.focus();
  await slider.press('ArrowRight');
  await expect(value).not.toHaveText(before!);
  await page.getByRole('button', { name: '重置实验' }).click();
  await expect(value).toHaveText(before!);
  await page.goto('/zh/wiki/transformer/');
  await page.getByRole('radio', { name: '每个查询对应的一行' }).check();
  await page.getByRole('button', { name: '检查答案' }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
});
test('mobile navigation fits the viewport', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/');
  await expect(page.getByRole('button', { name: '打开目录' })).toBeVisible();
  await expect(page.locator('.sidebar')).toBeHidden();
  await page.getByRole('button', { name: '打开目录' }).click();
  await expect(page.getByRole('button', { name: '打开目录' })).toHaveAttribute(
    'aria-expanded',
    'true',
  );
  await page.getByRole('link', { name: '深度学习', exact: true }).focus();
  await page.keyboard.press('Escape');
  await expect(page.locator('.sidebar')).toBeHidden();
  await expect(page.getByRole('button', { name: '打开目录' })).toBeFocused();
  await page.getByRole('button', { name: '打开目录' }).click();
  await page.getByRole('link', { name: '深度学习', exact: true }).click();
  await expect(page).toHaveURL(/volume=neural/);
  await page.waitForLoadState('load');
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  await page.goto('/zh/wiki/transformer/');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  );
  await page.screenshot({ path: '/tmp/ai-wiki-mobile.png', fullPage: false });
});
test('project downloads are zip files', async ({ request }) => {
  const r = await request.get('/projects/tabular.zip');
  expect(r.status()).toBe(200);
  const b = await r.body();
  expect(b.subarray(0, 2).toString()).toBe('PK');
});
test('knowledge graph distinguishes dependencies from sourced historical influence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/graph/?topic=transformer');
  await expect(page.getByRole('heading', { name: '历史影响', exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Attention Is All You Need ↗' })).toHaveAttribute(
    'href',
    'https://arxiv.org/abs/1706.03762',
  );
  await page
    .locator('.graph-connections')
    .getByRole('button', { name: 'Softmax', exact: true })
    .click();
  await expect(page).toHaveURL(/topic=softmax/);
  await expect(page.getByLabel('中心主题', { exact: true })).toHaveValue('softmax');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/graph\/\?topic=softmax/);
  await expect(page.getByLabel('Central topic', { exact: true })).toHaveValue('softmax');
  await page.setViewportSize({ width: 390, height: 844 });
  // The page needs a moment to lay itself out again after the resize.
  await expect
    .poll(() => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth))
    .toBe(true);
  expect(errors).toEqual([]);
});
test('project assessment and versioned progress import/export', async ({ page }) => {
  await page.goto('/zh/projects/tabular/');
  const mark = page.locator('.project-completion');
  await mark.getByRole('checkbox').check();
  await expect(mark.getByRole('status')).toContainText('已保存');
  await page.goto('/zh/learning/');
  await expect(
    page.locator('.lab-stat').filter({ hasText: '自己标记达标的项目' }).locator('strong'),
  ).toHaveText('1');
  const input = page.locator('input[type="file"]');
  const fixture = {
    schemaVersion: 1,
    read: ['transformer'],
    bookmarks: ['a-star'],
    quizzes: { transformer: true },
    lessons: ['vectors'],
    practice: { 'vectors-1': [2, 20000] },
    projects: { tabular: true },
  };
  await input.setInputFiles({
    name: 'progress.json',
    mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify(fixture)),
  });
  await expect(page.getByRole('status')).toHaveText('学习记录已导入。');
  await expect(page.locator('.topic-list')).toContainText('A* 搜索');
  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('button', { name: '导出学习记录' }).click();
  const download = await downloadPromise;
  const stream = await download.createReadStream();
  const chunks = [];
  for await (const chunk of stream!) chunks.push(chunk);
  expect(JSON.parse(Buffer.concat(chunks).toString())).toEqual(fixture);
  await input.setInputFiles({
    name: 'future.json',
    mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify({ ...fixture, schemaVersion: 2 })),
  });
  await expect(page.getByRole('status')).toContainText('原有记录未被替换');
  await expect(page.locator('.topic-list')).toContainText('A* 搜索');
  await page.goto('/zh/catalogue/');
  await expect(page.locator('.topic-item.planned:visible')).toHaveCount(0);
});
test('English full text, empty searches, keyboard close, and storage failure', async ({ page }) => {
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia' }).click();
  await page.getByRole('textbox', { name: 'Search query' }).fill('decrease-key');
  await expect(page.locator('.search-results')).toContainText('A* search');
  const rawQuery = 'no-such-topic-827442';
  await page.getByRole('textbox', { name: 'Search query' }).fill(rawQuery);
  // The result set belongs to this built index, not a historical count of40.
  // Query the real public engine and require the UI's first page to preserve
  // those exact targets and their order, including a legitimately empty set.
  const indexedTargets = await page.evaluate(async (query) => {
    const url = '/pagefind/pagefind.js';
    const engine = await import(/* @vite-ignore */ url);
    const result = await engine.search(query);
    const pages = await Promise.all(
      result.results
        .slice(0, 40)
        .map((row: { data: () => Promise<{ url: string }> }) => row.data()),
    );
    return pages.map((row: { url: string }) => new URL(row.url, location.origin).pathname);
  }, rawQuery);
  await expect(page.getByRole('textbox', { name: 'Search query' })).toHaveValue(rawQuery);
  await expect(page.locator('.search-results')).toHaveAttribute('aria-busy', 'false');
  await expect
    .poll(() =>
      page
        .locator('.search-results a')
        .evaluateAll((nodes) =>
          nodes.map((node) => new URL((node as HTMLAnchorElement).href).pathname),
        ),
    )
    .toEqual(indexedTargets);
  await expect(page.locator('.search-dialog')).not.toContainText('Full-text search failed.');
  await page.getByRole('textbox', { name: 'Search query' }).fill('"no-such-topic-827442"');
  await expect(page.locator('.search-results')).toContainText('No matches');
  await expect(page.locator('.search-results')).toContainText(
    'No matches. Try a synonym or acronym.',
  );
  await expect(page.locator('.search-results a')).toHaveCount(0);
  await expect(page.locator('.search-results')).toHaveAttribute('aria-busy', 'false');
  await expect(page.locator('.search-dialog')).toContainText(
    'Wrap the whole query in double quotes for a phrase match.',
  );
  await page
    .locator('.search-dialog')
    .screenshot({ path: '/tmp/aiwiki-010z-search-contract-desktop.png' });
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page
    .locator('.search-dialog')
    .screenshot({ path: '/tmp/aiwiki-010z-search-contract-mobile.png' });
  await page.setViewportSize({ width: 1536, height: 1024 });
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).not.toBeVisible();
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() {
        throw new DOMException('Blocked', 'SecurityError');
      },
    });
  });
  await page.goto('/zh/wiki/transformer/');
  await expect(page.getByRole('heading', { name: 'Transformer', exact: true })).toBeVisible();
  await page.getByRole('button', { name: '收藏', exact: true }).click();
  await expect(page.getByRole('status')).toContainText('保存');
});

test('calculus examples show computed Taylor error and preserve bilingual learning checks', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/taylor-expansion/');
  const figure = page.locator('[data-taylor-figure]');
  await expect(figure.locator('[data-curve]')).toHaveCount(3);
  await expect(figure).toContainText('2.120000');
  await expect(figure).toContainText('0.105541');
  await expect(figure).toContainText('0.189913');
  await expect(figure.getByRole('img')).toHaveAccessibleName(/真实值 2.225541/);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-taylor-desktop.png' });
  await page.getByRole('radio', { name: '不一定，收敛值也可能与原函数不同', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/taylor-expansion\//);
  await expect(page.locator('[data-taylor-figure]').getByRole('img')).toHaveAccessibleName(
    /true value 2.225541/,
  );
  await expect(page.locator('.article-prose')).toContainText(
    'The series converges, but it converges to the wrong function',
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/taylor-expansion/');
  const scroll = page.getByRole('region', { name: '泰勒曲线，可横向滚动' });
  await scroll.focus();
  await scroll.press('ArrowRight');
  await expect.poll(() => scroll.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: '/tmp/ai-wiki-taylor-mobile.png' });
  await page.goto('/zh/wiki/log-sum-exp/');
  await page.getByRole('radio', { name: '−log 2', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.getByText('查看技术检查记录（AI）', { exact: true }).click();
  await expect(page.locator('#references')).toContainText('100 位 Decimal');
  expect(errors).toEqual([]);
});

test('probability chapters connect exact CDFs, assumptions, and bilingual knowledge checks', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/central-limit-theorem/');
  const figure = page.locator('[data-limit-figure]');
  await expect(figure.getByRole('img')).toHaveCount(2);
  await expect(figure.getByRole('img').nth(0)).toHaveAccessibleName(
    /精确值 0.982400，近似 0.982136/,
  );
  await expect(figure.getByRole('img').nth(1)).toHaveAccessibleName(/绝对误差 0.096514/);
  await expect(figure.locator('[data-exact-cdf]')).toHaveCount(2);
  await expect(figure.locator('[data-normal-cdf]')).toHaveCount(2);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-clt-desktop.png' });
  await page.getByRole('radio', { name: '中心化后除以标准差的和', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/central-limit-theorem\//);
  await expect(figure.getByRole('img').nth(1)).toHaveAccessibleName(/absolute error 0.096514/);
  await expect(page.locator('.article-prose')).toContainText(
    'individual observations become normal',
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/central-limit-theorem/');
  const first = await figure.locator('section').nth(0).boundingBox();
  const second = await figure.locator('section').nth(1).boundingBox();
  expect(second!.y).toBeGreaterThan(first!.y + first!.height);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await figure.screenshot({ path: '/tmp/ai-wiki-clt-mobile.png' });
  await page.goto('/zh/wiki/covariance-correlation/');
  await page
    .getByRole('radio', { name: '两者仍可有依赖关系；Y=0 会确定 X=0。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.goto('/zh/wiki/beta-dirichlet/');
  await page
    .getByRole('radio', { name: '均值不变，各分量方差缩小到原来的 11/101。', exact: true })
    .check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.goto('/zh/wiki/law-large-numbers/');
  await expect(page.locator('.article-prose table')).toContainText('0.056888');
  await page.goto('/zh/wiki/likelihood/');
  await expect(page.locator('.article-prose')).toContainText('两个离散假设');
  await page.getByText('查看技术检查记录（AI）', { exact: true }).click();
  await expect(page.locator('#references')).toContainText('离散假设');
  expect(errors).toEqual([]);
});

test('inference articles preserve search aliases, uncertainty distinctions, and mobile reading', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MAP');
  await page
    .locator('.search-results')
    .getByRole('link')
    .filter({ hasText: '最大后验' })
    .first()
    .click();
  await expect(page).toHaveURL(/\/zh\/wiki\/map-estimation\//);
  await page.getByRole('radio', { name: '5/8，因为变换密度要乘 p(1−p)。', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/map-estimation\//);
  await expect(page.locator('.article-prose')).toContainText(
    'A change of coordinates can move a density peak',
  );
  await page.goto('/zh/wiki/confidence-intervals/');
  await expect(page.locator('.article-prose table')).toContainText('0.924516');
  await page.locator('.article-prose table').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-confidence-desktop.png' });
  await page.getByRole('radio', { name: '约 92.45%', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.getByText('查看技术检查记录（AI）', { exact: true }).click();
  await expect(page.locator('.review-record')).toContainText('70 位 Decimal');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/posterior-predictive/');
  await expect(page.locator('.article-prose')).toContainText('21/22');
  await page.locator('#theory').scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.screenshot({ path: '/tmp/ai-wiki-predictive-mobile.png' });
  await page.goto('/zh/wiki/bootstrap/');
  await expect(page.locator('.article-prose pre')).toContainText('exact_center = mean(values)');
  await expect(page.locator('.article-prose')).toContainText('有放回');
  await page.goto('/zh/wiki/conjugate-priors/');
  await expect(page.locator('.article-prose')).toContainText('正规先验（proper priors）');
  await page.goto('/en/wiki/kl-divergence/');
  await expect(page.locator('.article-prose')).toContainText('not a metric distance');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('classical models show fitted geometry and distinguish local solutions from guarantees', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/zh/wiki/linear-regression/');
  const line = page.locator('[data-regression-figure="line"]');
  await expect(line.locator('[data-training-point]')).toHaveCount(3);
  await expect(line.locator('[data-heldout-point]')).toHaveCount(1);
  await expect(line.getByRole('img')).toHaveAccessibleName(/橙色空心点.*留出观测/);
  await line.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-linear-desktop.png' });
  await page.goto('/zh/wiki/ridge-regression/');
  const ridge = page.locator('[data-regression-figure="ridge"]');
  await expect(ridge.locator('[data-ridge-curve]')).toHaveCount(2);
  await expect(ridge.getByRole('img')).toHaveAccessibleName(/单列斜率1，重复两列的合并斜率4\/3/);
  await page.getByRole('radio', { name: '单列用λ/2', exact: true }).check();
  await page.getByRole('button', { name: '检查答案', exact: true }).click();
  await expect(page.getByRole('status').filter({ hasText: '答对了' })).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/ridge-regression\//);
  await expect(ridge.getByRole('img')).toHaveAccessibleName(/one column gives slope 1/);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/zh/wiki/ridge-regression/');
  await ridge.scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await ridge.screenshot({ path: '/tmp/ai-wiki-ridge-mobile.png' });
  await page.goto('/en/wiki/kmeans/');
  await expect(page.locator('.article-prose')).toContainText('local minimum');
  await expect(
    page.getByRole('link', { name: 'k-means++ directory entry (article pending)', exact: true }),
  ).toHaveAttribute('href', '/en/catalogue/?q=kmeans-initialization#kmeans-initialization');
  await page.goto('/zh/wiki/pca/');
  await expect(page.locator('.article-prose pre')).toContainText('fit_pca2');
  await expect(page.locator('.article-prose')).toContainText('80%');
  await page.goto('/en/wiki/logistic-regression/');
  await expect(page.locator('.article-prose')).toContainText('no finite MLE');
  await expect(page.locator('.katex-error')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('policy histories distinguish recommendations, dates and teaching examples', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases = [
    ['alpac', '按科学价值开展计算语言学，并改善翻译流程'],
    ['lighthill', '把智能行为的可能机制作为科学问题'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
  }
  await page.goto('/zh/wiki/alpac/');
  await expect(page.locator('.article-prose')).toContainText('137 分钟');
  await page.locator('.article-prose h2#implementation').scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-alpac-mobile.png' });
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['alpac-first-printing-1966', '1966-11'],
      ['lighthill-report-prepared-1972', '1972-07'],
      ['sutherland-response-prepared-1972', '1972-08'],
      ['lighthill-bbc-broadcast-1973', '1973-06'],
    ]) {
      await expect(page.locator(`#${id} [data-date-precision="month"]`)).toContainText(date);
    }
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('ALPAC');
  await page.locator('.search-results a[href="/zh/wiki/alpac/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/alpac\/$/);
  expect(errors).toEqual([]);
});

test('industry histories preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['first-ai-winter', '总额下降，分项变化仍须分别检查'],
    ['expert-systems-boom', '表现满意，但不断增长的规则库越来越难修改'],
    ['fifth-generation', '已发布软件常依赖潜在用户没有的专门机器'],
    ['lisp-machines', '根S仍能到达共享尾部'],
    ['second-ai-winter', '正确完成任务本身不保证净收益为正'],
    ['connectionism', '该编码丢失了区分所需的角色信息'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'lisp-machines' || slug === 'fifth-generation') {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(3);
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['lisp-processor-memo-1979', '1979-03'],
      ['xcon-production-use-1980', '1980-01'],
      ['fgcs-followon-start-1993', '1993-04'],
      ['klic-sequential-release-1993', '1993-11'],
    ]) {
      await expect(page.locator(`#${id} [data-date-precision="month"]`)).toContainText(date);
    }
    await expect(page.locator('#pdp-volumes-1986')).toBeAttached();
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('PDP');
  await page.locator('.search-results a[href="/zh/wiki/connectionism/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/connectionism\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('XCON');
  await page.locator('.search-results a[href="/en/wiki/expert-systems-boom/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/expert-systems-boom\/$/);
  expect(errors).toEqual([]);
});

test('modern milestone histories preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['statistical-turn', 'E2，因为结合模型下0.09高于0.06'],
    ['deep-blue', '改进系统按比赛规则以3.5比2.5赢下六局比赛'],
    ['imagenet-history', '95%的已接受图片符合目标标签'],
    ['alexnet-history', '七个CNN，包括两个预训练变体'],
    ['deep-learning-revival', '预训练与微调，并说明数据访问和评测条件'],
    ['watson-history', '可帮助判断按规则作答是否值得'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (slug === 'alexnet-history' || slug === 'imagenet-history') {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        slug === 'alexnet-history' ? 3 : 2,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['statistical-mt-paper-1990', '1990-06'],
      ['deep-blue-match-1996', '1996-02'],
      ['deep-blue-rematch-1997', '1997-05'],
      ['watson-jeopardy-contest-2011', '2011-02'],
    ]) {
      await expect(page.locator(`#${id} [data-date-precision="month"]`)).toContainText(date);
    }
    await expect(
      page.locator('#deep-autoencoder-science-2006 [data-date-precision="day"]'),
    ).toContainText('2006-07-28');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('DeepQA');
  await page.locator('.search-results a[href="/zh/wiki/watson-history/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/watson-history\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('AlexNet');
  await page.locator('.search-results a[href="/en/wiki/alexnet-history/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/alexnet-history\/$/);
  expect(errors).toEqual([]);
});

test('final batch-eight histories preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['alphago-history', '人类棋谱示范'],
    ['transformer-history', '变成四倍'],
    ['foundation-models-history', '需要适配的共同且不完整的基础'],
    ['chatgpt-history', '该选定样本上的偏好'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(2);
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['alphago-fan-hui-match-2015', '2015-10'],
      ['alphago-lee-sedol-match-2016', '2016-03'],
    ]) {
      await expect(page.locator(`#${id} [data-date-precision="month"]`)).toContainText(date);
    }
    for (const [id, date] of [
      ['foundation-model-report-v1-2021', '2021-08-16'],
      ['instructgpt-preprint-2022', '2022-03-04'],
      ['chatgpt-research-preview-2022', '2022-11-30'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('CRFM');
  await page.locator('.search-results a[href="/zh/wiki/foundation-models-history/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/foundation-models-history\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('InstructGPT');
  await page.locator('.search-results a[href="/en/wiki/chatgpt-history/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/chatgpt-history\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine institutions histories preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['open-models-history', '该准确模型版本适用的条款'],
    ['ai-hardware-history', '约快1.82倍'],
    ['ai-benchmarks-history', '汇总权重变了'],
    ['ai-funding-history', '重复计算50；总额仍是100'],
    ['ai-china-history', '一项目标'],
    ['ai-europe-history', '两个成员国的独立企业'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        slug === 'ai-funding-history'
          ? 4
          : ['open-models-history', 'ai-china-history', 'ai-europe-history'].includes(slug)
            ? 3
            : 2,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['china-ai-plan-publication-2017', '2017-07-20'],
      ['glue-first-preprint-2018', '2018-04-20'],
      ['darpa-ai-next-announced-2018', '2018-09-07'],
      ['ec-coordinated-ai-plan-2018', '2018-12-07'],
      ['gpt2-final-model-release-2019', '2019-11-05'],
      ['osi-osaid-version1-release-2024', '2024-10-28'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    await expect(
      page.locator('#esprit-first-programme-1984-1988 [data-date-precision="range"]'),
    ).toContainText('1984');
    await expect(
      page.locator('#esprit-first-programme-1984-1988 [data-date-precision="range"]'),
    ).toContainText('1988');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('OSAID');
  await page.locator('.search-results a[href="/zh/wiki/open-models-history/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/open-models-history\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('ESPRIT');
  await page.locator('.search-results a[href="/en/wiki/ai-europe-history/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/ai-europe-history\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine debates preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['symbolic-connectionist-debate', '这个编码丢掉了角色区别'],
    ['chinese-room', '仅执行程序是否足以产生理解'],
    ['frame-problem-history', '明确的持续性与作用完整性说明'],
    ['embodied-cognition-history', '它仍可能储存状态并使用设计好的控制策略'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        ['frame-problem-history', 'embodied-cognition-history'].includes(slug) ? 3 : 2,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    await expect(
      page.locator('#physical-symbol-hypothesis-paper-1976 [data-date-precision="month"]'),
    ).toContainText('1976-03');
    for (const [id, date] of [
      ['chinese-room-target-article-1980', '1980'],
      ['wilson-six-embodiment-claims-2002', '2002'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="year"]`)).toContainText(date);
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('中文房间');
  await page.locator('.search-results a[href="/zh/wiki/chinese-room/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/chinese-room\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('Subsumption');
  await page.locator('.search-results a[href="/en/wiki/embodied-cognition-history/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/embodied-cognition-history\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine biographies preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['mccarthy', '结论可由已陈述的理论推出'],
    ['minsky', '交互、优先级与失败情况的说明'],
    ['newell-simon', '考察过的备选、顺序与停止行为'],
    ['rosenblatt', '否，学习需要更新过程与证据'],
    ['shannon', '它能检测每个单比特翻转'],
    ['wiener', '只确定了它在已给定情况中的误差'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        slug === 'shannon' ? 4 : 3,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['wiener-mit-appointment-1919', '1919'],
      ['mccarthy-stanford-appointment-1962', '1962'],
      ['minsky-media-lab-1985', '1985'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="year"]`)).toContainText(date);
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('麦卡锡');
  await page.locator('.search-results a[href="/zh/wiki/mccarthy/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/mccarthy\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('Theseus');
  await page.locator('.search-results a[href="/en/wiki/shannon/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/shannon\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine modern researchers preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['pearl', '它们对Y的机制有不同假设'],
    ['hinton', '两个给定规则是否依赖不同特征'],
    ['lecun', '后续概率以前面阶段正确为条件'],
    ['bengio', '归一化等有效概率构造'],
    ['feifei-li', '两名标注者是否使用相同标签规则'],
    ['sutton-barto', '评价标准对延迟奖励赋予不同权重'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        ['pearl', 'hinton', 'sutton-barto'].includes(slug) ? 2 : 3,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['deep-learning-turing-announced-2019', '2019-03-27'],
      ['sutton-barto-turing-announced-2025', '2025-03-05'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    await expect(
      page.locator('#hopfield-hinton-physics-2024 [data-date-precision="year"]'),
    ).toContainText('2024');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('珀尔');
  await page.locator('.search-results a[href="/zh/wiki/pearl/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/pearl\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('GTN');
  await page.locator('.search-results a[href="/en/wiki/lecun/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/lecun\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine research institutions preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['mit-ai-lab', '两名研究者的完成时间改变'],
    ['stanford-ai-lab', '明确解释以及覆盖、时序假设'],
    ['cmu-ai', '去除共享成员之前的成员关系'],
    ['bell-labs-ai', '给定条件下，可用性下降超过识别提升带来的收益'],
    ['deepmind-history', '学习流程，而不必共享相同已学参数'],
    ['openai-history', '明确的任命规则'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        ['mit-ai-lab', 'openai-history'].includes(slug) ? 2 : 3,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['bell-telephone-laboratories-established', '1925-01-01'],
      ['openai-founding-announcement', '2015-12-11'],
      ['google-deepmind-combination-announced', '2023-04-20'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    await expect(
      page.locator('#cmu-scs-formation-1988 [data-date-precision="year"]'),
    ).toContainText('1988');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('OpenAI Foundation');
  await page.locator('.search-results a[href="/zh/wiki/openai-history/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/openai-history\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('SAIL');
  await page.locator('.search-results a[href="/en/wiki/stanford-ai-lab/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/stanford-ai-lab\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine field histories preserve bilingual boundaries, teaching tables and dated evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string][] = [
    ['neural-translation-history', '6.6'],
    ['speech-recognition-history', '50%'],
    ['computer-vision-history', '3'],
    ['ai-art-history', '6'],
    ['ai-historical-method', '同一底层计划，不是发布完成证据'],
  ];
  for (const [slug, answer] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose pre[data-language="python"] code')).toHaveCount(0);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    if (true) {
      await expect(page.locator('.article-prose table tbody tr')).toHaveCount(
        slug === 'computer-vision-history' ? 2 : slug === 'ai-historical-method' ? 4 : 3,
      );
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    }
  }
  for (const lang of ['zh', 'en']) {
    await page.goto(`/${lang}/history/`);
    for (const [id, date] of [
      ['papert-summer-vision-memo-1966', '1966-07-07'],
      ['cohen-drawing-talk-1982', '1982-12-17'],
      ['seq2seq-first-preprint-2014', '2014-09-10'],
    ])
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    await expect(
      page.locator('#davis-spoken-digits-paper-1952 [data-date-precision="month"]'),
    ).toContainText('1952-11');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('AARON');
  await page.locator('.search-results a[href="/zh/wiki/ai-art-history/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/ai-art-history\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('source criticism');
  await page.locator('.search-results a[href="/en/wiki/ai-historical-method/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/ai-historical-method\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine symbolic algorithms preserve checked programs, bilingual formulas and scoped evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['temporal-planning', '7', 3],
    ['automated-theorem-proving', 'q或非q', 2],
    ['program-synthesis', '该有界语法内没有程序符合声明域', 2],
    ['inductive-logic-programming', '28', 2],
    ['common-sense-reasoning', '在声明模型中仍然未知', 2],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    for (const locale of ['zh', 'en']) {
      const pre = page.locator('.article-prose pre[data-language="python"]');
      await expect(pre).toHaveCount(1);
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (text: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = text;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      await expect(pre.getByRole('button')).toHaveText(locale === 'zh' ? '已复制' : 'Copied');
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
      if (locale === 'zh') {
        await page.locator('[data-language-switch]').click();
        await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    await page.locator('.article-prose pre[data-language="python"]').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  for (const locale of ['zh', 'en']) {
    await page.goto(`/${locale}/history/`);
    await expect(
      page.locator('#pddl21-jair-publication-2003 [data-date-precision="month"]'),
    ).toContainText('2003-12');
    await expect(
      page.locator('#finite-sketch-synthesis-2006 [data-date-precision="year"]'),
    ).toContainText('2006');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('CEGIS');
  await page.locator('.search-results a[href="/zh/wiki/program-synthesis/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/program-synthesis\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('ILP');
  await page.locator('.search-results a[href="/en/wiki/inductive-logic-programming/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/inductive-logic-programming\/$/);
  expect(errors).toEqual([]);
});

test('batch-nine vision algorithms preserve checked programs, bilingual formulas and scoped evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['image-formation', '(-1,0,0)', 5],
    ['image-filtering', '只有中心系数1/4乘到了非零值。', 4],
    ['edges-corners', '81倍', 4],
    ['sift', '估计关键点尺度与方向', 3],
    ['hog', '3780', 3],
    ['optical-flow', '其梯度只约束一个方向。', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    for (const locale of ['zh', 'en']) {
      const pre = page.locator('.article-prose pre[data-language="python"]');
      await expect(pre).toHaveCount(1);
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (text: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = text;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      await expect(pre.getByRole('button')).toHaveText(locale === 'zh' ? '已复制' : 'Copied');
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
      if (locale === 'zh') {
        await page.locator('[data-language-switch]').click();
        await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    await page.locator('.article-prose pre[data-language="python"]').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  for (const locale of ['zh', 'en']) {
    await page.goto(`/${locale}/history/`);
    await expect(
      page.locator('#zhang-planar-calibration-report-1998 [data-date-precision="day"]'),
    ).toContainText('1998-12-02');
    await expect(
      page.locator('#dalal-triggs-hog-paper-2005 [data-date-precision="year"]'),
    ).toContainText('2005');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('SIFT');
  await page.locator('.search-results a[href="/zh/wiki/sift/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/sift\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('HOG');
  await page.locator('.search-results a[href="/en/wiki/hog/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/hog\/$/);
  await page.goto('/zh/wiki/edges-corners/');
  const figure = page.locator('.article-prose img[src="/examples/vision/patch-responses.svg"]');
  await expect(figure).toBeVisible();
  expect(
    await figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
  ).toBe(true);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-corner-figure-mobile.png' });
  for (const slug of ['edges-corners', 'warmup']) {
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.goto(`/en/wiki/${slug}/`);
      const images = page.locator('.article-prose img:not(figure[data-anim] img)');
      expect(await images.count()).toBeGreaterThan(0);
      for (const img of await images.all()) {
        await img.scrollIntoViewIfNeeded();
        expect(
          await img.evaluate(
            (el: HTMLImageElement) =>
              el.complete && el.naturalWidth > 0 && el.getBoundingClientRect().right <= innerWidth,
          ),
        ).toBe(true);
      }
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
    }
  }
  expect(errors).toEqual([]);
});

test('batch-nine vision architectures preserve checked programs, bilingual formulas and scoped evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['image-classification', '模型正确预测了那些验证观测。', 3],
    ['lenet', '84，是平方距离', 5],
    ['alexnet', '核11、步幅4、填充2、输出55', 3],
    ['vgg', '还计入三个全连接层。', 3],
    ['inception', '11', 4],
    ['resnet', 'ReLU(x)', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    for (const locale of ['zh', 'en']) {
      const pre = page.locator('.article-prose pre[data-language="python"]');
      await expect(pre).toHaveCount(1);
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (text: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = text;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      await expect(pre.getByRole('button')).toHaveText(locale === 'zh' ? '已复制' : 'Copied');
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
      if (locale === 'zh') {
        await page.locator('[data-language-switch]').click();
        await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    await page.locator('.article-prose pre[data-language="python"]').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  for (const locale of ['zh', 'en']) {
    await page.goto(`/${locale}/history/`);
    await expect(
      page.locator('#lenet5-document-recognition-paper-1998 [data-date-precision="month"]'),
    ).toContainText('1998-11');
    await expect(
      page.locator('#resnet-cvpr-paper-2016 [data-date-precision="year"]'),
    ).toContainText('2016');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('VGG16');
  await page.locator('.search-results a[href="/zh/wiki/vgg/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/vgg\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('ResNet');
  await page.locator('.search-results a[href="/en/wiki/resnet/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/resnet\/$/);
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('GoogleNet');
  await page.locator('.search-results a[href="/zh/wiki/inception/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/inception\/$/);
  await page.goto('/zh/wiki/image-classification/');
  const figure = page.locator(
    '.article-prose img[src="/examples/vision/classification-shift.svg"]',
  );
  await expect(figure).toBeVisible();
  expect(
    await figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
  ).toBe(true);
  await figure.scrollIntoViewIfNeeded();
  await page.screenshot({ path: '/tmp/ai-wiki-classification-figure-mobile.png' });
  for (const slug of ['image-classification', 'edges-corners']) {
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.goto(`/en/wiki/${slug}/`);
      const images = page.locator('.article-prose img:not(figure[data-anim] img)');
      expect(await images.count()).toBeGreaterThan(0);
      for (const img of await images.all()) {
        await img.scrollIntoViewIfNeeded();
        expect(
          await img.evaluate(
            (el: HTMLImageElement) =>
              el.complete && el.naturalWidth > 0 && el.getBoundingClientRect().right <= innerWidth,
          ),
        ).toBe(true);
      }
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
    }
  }
  expect(errors).toEqual([]);
});

test('batch-ten efficient architectures preserve checked programs, bilingual formulas and scoped evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['densenet', '17', 3],
    ['mobilenet', '不加末端激活，只在尺寸与步幅允许时加捷径', 5],
    ['efficientnet', '2', 3],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    for (const locale of ['zh', 'en']) {
      const pre = page.locator('.article-prose pre[data-language="python"]');
      await expect(pre).toHaveCount(1);
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (text: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = text;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      await expect(pre.getByRole('button')).toHaveText(locale === 'zh' ? '已复制' : 'Copied');
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
      if (locale === 'zh') {
        await page.locator('[data-language-switch]').click();
        await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    await page.locator('.article-prose pre[data-language="python"]').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  for (const locale of ['zh', 'en']) {
    await page.goto(`/${locale}/history/`);
    await expect(
      page.locator('#densenet-cvpr-paper-2017 [data-date-precision="year"]'),
    ).toContainText('2017');
    await expect(
      page.locator('#mobilenet-v2-cvpr-paper-2018 [data-date-precision="year"]'),
    ).toContainText('2018');
    await expect(
      page.locator('#efficientnet-icml-paper-2019 [data-date-precision="year"]'),
    ).toContainText('2019');
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('MobileNetV2');
  await page.locator('.search-results a[href="/zh/wiki/mobilenet/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/mobilenet\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('EfficientNet-B0');
  await page.locator('.search-results a[href="/en/wiki/efficientnet/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/efficientnet\/$/);
  for (const width of [390, 768, 1536]) {
    await page.setViewportSize({ width, height: 1024 });
    await page.goto('/zh/wiki/efficientnet/');
    await page.locator('.article-prose table').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/aiwiki-010a-efficientnet-${width}.png` });
  }
  expect(errors).toEqual([]);
});

test('batch-ten U-Net preserves crop geometry and full training and bilingual interactions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/unet/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /U-Net：/ : /U-Net:/);
    await page.screenshot({ path: `/tmp/aiwiki-010j-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(7);
    await expect(page.locator('.article-prose')).toContainText('0.692813');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    const ordinaryProse = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((element) => element.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(ordinaryProse).not.toMatch(/\b(?:w_c|w_0|d_1|d_2|n_out|n_in)\b/);

    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '18×18×8：每侧裁4像素，再拼接。'
            : '18×18×8: crop four pixels per side, then concatenate.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/unet/$`));
    await page.goto(`/${locale}/wiki/unet/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010j-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width === 390) {
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010j-zh-loss-mobile.png' });
      }
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect(figure).toBeVisible();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      if (width !== 768)
        await page
          .locator('.article-prose figure:not([data-anim])')
          .screenshot({ path: `/tmp/aiwiki-010j-${locale}-figure-${width}.png` });
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010j-unet-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#unet-first-preprint-2015`);
    await expect(
      page.locator('#unet-first-preprint-2015 [data-date-precision="day"]'),
    ).toContainText('2015-05-18');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('UNet');
    await page.locator(`.search-results a[href="/${locale}/wiki/unet/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/unet/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten semantic segmentation preserves pixel supervision and metrics and bilingual interactions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/semantic-segmentation/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /语义分割：/ : /Semantic segmentation:/);
    await page.screenshot({ path: `/tmp/aiwiki-010i-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('0.913866');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    const ordinaryProse = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((element) => element.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(ordinaryProse).not.toMatch(/\b(?:z_ijk|w_k|q_ijf|y_ij|C_kk)\b/);

    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '0.495：平均背景IoU0.99与前景IoU0。'
            : '0.495: average 0.99 background IoU and 0 foreground IoU.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/semantic-segmentation/$`),
    );
    await page.goto(`/${locale}/wiki/semantic-segmentation/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010i-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width === 390) {
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010i-zh-loss-mobile.png' });
      }
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect(figure).toBeVisible();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      if (width !== 768)
        await page
          .locator('.article-prose figure:not([data-anim])')
          .screenshot({ path: `/tmp/aiwiki-010i-${locale}-figure-${width}.png` });
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010i-semantic-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#fcn-first-preprint-2014`);
    await expect(
      page.locator('#fcn-first-preprint-2014 [data-date-precision="day"]'),
    ).toContainText('2014-11-14');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('mIoU');
    await page.locator(`.search-results a[href="/${locale}/wiki/semantic-segmentation/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/semantic-segmentation/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten DETR preserves set prediction reasoning and bilingual interactions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/detr/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /DETR：/ : /DETR:/);
    await page.screenshot({ path: `/tmp/aiwiki-010h-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(9);
    await expect(page.locator('.article-prose')).toContainText('7.438932');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    const ordinaryProse = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((element) => element.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(ordinaryProse).not.toMatch(/\b(?:c_i|g_i|b_j|p_j|y_j|a_j|u_i|v_j)\b/);

    await page
      .getByRole('radio', {
        name:
          locale === 'zh' ? 'log2：共同正权重约掉。' : 'log2: the common positive weight cancels.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/detr/$`));
    await page.goto(`/${locale}/wiki/detr/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010h-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width === 390) {
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010h-zh-loss-mobile.png' });
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010h-detr-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#detr-first-preprint-2020`);
    await expect(
      page.locator('#detr-first-preprint-2020 [data-date-precision="day"]'),
    ).toContainText('2020-05-26');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('DEtection TRansformer');
    await page.locator(`.search-results a[href="/${locale}/wiki/detr/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/detr/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten SSD preserves default-box reasoning and bilingual interactions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/ssd/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /SSD：/ : /SSD:/);
    await page.screenshot({ path: `/tmp/aiwiki-010g-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(6);
    await expect(page.locator('.article-prose')).toContainText('6.022782');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    const ordinaryProse = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((element) => element.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(ordinaryProse).not.toMatch(/\b(?:H_s|W_s|A_s|p_0|y_i|l_i|t_i|v_x|v_w|t_x|t_w)\b/);

    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '九个：预算按正匹配框数计算。'
            : 'Nine: the budget uses matched positive boxes.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/ssd/$`));
    await page.goto(`/${locale}/wiki/ssd/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010g-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width === 390) {
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010g-zh-loss-mobile.png' });
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010g-ssd-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#ssd-first-preprint-2015`);
    await expect(
      page.locator('#ssd-first-preprint-2015 [data-date-precision="day"]'),
    ).toContainText('2015-12-08');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('Single Shot MultiBox Detector');
    await page.locator(`.search-results a[href="/${locale}/wiki/ssd/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/ssd/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten YOLO preserves grid reasoning and bilingual interactions', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/yolo/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /YOLO 系列/ : /The YOLO family/);
    await page.screenshot({ path: `/tmp/aiwiki-010f-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(6);
    await expect(page.locator('.article-prose')).toContainText('0.125');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '其置信值被推向零，不承担该目标的框回归项。'
            : 'Its confidence is pushed toward zero; it gets no target-box regression term.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/yolo/$`));
    await page.goto(`/${locale}/wiki/yolo/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010f-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width === 390) {
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010f-zh-loss-mobile.png' });
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010f-yolo-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#yolo-v1-cvpr2016-paper`);
    await expect(
      page.locator('#yolo-v1-cvpr2016-paper [data-date-precision="year"]'),
    ).toContainText('2016');
    await expect(page.locator('#yolo9000-v1-preprint [data-date-precision="day"]')).toContainText(
      '2016-12-25',
    );
    await expect(page.locator('#yolov3-v1-preprint [data-date-precision="day"]')).toContainText(
      '2018-04-08',
    );
    await expect(page.locator('#yolov4-v1-preprint [data-date-precision="day"]')).toContainText(
      '2020-04-23',
    );
    await expect(page.locator('#yolox-v1-preprint [data-date-precision="day"]')).toContainText(
      '2021-07-18',
    );
    await expect(page.locator('#yolov7-v1-preprint [data-date-precision="day"]')).toContainText(
      '2022-07-06',
    );
    await expect(page.locator('#yolov6-v1-preprint [data-date-precision="day"]')).toContainText(
      '2022-09-07',
    );
    await expect(page.locator('#yolov9-v1-preprint [data-date-precision="day"]')).toContainText(
      '2024-02-21',
    );
    await expect(page.locator('#yolov10-v1-preprint [data-date-precision="day"]')).toContainText(
      '2024-05-23',
    );
    await expect(page.locator('#yolov12-v1-preprint [data-date-precision="day"]')).toContainText(
      '2025-02-18',
    );
    await expect(page.locator('#yolov13-v1-preprint [data-date-precision="day"]')).toContainText(
      '2025-06-21',
    );
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('YOLO26');
    await page.locator(`.search-results a[href="/${locale}/wiki/yolo/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/yolo/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten R-CNN preserves box reasoning and bilingual interactions', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/rcnn/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /R-CNN 系列/ : /The R-CNN family/);
    await page.screenshot({ path: `/tmp/aiwiki-010e-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(5);
    await expect(page.locator('.article-prose')).toContainText('0.532606');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await page
      .getByRole('radio', {
        name: locale === 'zh' ? '只参与分类损失' : 'Classification only',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/rcnn/$`));
    await page.goto(`/${locale}/wiki/rcnn/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010e-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010e-rcnn-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#rcnn-first-preprint-2013`);
    await expect(
      page.locator('#rcnn-first-preprint-2013 [data-date-precision="day"]'),
    ).toContainText('2013-11-11');
    await expect(
      page.locator('#fast-rcnn-iccv-paper-2015 [data-date-precision="year"]'),
    ).toContainText('2015');
    await expect(
      page.locator('#faster-rcnn-v1-preprint-2015 [data-date-precision="day"]'),
    ).toContainText('2015-06-04');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('Faster R-CNN');
    await page.locator(`.search-results a[href="/${locale}/wiki/rcnn/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/rcnn/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten NMS preserves score decay and bilingual interactions', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/nonmaximum-suppression/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /非极大值抑制/ : /Non-maximum suppression/);
    await page.screenshot({ path: `/tmp/aiwiki-010d-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(3);
    await expect(page.locator('.article-prose')).toContainText('0.165347');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await page
      .getByRole('radio', {
        name: locale === 'zh' ? '选择更新后分数最高者' : 'Choose the highest updated score',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/nonmaximum-suppression/$`),
    );
    await page.goto(`/${locale}/wiki/nonmaximum-suppression/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010d-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010d-nms-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#soft-nms-iccv-paper-2017`);
    await expect(
      page.locator('#soft-nms-iccv-paper-2017 [data-date-precision="year"]'),
    ).toContainText('2017');
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('Soft-NMS');
    await page.locator(`.search-results a[href="/${locale}/wiki/nonmaximum-suppression/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/nonmaximum-suppression/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten detection foundation preserves AP reasoning and bilingual interactions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en']) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    const response = await page.goto(`/${locale}/wiki/object-detection/`);
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle(locale === 'zh' ? /目标检测/ : /Object detection/);
    await page.screenshot({ path: `/tmp/aiwiki-010c-${locale}-opening-desktop.png` });
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(3);
    await expect(page.locator('.article-prose')).toContainText('0.834983');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await page.getByRole('radio', { name: '5/6', exact: true }).check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const displayed = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(displayed);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/object-detection/$`),
    );
    await page.goto(`/${locale}/wiki/object-detection/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      if (width === 390) {
        await page.evaluate(() => window.scrollTo(0, 0));
        await page.screenshot({ path: `/tmp/aiwiki-010c-${locale}-opening-mobile.png` });
      }
      for (const selector of [
        '.article-prose table',
        '.article-prose .katex-display',
        '.article-prose pre[data-language="python"]',
      ]) {
        await page.locator(selector).first().scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      if (locale === 'zh' && width !== 768) {
        await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
        await page.screenshot({ path: `/tmp/aiwiki-010c-detection-${width}.png` });
      }
    }
    await page.goto(`/${locale}/history/#voc2010-ap-protocol`);
    await expect(page.locator('#voc2010-ap-protocol [data-date-precision="year"]')).toContainText(
      '2010',
    );
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('IoU');
    await page.locator(`.search-results a[href="/${locale}/wiki/object-detection/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/object-detection/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten vision transformers preserve checked programs, bilingual formulas and scoped evidence', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const cases: [string, string, number][] = [
    ['vision-transformers', '17', 5],
    ['swin-transformer', '防止图像两端出现人为连接', 4],
  ];
  for (const [slug, answer, formulas] of cases) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    await page.goto(`/zh/wiki/${slug}/`);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
    await page.getByRole('radio', { name: answer, exact: true }).check();
    await page.getByRole('button', { name: '检查答案', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('答对了');
    for (const locale of ['zh', 'en']) {
      const pre = page.locator('.article-prose pre[data-language="python"]');
      await expect(pre).toHaveCount(1);
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (text: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = text;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      await expect(pre.getByRole('button')).toHaveText(locale === 'zh' ? '已复制' : 'Copied');
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(formulas);
      if (locale === 'zh') {
        await page.locator('[data-language-switch]').click();
        await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await page.locator('.article-prose .katex-display').first().scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.screenshot({ path: `/tmp/ai-wiki-${slug}-mobile.png` });
    await page.locator('.article-prose pre[data-language="python"]').scrollIntoViewIfNeeded();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  }
  for (const locale of ['zh', 'en']) {
    await page.goto(`/${locale}/history/`);
    await expect(page.locator('#vit-iclr-paper-2021 [data-date-precision="year"]')).toContainText(
      '2021',
    );
    await expect(page.locator('#swin-iccv-paper-2021 [data-date-precision="year"]')).toContainText(
      '2021',
    );
  }
  await page.goto('/zh/');
  await page.getByRole('button', { name: '搜索百科', exact: true }).click();
  await page.getByRole('textbox', { name: '搜索词', exact: true }).fill('ViT-B/16');
  await page.locator('.search-results a[href="/zh/wiki/vision-transformers/"]').click();
  await expect(page).toHaveURL(/\/zh\/wiki\/vision-transformers\/$/);
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('Swin-T');
  await page.locator('.search-results a[href="/en/wiki/swin-transformer/"]').click();
  await expect(page).toHaveURL(/\/en\/wiki\/swin-transformer\/$/);
  for (const locale of ['zh', 'en']) {
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.goto(`/${locale}/wiki/swin-transformer/`);
      const figure = page.locator(
        '.article-prose img[src="/examples/vision/swin-window-neighbors.svg"]',
      );
      await figure.scrollIntoViewIfNeeded();
      expect(
        await figure.evaluate(
          (el: HTMLImageElement) =>
            el.complete && el.naturalWidth > 0 && el.getBoundingClientRect().right <= innerWidth,
        ),
      ).toBe(true);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      if (locale === 'zh') await page.screenshot({ path: `/tmp/aiwiki-010b-swin-${width}.png` });
      await page.locator('.article-prose table').scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
    }
  }
  expect(errors).toEqual([]);
});

for (const item of [
  {
    topic: 'instance-segmentation',
    equations: 6,
    text: '0.8349835',
    alias: 'instance masks',
    answer: { zh: '0.48：交集12，并集25。', en: '0.48: intersection 12, union 25.' },
  },
  {
    topic: 'mask-rcnn',
    equations: 8,
    text: '0.693036111',
    alias: 'MaskRCNN',
    answer: {
      zh: '只有类别1；其他通道从该掩码项得到零梯度。',
      en: 'Only class 1; other channels receive zero from this mask term.',
    },
  },
]) {
  test(`batch-ten instance pair ${item.topic} preserves bilingual computation and reading`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on('pageerror', (error) => errors.push(error.message));
    page.on('console', (message) => {
      if (['error', 'warning'].includes(message.type())) errors.push(message.text());
    });
    for (const locale of ['zh', 'en'] as const) {
      await page.setViewportSize({ width: 1536, height: 1024 });
      expect((await page.goto(`/${locale}/wiki/${item.topic}/`))?.status()).toBe(200);
      await expect(page).toHaveTitle(
        item.topic === 'mask-rcnn'
          ? /Mask R-CNN/
          : locale === 'zh'
            ? /实例分割/
            : /Instance segmentation/,
      );
      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(item.equations);
      await expect(page.locator('.article-prose')).toContainText(item.text);
      await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
      await page.screenshot({
        path: `/tmp/aiwiki-010k-${item.topic}-${locale}-opening-desktop.png`,
      });
      await page.getByRole('radio', { name: item.answer[locale], exact: true }).check();
      await page
        .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
        .click();
      await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
      const pre = page.locator('.article-prose pre[data-language="python"]');
      const displayed = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (value: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = value;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(displayed);
      await page.locator('[data-language-switch]').click();
      await expect(page).toHaveURL(
        new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/${item.topic}/$`),
      );
      await page.goto(`/${locale}/wiki/${item.topic}/`);
      for (const width of [390, 768, 1536]) {
        await page.setViewportSize({ width, height: 1024 });
        await page.evaluate(() => window.scrollTo(0, 0));
        if (width === 390)
          await page.screenshot({
            path: `/tmp/aiwiki-010k-${item.topic}-${locale}-opening-mobile.png`,
          });
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await pre.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
        if (item.topic === 'instance-segmentation') {
          const figure = page.locator('.article-prose figure:not([data-anim]) img');
          await figure.scrollIntoViewIfNeeded();
          await expect
            .poll(() =>
              figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
            )
            .toBe(true);
          await expect
            .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
            .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
          if (width !== 768)
            await page
              .locator('.article-prose figure:not([data-anim])')
              .screenshot({ path: `/tmp/aiwiki-010k-${locale}-figure-${width}.png` });
        } else {
          await page.locator('.article-prose table').scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
          if (width === 390) {
            await page.locator('.article-prose .katex-display').nth(3).scrollIntoViewIfNeeded();
            await page.screenshot({ path: `/tmp/aiwiki-010k-${locale}-mask-gradient-mobile.png` });
          }
        }
      }
      await page.goto(`/${locale}/history/#maskrcnn-first-preprint-2017`);
      await expect(
        page.locator('#maskrcnn-first-preprint-2017 [data-date-precision="day"]'),
      ).toContainText('2017-03-20');
      await page.goto(`/${locale}/`);
      await page
        .getByRole('button', {
          name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
          exact: true,
        })
        .click();
      await page
        .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
        .fill(item.alias);
      await page.locator(`.search-results a[href="/${locale}/wiki/${item.topic}/"]`).click();
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${item.topic}/$`));
    }
    expect(errors).toEqual([]);
  });
}

test('batch-ten SAM preserves prompt geometry and version boundaries in both languages', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/segment-anything/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/Segment Anything/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('0.406731');
    await expect(page.locator('.article-prose')).toContainText('2026-03-27');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/modeling/prompt_encoder.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[paper]');
    await page.screenshot({ path: `/tmp/aiwiki-010l-${locale}-opening-desktop.png` });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '专用索引0掩码，不是三个候选中的最高分。'
            : 'The dedicated index-0 mask, not an argmax over the three alternatives.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/segment-anything/$`),
    );
    await page.goto(`/${locale}/wiki/segment-anything/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({ path: `/tmp/aiwiki-010l-${locale}-opening-mobile.png` });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({ path: `/tmp/aiwiki-010l-${locale}-figure-${width}.png` });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010l-zh-loss-mobile.png' });
      }
    }
    for (const [id, date] of [
      ['sam-first-preprint-2023', '2023-04-05'],
      ['sam2-first-preprint-2024', '2024-08-01'],
      ['sam21-suite-2024', '2024-09-30'],
      ['sam3-research-entry-2025', '2025-11-19'],
      ['sam31-object-multiplex-2026', '2026-03-27'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('SAM1');
    await page.locator(`.search-results a[href="/${locale}/wiki/segment-anything/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/segment-anything/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten pose preserves coordinates association and evaluation in both languages', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/pose-estimation/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/姿态估计|Pose estimation/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('0.367879');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(page.locator('.article-prose a[href*="/codecs/msra_heatmap.py"]')).not.toHaveCount(
      0,
    );
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[paper]');
    await page.screenshot({ path: `/tmp/aiwiki-010m-${locale}-opening-desktop.png` });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '已标注但不可见，仍计入位置误差。'
            : 'Labelled but not visible; include its position error.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/pose-estimation/$`),
    );
    await page.goto(`/${locale}/wiki/pose-estimation/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({ path: `/tmp/aiwiki-010m-${locale}-opening-mobile.png` });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({ path: `/tmp/aiwiki-010m-${locale}-figure-${width}.png` });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010m-zh-loss-mobile.png' });
      }
    }
    for (const [id, date] of [
      ['pose-deeppose-first-preprint-2013', '2013-12-17'],
      ['pose-hourglass-first-preprint-2016', '2016-03-22'],
      ['pose-paf-first-preprint-2016', '2016-11-24'],
      ['pose-integral-first-preprint-2017', '2017-11-22'],
      ['pose-video-first-preprint-2018', '2018-11-28'],
      ['pose-hrnet-first-preprint-2019', '2019-02-25'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="day"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('MPJPE');
    await page.locator(`.search-results a[href="/${locale}/wiki/pose-estimation/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/pose-estimation/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten face recognition preserves thresholds margins and unknown rejection', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/face-recognition/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/人脸识别|Face recognition/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(9);
    await expect(page.locator('.article-prose')).toContainText('2.809598');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/recognition/arcface_torch/losses.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[paper]');
    await page.screenshot({ path: `/tmp/aiwiki-010n-${locale}-opening-desktop.png` });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '拒绝身份匹配；最近模板不一定属于同一个人。'
            : 'Reject the identity match; the closest template need not be the same person.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/face-recognition/$`),
    );
    await page.goto(`/${locale}/wiki/face-recognition/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({ path: `/tmp/aiwiki-010n-${locale}-opening-mobile.png` });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({ path: `/tmp/aiwiki-010n-${locale}-figure-${width}.png` });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010n-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['eigenfaces-recognition-1991', '1991', 'year'],
      ['deepface-cvpr-2014', '2014', 'year'],
      ['facenet-first-preprint-2015', '2015-03-12', 'day'],
      ['arcface-first-preprint-2018', '2018-01-23', 'day'],
      ['nist8280-demographic-effects-2019', '2019-12-19', 'day'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('ArcFace');
    await page.locator(`.search-results a[href="/${locale}/wiki/face-recognition/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/face-recognition/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten OCR preserves CTC repeats decoding and document scope', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/ocr/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/OCR/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('4.692159');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/ppocr/postprocess/rec_postprocess.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[ctc]');
    await page.screenshot({ path: `/tmp/aiwiki-010o-${locale}-opening-desktop.png` });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? 'AA：先合并相邻重复，再删除blank。'
            : 'AA: merge adjacent repeats first, then remove blank.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/ocr/$`));
    await page.goto(`/${locale}/wiki/ocr/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({ path: `/tmp/aiwiki-010o-${locale}-opening-mobile.png` });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({ path: `/tmp/aiwiki-010o-${locale}-figure-${width}.png` });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010o-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['tesseract-open-source-2005', '2005', 'year'],
      ['crnn-first-preprint-2015', '2015-07-21', 'day'],
      ['dbnet-first-preprint-2019', '2019-11-20', 'day'],
      ['paddleocr3-report-2025', '2025-07-08', 'day'],
      ['ppocrv6-release-2026', '2026-06-11', 'day'],
      ['graves-ctc-paper-2006', '2006', 'year'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('CRNN');
    await page.locator(`.search-results a[href="/${locale}/wiki/ocr/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/ocr/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten image retrieval preserves geometry candidates and AP conventions', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/image-retrieval/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/Image retrieval|图像检索/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('0.991197');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(page.locator('.article-prose a[href*="/faiss/IndexIVFFlat.h"]')).not.toHaveCount(
      0,
    );
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[gem]');
    await page.screenshot({ path: `/tmp/aiwiki-010p-${locale}-opening-desktop.png` });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '正确图片可能已经不在候选集合里。'
            : 'The correct image may already be missing from the candidate set.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/image-retrieval/$`),
    );
    await page.goto(`/${locale}/wiki/image-retrieval/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({ path: `/tmp/aiwiki-010p-${locale}-opening-mobile.png` });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({ path: `/tmp/aiwiki-010p-${locale}-figure-${width}.png` });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010p-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['video-google-iccv-2003', '2003', 'year'],
      ['vlad-cvpr-2010', '2010', 'year'],
      ['netvlad-first-preprint-2015', '2015-11-23', 'day'],
      ['gem-first-preprint-2017', '2017-11-03', 'day'],
      ['revisitop-first-preprint-2018', '2018-03-29', 'day'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('NetVLAD');
    await page.locator(`.search-results a[href="/${locale}/wiki/image-retrieval/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/image-retrieval/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten video-understanding preserves temporal evidence and evaluation', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/video-understanding/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/Video understanding|视频理解/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('2.163638');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/timesformer/models/vit.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[timesformer]');
    await page.screenshot({
      path: `/tmp/aiwiki-010q-video-understanding-${locale}-opening-desktop.png`,
    });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '它不能唯一确定两次观察之间是否发生过该事件。'
            : 'It cannot uniquely establish whether that event occurred between the observations.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/video-understanding/$`),
    );
    await page.goto(`/${locale}/wiki/video-understanding/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({
          path: `/tmp/aiwiki-010q-video-understanding-${locale}-opening-mobile.png`,
        });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({
          path: `/tmp/aiwiki-010q-video-understanding-${locale}-figure-${width}.png`,
        });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010q-video-understanding-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['timesformer-first-preprint-2021', '2021-02-09', 'day'],
      ['videomae-first-preprint-2022', '2022-03-23', 'day'],
      ['longvideo-first-preprint-2024', '2024-07-22', 'day'],
      ['video-mme-first-preprint-2024', '2024-05-31', 'day'],
      ['video-mme-v2-first-preprint-2026', '2026-04-06', 'day'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('TimeSformer');
    await page.locator(`.search-results a[href="/${locale}/wiki/video-understanding/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/video-understanding/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten action-recognition preserves temporal evidence and evaluation', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/action-recognition/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/Action recognition|动作识别/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(8);
    await expect(page.locator('.article-prose')).toContainText('0.698840');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/mmaction/models/heads/tsn_head.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toMatch(/\b(?:T_I|T_P|w_j|d_h)\b/);
    expect(plain).not.toContain('[timesformer]');
    await page.screenshot({
      path: `/tmp/aiwiki-010q-action-recognition-${locale}-opening-desktop.png`,
    });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '它不能第二次认领同一个真值事件。'
            : 'It cannot claim the same ground-truth event a second time.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/action-recognition/$`),
    );
    await page.goto(`/${locale}/wiki/action-recognition/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({
          path: `/tmp/aiwiki-010q-action-recognition-${locale}-opening-mobile.png`,
        });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({
          path: `/tmp/aiwiki-010q-action-recognition-${locale}-figure-${width}.png`,
        });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010q-action-recognition-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['two-stream-first-preprint-2014', '2014-06-09', 'day'],
      ['tsn-first-preprint-2016', '2016-08-02', 'day'],
      ['i3d-first-preprint-2017', '2017-05-22', 'day'],
      ['c3d-conference-2015', '2015', 'year'],
      ['ava-conference-2018', '2018', 'year'],
      ['slowfast-conference-2019', '2019', 'year'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('SlowFast');
    await page.locator(`.search-results a[href="/${locale}/wiki/action-recognition/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/action-recognition/$`));
  }
  expect(errors).toEqual([]);
});

test('batch-ten object tracking preserves identity association and evaluation', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) errors.push(message.text());
  });
  for (const locale of ['zh', 'en'] as const) {
    await page.setViewportSize({ width: 1536, height: 1024 });
    expect((await page.goto(`/${locale}/wiki/object-tracking/`))?.status()).toBe(200);
    await expect(page).toHaveTitle(/Object tracking|目标跟踪/);
    await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
    await expect(page.locator('.article-prose .katex-display')).toHaveCount(12);
    await expect(page.locator('.article-prose')).toContainText('0.902043');
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    await expect(
      page.locator('.article-prose a[href*="/trackeval/metrics/hota.py"]'),
    ).not.toHaveCount(0);
    const plain = await page.locator('.article-prose p').evaluateAll((nodes) =>
      nodes
        .map((node) => {
          const copy = node.cloneNode(true) as HTMLElement;
          copy.querySelectorAll('.katex, code').forEach((n) => n.remove());
          return copy.textContent;
        })
        .join(' '),
    );
    expect(plain).not.toContain('[deep-sort]');
    expect(plain).not.toContain('[hota]');
    await page.screenshot({
      path: `/tmp/aiwiki-010r-object-tracking-${locale}-opening-desktop.png`,
    });
    await page
      .getByRole('radio', {
        name:
          locale === 'zh'
            ? '检测可以完全正确，身份对应仍然错误。'
            : 'Detection can be perfect while identity correspondence is wrong.',
        exact: true,
      })
      .check();
    await page
      .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
      .click();
    await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
    const pre = page.locator('.article-prose pre[data-language="python"]');
    const code = await pre.locator('code').textContent();
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true,
        value: {
          writeText: async (value: string) => {
            (window as Window & { __copiedCode?: string }).__copiedCode = value;
          },
        },
      });
    });
    await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
    expect(
      await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
    ).toBe(code);
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/object-tracking/$`),
    );
    await page.goto(`/${locale}/wiki/object-tracking/`);
    for (const width of [390, 768, 1536]) {
      await page.setViewportSize({ width, height: 1024 });
      await page.evaluate(() => window.scrollTo(0, 0));
      if (width === 390)
        await page.screenshot({
          path: `/tmp/aiwiki-010r-object-tracking-${locale}-opening-mobile.png`,
        });
      for (const equation of await page.locator('.article-prose .katex-display').all()) {
        await equation.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      for (const table of await page.locator('.article-prose table').all()) {
        await table.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
      }
      await pre.scrollIntoViewIfNeeded();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
      const figure = page.locator('.article-prose figure:not([data-anim]) img');
      await figure.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          figure.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
        )
        .toBe(true);
      await expect
        .poll(() => figure.evaluate((img: HTMLImageElement) => img.currentSrc))
        .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
      const clippedText = await figure.evaluate(async (img: HTMLImageElement) => {
        const source = await (await fetch(img.currentSrc)).text();
        const parsed = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
        const svg = document.importNode(parsed, true) as unknown as SVGSVGElement;
        svg.style.position = 'absolute';
        svg.style.left = '-10000px';
        svg.style.visibility = 'hidden';
        document.body.append(svg);
        try {
          const width = svg.viewBox.baseVal.width;
          const text = [...svg.querySelectorAll('text')];
          const clipped: string[] = [];
          // System fonts vary across macOS and Linux CI. Keep the same bounds
          // under common fallbacks; shorter headings must solve the overflow.
          for (const font of ['', 'sans-serif', 'serif', 'monospace']) {
            text.forEach((node) => {
              node.style.fontFamily = font;
            });
            await document.fonts.ready;
            for (const node of text) {
              const box = node.getBBox();
              if (box.x < 0 || box.x + box.width > width) {
                clipped.push(`${font || 'default'}: ${node.textContent}`);
              }
            }
          }
          return clipped;
        } finally {
          svg.remove();
        }
      });
      expect(clippedText).toEqual([]);
      if (width !== 768) {
        const wholeFigure = page.locator('.article-prose figure:not([data-anim])');
        if (width === 390) {
          const height = await wholeFigure.evaluate((node) =>
            Math.ceil(node.getBoundingClientRect().height),
          );
          await page.setViewportSize({ width, height: height + 180 });
          await wholeFigure.evaluate((node) =>
            window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
          );
        }
        await wholeFigure.screenshot({
          path: `/tmp/aiwiki-010r-object-tracking-${locale}-figure-${width}.png`,
        });
        await page.setViewportSize({ width, height: 1024 });
      }
      if (locale === 'zh' && width === 390) {
        await page.locator('.article-prose .katex-display').nth(5).scrollIntoViewIfNeeded();
        await page.screenshot({ path: '/tmp/aiwiki-010r-object-tracking-zh-loss-mobile.png' });
      }
    }
    for (const [id, date, precision] of [
      ['tracking-kcf-first-2014', '2014-04-30', 'day'],
      ['tracking-sort-first-2016', '2016-02-02', 'day'],
      ['tracking-siamfc-first-2016', '2016-06-30', 'day'],
      ['tracking-identity-first-2016', '2016-09-06', 'day'],
      ['tracking-deep-sort-first-2017', '2017-03-21', 'day'],
      ['tracking-hota-first-2020', '2020-09-16', 'day'],
      ['tracking-bytetrack-first-2021', '2021-10-13', 'day'],
    ]) {
      await page.goto(`/${locale}/history/#${id}`);
      await expect(page.locator(`#${id} [data-date-precision="${precision}"]`)).toContainText(date);
    }
    await page.goto(`/${locale}/`);
    await page
      .getByRole('button', {
        name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
        exact: true,
      })
      .click();
    await page
      .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
      .fill('HOTA');
    await page.locator(`.search-results a[href="/${locale}/wiki/object-tracking/"]`).click();
    await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/object-tracking/$`));
  }
  expect(errors).toEqual([]);
});

const depthStereoCases = [
  {
    slug: 'depth-estimation',
    titlePattern: 'Depth estimation|深度估计',
    answer: {
      en: 'Relative structure is correct in this example; unaided metric scale is not.',
      zh: '本例相对结构正确，但没有独立恢复米制尺度。',
    },
    search: 'MiDaS',
    number: '0.3554711005377543',
    events: [
      {
        id: 'depth-eigen-first-2014',
        label: '2014-06-09',
        precision: 'day',
      },
      {
        id: 'depth-mono-first-2018',
        label: '2018-06-04',
        precision: 'day',
      },
      {
        id: 'depth-midas-first-2019',
        label: '2019-07-02',
        precision: 'day',
      },
      {
        id: 'depth-v2-first-2024',
        label: '2024-06-13',
        precision: 'day',
      },
      {
        id: 'depth-da3-first-2025',
        label: '2025-11-13',
        precision: 'day',
      },
    ],
  },
  {
    slug: 'stereo-vision',
    titlePattern: 'Stereo vision|立体视觉',
    answer: {
      en: 'It averages equal endpoint weights; the mean need not be a supported match.',
      zh: '它平均了两端相等的权重，均值未必是有支持的匹配。',
    },
    search: 'SGM',
    number: '0.009377630401554395',
    events: [
      {
        id: 'stereo-taxonomy-report-2001',
        label: '2001-11',
        precision: 'month',
      },
      {
        id: 'stereo-sgm-paper-2005',
        label: '2005',
        precision: 'year',
      },
      {
        id: 'stereo-gcnet-first-2017',
        label: '2017-03-13',
        precision: 'day',
      },
      {
        id: 'stereo-foundation-first-2025',
        label: '2025-01-17',
        precision: 'day',
      },
    ],
  },
] as const;

for (const topic of depthStereoCases) {
  test(`batch-ten ${topic.slug} preserves geometry gradients and evaluation`, async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (error) => errors.push(error.message));
    page.on('console', (message) => {
      if (['error', 'warning'].includes(message.type())) errors.push(message.text());
    });
    for (const locale of ['zh', 'en'] as const) {
      await page.setViewportSize({ width: 1536, height: 1024 });
      expect((await page.goto(`/${locale}/wiki/${topic.slug}/`))?.status()).toBe(200);
      await expect(page).toHaveTitle(new RegExp(topic.titlePattern));
      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(12);
      await expect(page.locator('.article-prose')).toContainText(topic.number);
      await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
      await expect(
        page.locator('.article-prose a[href*="docs.opencv.org/4.12.0/"]'),
      ).not.toHaveCount(0);
      const visibleProse = await page
        .locator('.article-prose p, .article-prose li')
        .evaluateAll((nodes) =>
          nodes
            .map((node) => {
              const copy = node.cloneNode(true) as HTMLElement;
              copy.querySelectorAll('pre, code, .katex').forEach((child) => child.remove());
              return copy.textContent;
            })
            .join(' '),
        );
      expect(visibleProse).not.toContain('**');
      await page.screenshot({
        path: `/tmp/aiwiki-010s-${topic.slug}-${locale}-opening-desktop.png`,
      });
      await page.getByRole('radio', { name: topic.answer[locale], exact: true }).check();
      await page
        .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
        .click();
      await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
      const pre = page.locator('.article-prose pre[data-language="python"]');
      const expectedCode = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (value: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = value;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(expectedCode);
      await page.locator('[data-language-switch]').click();
      await expect(page).toHaveURL(
        new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/${topic.slug}/$`),
      );
      await page.goto(`/${locale}/wiki/${topic.slug}/`);
      for (const width of [390, 768, 1536]) {
        await page.setViewportSize({ width, height: 1024 });
        await page.evaluate(() => window.scrollTo(0, 0));
        if (width === 390)
          await page.screenshot({
            path: `/tmp/aiwiki-010s-${topic.slug}-${locale}-opening-mobile.png`,
          });
        for (const equation of await page.locator('.article-prose .katex-display').all()) {
          await equation.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        for (const table of await page.locator('.article-prose table').all()) {
          await table.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        await pre.scrollIntoViewIfNeeded();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
          true,
        );
        const picture = page.locator('.article-prose figure:not([data-anim]) img');
        await picture.scrollIntoViewIfNeeded();
        await expect
          .poll(() =>
            picture.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0),
          )
          .toBe(true);
        await expect
          .poll(() => picture.evaluate((img: HTMLImageElement) => img.currentSrc))
          .toContain(`/${locale}${width === 390 ? '-mobile' : ''}.svg`);
        const clipped = await picture.evaluate(async (img: HTMLImageElement) => {
          const source = await (await fetch(img.currentSrc)).text();
          const parsed = new DOMParser().parseFromString(source, 'image/svg+xml').documentElement;
          const svg = document.importNode(parsed, true) as unknown as SVGSVGElement;
          svg.style.position = 'absolute';
          svg.style.left = '-10000px';
          svg.style.visibility = 'hidden';
          document.body.append(svg);
          try {
            const nodes = [...svg.querySelectorAll('text')];
            const clipped: string[] = [];
            for (const font of ['', 'sans-serif', 'serif', 'monospace']) {
              nodes.forEach((node) => {
                node.style.fontFamily = font;
              });
              await document.fonts.ready;
              for (const node of nodes) {
                const b = node.getBBox();
                const box = svg.viewBox.baseVal;
                if (b.x < 0 || b.y < 0 || b.x + b.width > box.width || b.y + b.height > box.height)
                  clipped.push(`${font || 'default'}: ${node.textContent}`);
              }
            }
            return clipped;
          } finally {
            svg.remove();
          }
        });
        expect(clipped).toEqual([]);
        if (width !== 768) {
          const figure = page.locator('.article-prose figure:not([data-anim])');
          if (width === 390) {
            const height = await figure.evaluate((node) =>
              Math.ceil(node.getBoundingClientRect().height),
            );
            await page.setViewportSize({ width, height: height + 180 });
            await figure.evaluate((node) =>
              window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
            );
          }
          await figure.screenshot({
            path: `/tmp/aiwiki-010s-${topic.slug}-${locale}-figure-${width}.png`,
          });
          await page.setViewportSize({ width, height: 1024 });
        }
        if (locale === 'zh' && width === 390) {
          await page.locator('.article-prose .katex-display').nth(7).scrollIntoViewIfNeeded();
          await page.screenshot({ path: `/tmp/aiwiki-010s-${topic.slug}-formula-mobile.png` });
        }
      }
      for (const event of topic.events) {
        await page.goto(`/${locale}/history/#${event.id}`);
        await expect(
          page.locator(`#${event.id} [data-date-precision="${event.precision}"]`),
        ).toContainText(event.label);
      }
      await page.goto(`/${locale}/`);
      await page
        .getByRole('button', {
          name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
          exact: true,
        })
        .click();
      await page
        .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
        .fill(topic.search);
      await page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`).click();
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
    }
    expect(errors).toEqual([]);
  });
}

for (const topic of [
  {
    slug: 'structure-from-motion',
    formulas: 15,
    query: 'SfM',
    number: '0.12029369231959552',
    title: {
      zh: '运动恢复结构：重建出的世界有多大？',
      en: 'Structure from motion: a reconstruction needs a scale explanation',
    },
    answer: {
      zh: '没有：单位基线只是选择规范，物理尺度需要外部证据。',
      en: 'No: the unit baseline selects a gauge; physical scale needs external evidence.',
    },
    source: 'hartley.pdf',
    events: [] as { id: string; date: string }[],
  },
  {
    slug: 'point-clouds',
    formulas: 14,
    query: 'DGCNN',
    number: '0.9140625',
    title: {
      zh: '点云学习：点动了，哪些预测应该跟着变？',
      en: 'Point-cloud learning: what should change when the points move?',
    },
    answer: {
      zh: '不能：复制原始点可能改变全部归一化坐标。',
      en: 'No: duplicating the raw point can change every normalized coordinate.',
    },
    source: 'Qi_PointNet_Deep_Learning',
    events: [
      { id: 'pointnet-first-submission', date: '2016-12-02' },
      { id: 'pointnet2-first-submission', date: '2017-06-07' },
      { id: 'dgcnn-first-submission', date: '2018-01-24' },
    ],
  },
]) {
  test(`SfM-point publication: ${topic.slug} preserves bilingual reading, computations and history`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on('pageerror', (error) => errors.push(error.message));
    for (const locale of ['zh', 'en'] as const) {
      await page.setViewportSize({ width: 1536, height: 1024 });
      expect((await page.goto(`/${locale}/wiki/${topic.slug}/`))?.status()).toBe(200);
      await expect(page.locator('h1')).toHaveText(topic.title[locale]);
      await expect(page).toHaveTitle(
        new RegExp(
          topic.slug === 'point-clouds'
            ? '点云学习|Point-cloud learning'
            : '运动恢复结构|Structure from motion',
        ),
      );
      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(topic.formulas);
      await expect(page.locator('.article-prose')).toContainText(topic.number);
      await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
      await expect(page.locator(`.article-prose a[href*="${topic.source}"]`)).not.toHaveCount(0);
      const text = await page.locator('.article-prose p, .article-prose li').evaluateAll((nodes) =>
        nodes
          .map((node) => {
            const copy = node.cloneNode(true) as HTMLElement;
            copy.querySelectorAll('pre, code, .katex').forEach((child) => child.remove());
            return copy.textContent;
          })
          .join(' '),
      );
      expect(text).not.toContain('**');
      await page.screenshot({
        path: `/tmp/aiwiki-010t-${topic.slug}-${locale}-article-desktop.png`,
      });
      await page.getByRole('radio', { name: topic.answer[locale], exact: true }).check();
      await page
        .getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true })
        .click();
      await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
      const pre = page.locator('.article-prose pre[data-language="python"]');
      const code = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {
            writeText: async (value: string) => {
              (window as Window & { __copiedCode?: string }).__copiedCode = value;
            },
          },
        });
      });
      await pre
        .getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true })
        .click();
      expect(
        await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode),
      ).toBe(code);
      await page.locator('[data-language-switch]').click();
      await expect(page).toHaveURL(
        new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/${topic.slug}/$`),
      );
      await page.goto(`/${locale}/wiki/${topic.slug}/`);
      for (const width of [390, 768, 1536]) {
        await page.setViewportSize({ width, height: 1024 });
        await page.evaluate(() => window.scrollTo(0, 0));
        if (width === 390)
          await page.screenshot({
            path: `/tmp/aiwiki-010t-${topic.slug}-${locale}-article-mobile.png`,
          });
        for (const element of await page
          .locator('.article-prose .katex-display, .article-prose table, .article-prose pre')
          .all()) {
          await element.scrollIntoViewIfNeeded();
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          ).toBe(true);
        }
        const img = page.locator('.article-prose figure:not([data-anim]) img');
        await img.scrollIntoViewIfNeeded();
        const figureWidth = await page
          .locator('.article-prose figure:not([data-anim])')
          .evaluate((node) => node.getBoundingClientRect().width);
        const proseWidth = await page
          .locator('.article-prose')
          .evaluate((node) => node.getBoundingClientRect().width);
        expect(figureWidth).toBeGreaterThanOrEqual(proseWidth - 1);
        await expect
          .poll(() =>
            img.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth > 0),
          )
          .toBe(true);
        await expect
          .poll(() => img.evaluate((node: HTMLImageElement) => new URL(node.currentSrc).pathname))
          .toBe(`/examples/vision/${topic.slug}/${locale}${width === 390 ? '-mobile' : ''}.svg`);
        const clipped = await img.evaluate(async (node: HTMLImageElement) => {
          const raw = await (await fetch(node.currentSrc)).text();
          const parsed = new DOMParser().parseFromString(raw, 'image/svg+xml').documentElement;
          const svg = document.importNode(parsed, true) as unknown as SVGSVGElement;
          svg.style.position = 'absolute';
          svg.style.left = '-10000px';
          svg.style.visibility = 'hidden';
          document.body.append(svg);
          const result: string[] = [];
          try {
            const texts = [...svg.querySelectorAll('text')];
            for (const font of ['Arial', 'sans-serif', 'serif', 'monospace']) {
              texts.forEach((text) => {
                text.style.fontFamily = font;
              });
              await document.fonts.ready;
              for (const text of texts) {
                const box = text.getBBox();
                const view = svg.viewBox.baseVal;
                if (
                  box.x < 0 ||
                  box.y < 0 ||
                  box.x + box.width > view.width ||
                  box.y + box.height > view.height
                )
                  result.push(`${font}: ${text.textContent}`);
              }
            }
          } finally {
            svg.remove();
          }
          return result;
        });
        expect(clipped).toEqual([]);
        if (width !== 768) {
          const figure = page.locator('.article-prose figure:not([data-anim])');
          if (width === 390) {
            const height = await figure.evaluate((node) =>
              Math.ceil(node.getBoundingClientRect().height),
            );
            await page.setViewportSize({ width, height: height + 180 });
            await figure.evaluate((node) =>
              window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90),
            );
          }
          await figure.screenshot({
            path: `/tmp/aiwiki-010t-${topic.slug}-${locale}-article-figure-${width}.png`,
          });
          await page.setViewportSize({ width, height: 1024 });
        }
        if (width === 390) {
          // Confirm actual horizontal scroll where a displayed formula needs it.
          const scrolling = await page
            .locator('.article-prose .katex-display')
            .evaluateAll((nodes) =>
              nodes
                .map((node) => {
                  const element = node as HTMLElement;
                  const overflow = element.scrollWidth > element.clientWidth + 1;
                  if (!overflow) return null;
                  element.scrollLeft = 30;
                  return {
                    overflowX: getComputedStyle(element).overflowX,
                    moved: element.scrollLeft > 0,
                  };
                })
                .filter(Boolean),
            );
          expect(scrolling.length).toBeGreaterThan(0);
          for (const value of scrolling) {
            expect(value?.overflowX).toBe('auto');
            expect(value?.moved).toBe(true);
          }
        }
      }
      for (const event of topic.events) {
        const record = timeline.find((row) => row.id === event.id)!;
        expect(record.date).toBe(event.date);
        expect(record.precision).toBe('day');
        await page.goto(`/${locale}/history/#${event.id}`);
        await expect(page.locator(`#${event.id} [data-date-precision="day"]`)).toContainText(
          event.date,
        );
      }
      await page.goto(`/${locale}/`);
      await page
        .getByRole('button', {
          name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia',
          exact: true,
        })
        .click();
      await page
        .getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true })
        .fill(topic.query);
      await page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`).click();
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
    }
    expect(errors).toEqual([]);
  });
}

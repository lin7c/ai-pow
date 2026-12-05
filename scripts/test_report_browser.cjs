// Development-only browser checks for the AI-PoW v2 minimalist portfolio UI.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

(async () => {
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {}),
  });
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 960}, reducedMotion: 'reduce'});
    const errors = [], requests = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('request', request => {
      if (/^https?:/.test(request.url())) requests.push(request.url());
    });

    const folder = path.resolve(process.argv[2] || 'docs/demo');
    const htmlPath = path.join(folder, 'index.html');
    assert.ok(fs.existsSync(htmlPath), 'demo index.html exists');

    await page.goto(pathToFileURL(htmlPath).href);
    await page.locator('.token-figure').waitFor();

    // 1. Hero tokens & maintenance visible above the fold
    const tokText = await page.locator('.token-figure').textContent();
    assert.equal(tokText.trim(), '1.42B', 'hero displays formatted total tokens');
    const maintText = await page.locator('.maint-figure').textContent();
    assert.ok(maintText.includes('418'), 'hero displays maintenance duration');

    // 2. Hover opens Donut pie popover & supports Model <-> Repo toggle
    const pop = page.locator('#pie-popover');
    assert.equal(await page.locator('#token-trigger-wrap.open').count(), 0, 'pie starts closed');
    await page.locator('#token-trigger').hover();
    await page.locator('#token-trigger-wrap.open').waitFor();
    assert.equal(await pop.locator('svg .donut-slice').count(), 4, '4 model source slices');
    assert.ok((await pop.textContent()).includes('Claude Opus 4.6'), 'default pie shows model sources');
    if (process.env.SCREENSHOT_HOVER) {
      await page.screenshot({path: process.env.SCREENSHOT_HOVER, fullPage: true});
    }

    // Switch pie tab to By Agent, then By Repo
    await pop.locator('[data-pie-mode="agent"]').click();
    assert.ok((await pop.textContent()).includes('Claude Code'), 'agent tab shows agent shares');
    assert.ok((await pop.textContent()).includes('Laintas CLI'), 'agent tab shows Laintas CLI');
    await pop.locator('[data-pie-mode="repo"]').click();
    assert.ok((await pop.textContent()).includes('Helpwo'), 'repo tab shows repo shares');
    // Dismiss via Escape
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('#token-trigger-wrap.open').count(), 0, 'Escape dismisses pie');

    // 3. Repo table: code volume, 3-segment effectiveness bar, inline drawer expand
    assert.equal(await page.locator('.repo-row').count(), 4, '4 repos listed under Laintas');
    await page.locator('.repo-row').first().click();
    assert.equal(await page.locator('.repo-drawer.open').count(), 1, 'inline drawer expands');
    assert.ok((await page.locator('.repo-drawer.open').textContent()).includes('Feature expansion'), 'drawer shows English breakdown');
    if (process.env.SCREENSHOT_DEFAULT) {
      await page.screenshot({path: process.env.SCREENSHOT_DEFAULT, fullPage: true});
    }

    // 4. Multi-project switcher works
    await page.locator('#project-select').selectOption('research-lab');
    assert.equal(await page.locator('.repo-row').count(), 2, 'switching project updates repo list');
    assert.equal((await page.locator('.token-figure').textContent()).trim(), '96.42M');
    await page.locator('#project-select').selectOption('laintas');

    // 5. Responsive overflow check across viewports
    for (const width of [375, 720, 1024, 1440]) {
      await page.setViewportSize({width, height: 900});
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
      assert.equal(overflow, false, `no horizontal overflow at ${width}px`);
      if (width === 375 && process.env.SCREENSHOT_MOBILE) {
        await page.screenshot({path: process.env.SCREENSHOT_MOBILE, fullPage: true});
      }
    }

    assert.deepEqual(errors, [], 'zero runtime page errors');
    assert.deepEqual(requests, [], 'zero external network requests');
    console.log('Browser checks passed: hero tokens, hover pie (model+repo), maintenance, repo effectiveness, multi-project switch, responsive, offline.');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});

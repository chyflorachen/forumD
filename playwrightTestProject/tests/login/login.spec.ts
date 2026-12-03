import { test, expect, Browser } from '@playwright/test';
import { LoginPage } from '../pages/login.page';
import { RegisterPage } from '../pages/register.page';
import { URLS, KNOWN_USER, wrongPassword, randomUsername, randomPhone, validPassword, step } from '../utils/test-data';

/**
 * 使用管理员账号在后台管理页面解锁被禁密的账号。
 * 后台地址：http://172.20.32.195:4000/admins/users
 * 管理员账号：innov / 12345678
 * 解锁步骤：检索到目标用户 -> 点击"更多" -> 点击"恢复禁密账号"
 */
async function adminResetLoginTimes(browser: Browser, username: string): Promise<void> {
  const ctx = await browser.newContext();
  const ap = await ctx.newPage();
  await ap.goto('http://172.20.32.195:4000/admins/users', { waitUntil: 'domcontentloaded' });
  await ap.waitForTimeout(1200);
  await ap.locator('input[placeholder="请输入邮箱/用户名"]').fill('innov');
  await ap.locator('input[placeholder="请输入登录密码"]').fill('12345678');
  await ap.locator('button.login_register_cofBut').click();
  await ap.waitForTimeout(2500);
  await ap.goto('http://172.20.32.195:4000/admins/users', { waitUntil: 'domcontentloaded' });
  await ap.waitForTimeout(1500);
  await ap.locator('input[placeholder="ID/姓名/邮箱/手机号检索"]').fill(username);
  await ap.waitForTimeout(1200);
  const row = ap.locator('tr', { hasText: username }).first();
  await row.locator('a.dropdown-toggle', { hasText: '更多' }).click();
  await ap.waitForTimeout(800);
  await row.locator('a.reset-login-times-action').first().click({ force: true });
  await ap.waitForTimeout(1500);
  await ctx.close();
}

test.describe('登录功能', () => {
  test('L-01 使用正确账号密码成功登录', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}，显示"欢迎登录软件工厂"`, async () => {
      await loginPage.goto();
    });
    await step('填写账号与密码并点击登录', `账号"${KNOWN_USER.username}"密码登录后应出现"工作台"入口`, async () => {
      await loginPage.login(KNOWN_USER.username, KNOWN_USER.password);
      await expect(loginPage.workbenchLink()).toBeVisible();
    });
  });

  test('L-02 登录成功后正确跳转并展示用户信息', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('登录并校验跳转与用户信息', '登录后工作台应可见，并存在用户中心入口链接', async () => {
      await loginPage.login(KNOWN_USER.username, KNOWN_USER.password);
      await expect(loginPage.workbenchLink()).toBeVisible();
      await expect(page.locator('a[href*="/center/"]').first()).toBeVisible();
    });
  });

  test('L-03 空账号空密码提交', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('不输入内容直接点击"登 录"', '账号框与密码框应标记 invalid，并分别提示"请输入账号""请输入密码"，且不跳转', async () => {
      await loginPage.submit();
      await expect(loginPage.accountInput).toHaveAttribute('aria-invalid', 'true');
      await expect(loginPage.accountRequiredError()).toBeVisible();
      await expect(loginPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(loginPage.passwordRequiredError()).toBeVisible();
      await expect(page).toHaveURL(URLS.login);
    });
  });

  test('L-04 仅输入账号未输入密码', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('仅填账号、密码留空并提交', '密码框应标记 invalid 并提示"请输入密码"，且停留在登录页', async () => {
      await loginPage.accountInput.fill(KNOWN_USER.username);
      await loginPage.submit();
      await expect(loginPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(loginPage.passwordRequiredError()).toBeVisible();
      await expect(page).toHaveURL(URLS.login);
    });
  });

  test('L-05 仅输入密码未输入账号', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('仅填密码、账号留空并提交', '账号框应标记 invalid 并提示"请输入账号"', async () => {
      await loginPage.passwordInput.fill(KNOWN_USER.password);
      await loginPage.submit();
      await expect(loginPage.accountInput).toHaveAttribute('aria-invalid', 'true');
      await expect(loginPage.accountRequiredError()).toBeVisible();
    });
  });

  test('L-06 账号存在但密码错误', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('输入已存在账号与错误密码并提交', '应提示"输错密码"及"剩余机会"信息，且不跳转', async () => {
      const responsePromise = page.waitForResponse(
        (res) => res.url().includes('/accounts/login.json') && res.request().method() === 'POST',
      );
      await loginPage.login(KNOWN_USER.username, wrongPassword());
      const response = await responsePromise;
      const body = await response.json();
      expect(String(body.status)).toBe('-2');
      expect(String(body.message)).toMatch(/输错密码/);
      expect(String(body.message)).toMatch(/还剩余\d+次机会/);
      await expect(loginPage.wrongPasswordToast()).toBeVisible();
    });
  });

  test('L-07 账号不存在', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('输入不存在的账号与任意密码并提交', '应出现账号相关错误提示（当前环境为"接口方法异常"）', async () => {
      await loginPage.login('nonexistuser999', 'whatever1');
      await expect(loginPage.nonexistToast()).toBeVisible();
    });
  });

  test('L-08 密码错误次数达到上限被锁定，并可通过管理员后台解锁', async ({ browser }) => {
    // 使用一次性专用账号，避免污染共享账号（如 floraachy）
    const username = randomUsername();
    const phone = randomPhone();
    const password = validPassword();

    await step('注册一个一次性专用账号', '注册成功后应跳转到组织管理页', async () => {
      const regCtx = await browser.newContext();
      const regPage = await regCtx.newPage();
      const registerPage = new RegisterPage(regPage);
      await registerPage.goto();
      await registerPage.register({ username, phone, password });
      await expect(regPage).toHaveURL(new RegExp(`/center/${username}/zzgl`));
      await regCtx.close();
    });

    await step('连续输错密码 5 次触发账号锁定', '达到错误次数上限后，应提示账号被锁定', async () => {
      const loginCtx = await browser.newContext();
      const page = await loginCtx.newPage();
      const loginPage = new LoginPage(page);
      await loginPage.goto();
      let locked = false;
      for (let i = 0; i < 5; i += 1) {
        await loginPage.fillCredentials(username, wrongPassword());
        await loginPage.submit();
        await page.waitForTimeout(600);
        if (await page.getByText(/账号已被锁定|登录密码出错已达上限/).count()) {
          locked = true;
          break;
        }
      }
      expect(locked).toBe(true);
      await expect(page.getByText(/账号已被锁定|登录密码出错已达上限/)).toBeVisible();
      await loginCtx.close();
    });

    await step('用管理员账号在后台恢复该账号', '应在后台找到该账号并点击"恢复禁密账号"解锁', async () => {
      await adminResetLoginTimes(browser, username);
    });

    await step('解锁后使用正确密码登录', '解锁后应用正确密码成功登录并进入工作台', async () => {
      const verifyCtx = await browser.newContext();
      const vp = await verifyCtx.newPage();
      const vLogin = new LoginPage(vp);
      await vLogin.login(username, password);
      await expect(vLogin.workbenchLink()).toBeVisible();
      await verifyCtx.close();
    });
  });

  test('L-09 密码可见性切换', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('点击密码框的"眼睛"图标', '密码应从密文切换为明文，且输入内容不丢失', async () => {
      await loginPage.passwordInput.fill('Secret123');
      await expect(loginPage.passwordInput).toHaveAttribute('type', 'password');
      await page.getByRole('img', { name: 'eye-invisible' }).click();
      await expect(loginPage.passwordInput).toHaveAttribute('type', 'text');
      await expect(loginPage.passwordInput).toHaveValue('Secret123');
    });
  });

  test('L-10 账号/密码首尾空格处理', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('输入带首尾空格的账号并登录', '若系统对输入做 trim，则带空格账号仍能成功登录', async () => {
      await loginPage.login(` ${KNOWN_USER.username} `, KNOWN_USER.password);
      await expect(loginPage.workbenchLink()).toBeVisible();
    });
  });

  test('L-11 账号/密码超长输入', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('输入 1000 位超长账号与密码并提交', '页面不应崩溃，且不发生 500，停留在登录页', async () => {
      const long = 'a'.repeat(1000);
      await loginPage.accountInput.fill(long);
      await loginPage.passwordInput.fill(long);
      await loginPage.submit();
      await expect(page).toHaveURL(URLS.login);
    });
  });

  test('L-12 使用手机号/邮箱作为登录账号', async ({ browser }) => {
    // 系统支持用已注册的手机号/邮箱作为登录账号。

    await step('注册一个手机号用户并用手机号登录', '用已注册手机号+密码应能登录成功，出现"工作台"', async () => {
      const phoneUsername = randomUsername();
      const phone = randomPhone();
      const password = validPassword();

      const phoneReg = await browser.newContext();
      const pRegPage = await phoneReg.newPage();
      const pReg = new RegisterPage(pRegPage);
      await pReg.goto();
      await pReg.register({ username: phoneUsername, phone, password });
      await expect(pRegPage).toHaveURL(new RegExp(`/center/${phoneUsername}/zzgl`));
      await phoneReg.close();

      const phoneCtx = await browser.newContext();
      const phonePage = await phoneCtx.newPage();
      const phoneLogin = new LoginPage(phonePage);
      await phoneLogin.login(phone, password);
      await expect(phoneLogin.workbenchLink()).toBeVisible();
      await phoneCtx.close();
    });

    await step('注册一个邮箱用户并用邮箱登录', '用已注册邮箱+密码应能登录成功，出现"工作台"', async () => {
      const emailUsername = randomUsername();
      const email = `login_email_${Date.now().toString(36)}@example.com`;
      const password = validPassword();

      const emailReg = await browser.newContext();
      const eRegPage = await emailReg.newPage();
      const eReg = new RegisterPage(eRegPage);
      await eReg.goto();
      await eReg.switchToEmailTab();
      await eReg.register({ username: emailUsername, email, password });
      await expect(eRegPage).toHaveURL(new RegExp(`/center/${emailUsername}/zzgl`));
      await emailReg.close();

      const emailCtx = await browser.newContext();
      const emailPage = await emailCtx.newPage();
      const emailLogin = new LoginPage(emailPage);
      await emailLogin.login(email, password);
      await expect(emailLogin.workbenchLink()).toBeVisible();
      await emailCtx.close();
    });
  });

  test.skip('L-13 下次自动登录保持登录态（需产品确认，默认跳过）', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面并查看"下次自动登录"复选框', '页面应显示"下次自动登录"复选框', async () => {
      await loginPage.goto();
      await expect(loginPage.rememberCheckbox).toBeVisible();
    });
  });

  test('L-14 登录页跳转注册页', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('点击"去注册"链接', '应跳转到注册页并显示"欢迎注册软件工厂"', async () => {
      await loginPage.registerLink.click();
      await expect(page).toHaveURL(URLS.register);
      await expect(page.getByText('欢迎注册软件工厂')).toBeVisible();
    });
  });

  test('L-15 登录页回车按键提交', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('填写账号密码后按回车', '回车应与点击登录一致，登录成功出现"工作台"', async () => {
      await loginPage.fillCredentials(KNOWN_USER.username, KNOWN_USER.password);
      await loginPage.passwordInput.press('Enter');
      await expect(loginPage.workbenchLink()).toBeVisible();
    });
  });

  test('L-16 空输入时不发送后端请求', async ({ page }) => {
    const loginPage = new LoginPage(page);
    await step('导航到登录页面', `页面地址应为 ${URLS.login}`, async () => {
      await loginPage.goto();
    });
    await step('空表单点击"登 录"并监听网络请求', '空输入应被前端拦截，不发出 login.json 请求', async () => {
      let loginRequests = 0;
      page.on('request', (req) => {
        if (req.url().includes('/accounts/login.json')) {
          loginRequests += 1;
        }
      });
      await loginPage.submit();
      await page.waitForTimeout(1500);
      expect(loginRequests).toBe(0);
      await expect(page).toHaveURL(URLS.login);
    });
  });
});

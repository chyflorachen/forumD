import { test, expect, Browser, Page } from '@playwright/test';
import { RegisterPage } from '../pages/register.page';
import { LoginPage } from '../pages/login.page';
import { URLS, randomUsername, randomPhone, validPassword, mismatchedPassword, step } from '../utils/test-data';

async function countRegisterPosts(page: Page): Promise<() => Promise<number>> {
  let count = 0;
  page.on('request', (req) => {
    if (req.method() === 'POST' && req.url().includes('register')) {
      count += 1;
    }
  });
  return async () => count;
}

async function registerSuccess(
  browser: Browser,
  username: string,
  phone: string,
): Promise<void> {
  const context = await browser.newContext();
  const page = await context.newPage();
  const registerPage = new RegisterPage(page);
  await registerPage.goto();
  await registerPage.register({ username, phone, password: validPassword() });
  await expect(page).toHaveURL(new RegExp(`/center/${username}/zzgl`));
  await context.close();
}

test.describe('手机号注册功能', () => {
  test('P-01 使用有效的用户名/手机号/密码成功注册并自动登录', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const username = randomUsername();
    const phone = randomPhone();
    await step(
      '填写有效用户名/手机号/密码并提交注册',
      `注册成功后应自动登录并跳转到 /center/${username}/zzgl，且页面显示新用户名`,
      async () => {
        await registerPage.goto();
        await registerPage.register({ username, phone, password: validPassword() });
        await expect(page).toHaveURL(new RegExp(`/center/${username}/zzgl`));
        await expect(page.getByText(username).first()).toBeVisible();
      },
    );
  });

  test('P-02 注册成功后可立即使用新账号登录', async ({ browser }) => {
    const username = randomUsername();
    const phone = randomPhone();
    await step('注册一个新账号并自动登录', '注册成功应跳转到组织管理页', async () => {
      const context = await browser.newContext();
      const page = await context.newPage();
      const registerPage = new RegisterPage(page);
      await registerPage.goto();
      await registerPage.register({ username, phone, password: validPassword() });
      await expect(page).toHaveURL(new RegExp(`/center/${username}/zzgl`));
      await context.close();
    });
    await step('用新注册账号重新登录', '新账号应已持久化，可正常登录并进入工作台', async () => {
      const loginContext = await browser.newContext();
      const loginPage = await loginContext.newPage();
      await loginPage.goto(URLS.login);
      const login = new LoginPage(loginPage);
      await login.login(username, validPassword());
      await expect(login.workbenchLink()).toBeVisible();
      await loginContext.close();
    });
  });

  test('P-03 空表单提交被前端拦截', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const getCount = await countRegisterPosts(page);
    await step('打开注册页并点击"注 册"（不填任何内容）', '各字段应标记 invalid，且不发注册请求，停留在注册页', async () => {
      await registerPage.goto();
      await registerPage.submitButton.click();
      await expect(registerPage.usernameInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.phoneInput()).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.confirmPasswordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(page).toHaveURL(URLS.register);
      expect(await getCount()).toBe(0);
    });
  });

  test('P-04 无效手机号格式被拒', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const getCount = await countRegisterPosts(page);
    await step('填写无效手机号(如 123)并提交注册', '手机号框应标记 invalid 并提示"请输入正确的手机号"，且不发请求', async () => {
      await registerPage.goto();
      await registerPage.register({
        username: randomUsername(),
        phone: '123',
        password: validPassword(),
      });
      await expect(registerPage.phoneInput()).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.phoneInvalidError()).toBeVisible();
      await expect(page).toHaveURL(URLS.register);
      expect(await getCount()).toBe(0);
    });
  });

  test('P-05 手机号边界长度校验', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('输入 10 位手机号', '应提示"请输入正确的手机号"', async () => {
      await registerPage.goto();
      await registerPage.phoneInput().fill('1380013800');
      await registerPage.phoneInput().blur();
      await expect(registerPage.phoneInvalidError()).toBeVisible();
    });
    await step('输入 12 位手机号', '应提示"请输入正确的手机号"', async () => {
      await registerPage.phoneInput().fill('138001380000');
      await registerPage.phoneInput().blur();
      await expect(registerPage.phoneInvalidError()).toBeVisible();
    });
    await step('输入 11 位合法手机号', '应通过校验，无错误提示', async () => {
      await registerPage.phoneInput().fill('13800138000');
      await registerPage.phoneInput().blur();
      await expect(registerPage.phoneInvalidError()).not.toBeVisible();
    });
  });

  test('P-06 已注册的手机号被拒', async ({ browser }) => {
    const phone = randomPhone();
    await step('先注册一个手机号用户', '该手机号将成为已注册手机号', async () => {
      await registerSuccess(browser, randomUsername(), phone);
    });
    await step('用已注册手机号再次注册', '应提示该手机号已被注册，且停留在注册页', async () => {
      const context = await browser.newContext();
      const page = await context.newPage();
      const registerPage = new RegisterPage(page);
      let validStatus: number | undefined;
      page.on('response', (res) => {
        if (res.url().includes('new_valid_email_and_phone.json')) {
          res.json().then((body) => {
            validStatus = body.status;
          });
        }
      });
      await registerPage.goto();
      await registerPage.register({ username: randomUsername(), phone, password: validPassword() });
      await page.waitForTimeout(1500);
      expect(validStatus).not.toBe(0);
      await expect(page).toHaveURL(URLS.register);
      await context.close();
    });
  });

  test('P-07 用户名格式校验', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('依次输入非法用户名(数字开头/含特殊字符/过短/过长)', '用户名框应标记 invalid 并提示格式错误', async () => {
      await registerPage.goto();
      for (const bad of ['1abc', 'a@bc', 'ab', 'a'.repeat(16)]) {
        await registerPage.usernameInput.fill(bad);
        await registerPage.usernameInput.blur();
        await expect(registerPage.usernameInput).toHaveAttribute('aria-invalid', 'true');
        await expect(registerPage.usernameFormatError()).toBeVisible();
      }
    });
  });

  test('P-08 用户名边界长度（4/15位）', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('输入恰好 4 位与 15 位的合法用户名', '均应通过校验，无 invalid 状态', async () => {
      await registerPage.goto();
      for (const ok of ['abcd', 'a'.repeat(15)]) {
        await registerPage.usernameInput.fill(ok);
        await registerPage.usernameInput.blur();
        await expect(registerPage.usernameInput).not.toHaveAttribute('aria-invalid', 'true');
      }
    });
  });

  test('P-09 已注册的用户名实时校验', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('输入已存在的用户名 floraachy', '用户名框下方应提示"登录名已被使用"', async () => {
      await registerPage.goto();
      await registerPage.usernameInput.fill('floraachy');
      await registerPage.usernameInput.blur();
      await expect(registerPage.usernameUsedError()).toBeVisible();
    });
  });

  test('P-10 密码长度边界（8/16位）', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const getCount = await countRegisterPosts(page);
    await step('输入 7 位与 17 位密码', '密码框应标记 invalid，且不发注册请求', async () => {
      await registerPage.goto();
      await registerPage.usernameInput.fill(randomUsername());
      for (const short of ['1234567', '12345678901234567']) {
        await registerPage.passwordInput.fill(short);
        await registerPage.confirmPasswordInput.fill(short);
        await registerPage.submitButton.click();
        await expect(registerPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      }
      expect(await getCount()).toBe(0);
    });
  });

  test('P-11 密码含空格被拒', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('输入含空格的密码并提交', '密码框应标记 invalid，且停留在注册页', async () => {
      await registerPage.goto();
      await registerPage.usernameInput.fill(randomUsername());
      await registerPage.passwordInput.fill('pass word123');
      await registerPage.confirmPasswordInput.fill('pass word123');
      await registerPage.submitButton.click();
      await expect(registerPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(page).toHaveURL(URLS.register);
    });
  });

  test('P-12 密码为纯数字/纯字母可注册成功（密码仅限制长度）', async ({ browser }) => {
    // 业务规则：密码仅限制 8-16 位、区分大小写、不能使用空格，不限制强度组合。
    await step('使用纯数字密码(12345678)注册', '纯数字密码应合法，注册成功跳到组织管理页', async () => {
      const numericUsername = randomUsername();
      const ctx1 = await browser.newContext();
      const page1 = await ctx1.newPage();
      const rp1 = new RegisterPage(page1);
      await rp1.goto();
      await rp1.register({
        username: numericUsername,
        phone: randomPhone(),
        password: '12345678',
      });
      await expect(page1).toHaveURL(new RegExp(`/center/${numericUsername}/zzgl`));
      await ctx1.close();
    });
    await step('使用纯字母密码(abcdefgh)注册', '纯字母密码应合法，注册成功跳到组织管理页', async () => {
      const letterUsername = randomUsername();
      const ctx2 = await browser.newContext();
      const page2 = await ctx2.newPage();
      const rp2 = new RegisterPage(page2);
      await rp2.goto();
      await rp2.register({
        username: letterUsername,
        phone: randomPhone(),
        password: 'abcdefgh',
      });
      await expect(page2).toHaveURL(new RegExp(`/center/${letterUsername}/zzgl`));
      await ctx2.close();
    });
  });

  test('P-13 确认密码与密码不一致', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const getCount = await countRegisterPosts(page);
    await step('密码与确认密码不一致并提交', '两个密码框应标记 invalid，提示"密码不一致，请重新输入"，且不发请求', async () => {
      await registerPage.goto();
      await registerPage.register({
        username: randomUsername(),
        phone: randomPhone(),
        password: validPassword(),
        confirmPassword: mismatchedPassword(),
      });
      await expect(registerPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.confirmPasswordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.mismatchError()).toBeVisible();
      await expect(page).toHaveURL(URLS.register);
      expect(await getCount()).toBe(0);
    });
  });

  test('P-14 注册页切换手机号/邮箱标签', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('打开注册页并切换到"邮箱注册"', '应显示邮箱输入框，手机号输入框隐藏', async () => {
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await expect(registerPage.emailInput()).toBeVisible();
      await expect(registerPage.phoneInput()).toHaveCount(0);
    });
    await step('切换回"手机号注册"', '应显示手机号输入框，邮箱输入框隐藏', async () => {
      await registerPage.switchToPhoneTab();
      await expect(registerPage.phoneInput()).toBeVisible();
      await expect(registerPage.emailInput()).toHaveCount(0);
    });
  });

  test('P-15 注册页跳转登录页', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('点击"已有账号，立即登录"链接', '应跳转到登录页 /login', async () => {
      await registerPage.goto();
      await registerPage.loginLink.click();
      await expect(page).toHaveURL(URLS.login);
    });
  });
});

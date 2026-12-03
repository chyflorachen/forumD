import { test, expect, Browser } from '@playwright/test';
import { RegisterPage } from '../pages/register.page';
import { LoginPage } from '../pages/login.page';
import { URLS, randomUsername, randomEmail, validPassword, mismatchedPassword, step } from '../utils/test-data';

test.describe('邮箱注册功能', () => {
  test('E-01 使用有效邮箱成功注册并自动登录', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const username = randomUsername();
    const email = randomEmail();
    await step(
      '切换到邮箱注册并填写有效用户名/邮箱/密码提交',
      `注册成功后应自动登录并跳转到 /center/${username}/zzgl，且显示新用户名`,
      async () => {
        await registerPage.goto();
        await registerPage.switchToEmailTab();
        await registerPage.register({ username, email, password: validPassword() });
        await expect(page).toHaveURL(new RegExp(`/center/${username}/zzgl`));
        await expect(page.getByText(username).first()).toBeVisible();
      },
    );
  });

  test('E-02 邮箱格式校验', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('依次输入非法邮箱并提交', '邮箱框应标记 invalid 并提示"请输入正确的邮箱地址"，且停留在注册页', async () => {
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.usernameInput.fill(randomUsername());
      await registerPage.passwordInput.fill(validPassword());
      await registerPage.confirmPasswordInput.fill(validPassword());
      for (const bad of ['invalid-email', 'a@', 'a@b', 'has space@a.com']) {
        await registerPage.emailInput().fill(bad);
        await registerPage.submitButton.click();
        await expect(registerPage.emailInput()).toHaveAttribute('aria-invalid', 'true');
        await expect(registerPage.emailInvalidError()).toBeVisible();
      }
      await expect(page).toHaveURL(URLS.register);
    });
  });

  test('E-03 邮箱大小写不敏感（注册与登录均视为同一邮箱）', async ({ browser }) => {
    const email = randomEmail(); // 全小写
    const upperEmail = email.toUpperCase();
    const password = validPassword();

    await step('注册一个小写邮箱的用户', '注册成功应跳转到组织管理页', async () => {
      const ctx0 = await browser.newContext();
      const page = await ctx0.newPage();
      const registerPage = new RegisterPage(page);
      const firstUsername = randomUsername();
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.register({ username: firstUsername, email, password });
      await expect(page).toHaveURL(new RegExp(`/center/${firstUsername}/zzgl`));
      await ctx0.close();
    });

    await step('用该邮箱的大写形式再次注册', '应判定邮箱已被占用，停留在注册页', async () => {
      let validStatus: number | undefined;
      const ctx1 = await browser.newContext();
      const page2 = await ctx1.newPage();
      const rp2 = new RegisterPage(page2);
      page2.on('response', (res) => {
        if (res.url().includes('new_valid_email_and_phone.json')) {
          res.json().then((body) => {
            validStatus = body.status;
          });
        }
      });
      await rp2.goto();
      await rp2.switchToEmailTab();
      await rp2.register({ username: randomUsername(), email: upperEmail, password });
      await page2.waitForTimeout(1500);
      expect(validStatus).not.toBe(0);
      await expect(page2).toHaveURL(URLS.register);
      await ctx1.close();
    });

    await step('用大写形式邮箱登录', '邮箱大小写不敏感，应能成功登录并进入工作台', async () => {
      const ctx2 = await browser.newContext();
      const page3 = await ctx2.newPage();
      const loginPage = new LoginPage(page3);
      await loginPage.login(upperEmail, password);
      await expect(loginPage.workbenchLink()).toBeVisible();
      await ctx2.close();
    });
  });

  test('E-04 已注册的邮箱被拒', async ({ browser }) => {
    const email = randomEmail();
    const firstUsername = randomUsername();
    await step('先注册一个邮箱用户', '该邮箱将成为已注册邮箱', async () => {
      const context = await browser.newContext();
      const page = await context.newPage();
      const registerPage = new RegisterPage(page);
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.register({
        username: firstUsername,
        email,
        password: validPassword(),
      });
      await expect(page).toHaveURL(new RegExp(`/center/${firstUsername}/zzgl`));
      await context.close();
    });
    await step('用已注册邮箱再次注册', '应判定邮箱已被占用，停留在注册页', async () => {
      let validStatus: number | undefined;
      const second = await browser.newContext();
      const page2 = await second.newPage();
      const rp2 = new RegisterPage(page2);
      page2.on('response', (res) => {
        if (res.url().includes('new_valid_email_and_phone.json')) {
          res.json().then((body) => {
            validStatus = body.status;
          });
        }
      });
      await rp2.goto();
      await rp2.switchToEmailTab();
      await rp2.register({ username: randomUsername(), email, password: validPassword() });
      await page2.waitForTimeout(1500);
      expect(validStatus).not.toBe(0);
      await expect(page2).toHaveURL(URLS.register);
      await second.close();
    });
  });

  test('E-05 邮箱可用性异步校验（当前环境注册即成功）', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    const email = randomEmail();
    await step('输入有效邮箱触发异步可用性校验', '可用性校验接口应返回 status 0（邮箱可用）', async () => {
      let validStatus: number | undefined;
      page.on('response', (res) => {
        if (res.url().includes('new_valid_email_and_phone.json')) {
          res.json().then((body) => {
            validStatus = body.status;
          });
        }
      });
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.usernameInput.fill(randomUsername());
      await registerPage.emailInput().fill(email);
      await registerPage.emailInput().blur();
      await page.waitForTimeout(1500);
      expect(validStatus).toBe(0);
    });
  });

  test('E-06 邮箱注册密码与确认密码一致性', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('密码与确认密码不一致并提交', '两个密码框应标记 invalid，提示"密码不一致，请重新输入"', async () => {
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.register({
        username: randomUsername(),
        email: randomEmail(),
        password: validPassword(),
        confirmPassword: mismatchedPassword(),
      });
      await expect(registerPage.passwordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.confirmPasswordInput).toHaveAttribute('aria-invalid', 'true');
      await expect(registerPage.mismatchError()).toBeVisible();
    });
  });

  test('E-07 邮箱注册用户名校验与已存在判断', async ({ page }) => {
    const registerPage = new RegisterPage(page);
    await step('输入非法用户名与已存在用户名', '应分别提示"用户名格式错误"与"登录名已被使用"', async () => {
      await registerPage.goto();
      await registerPage.switchToEmailTab();
      await registerPage.usernameInput.fill('1abc');
      await registerPage.usernameInput.blur();
      await expect(registerPage.usernameFormatError()).toBeVisible();

      await registerPage.usernameInput.fill('floraachy');
      await registerPage.usernameInput.blur();
      await expect(registerPage.usernameUsedError()).toBeVisible();
    });
  });
});

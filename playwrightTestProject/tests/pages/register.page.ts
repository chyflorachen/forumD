import { Page, Locator } from '@playwright/test';
import { URLS } from '../utils/test-data';

const USERNAME_PLACEHOLDER = '请输入4-15位用户名，以字母开头，只能使用字母和数字';
const PASSWORD_PLACEHOLDER = '请输入8-16位密码，区分大小写、不能使用空格';

export class RegisterPage {
  readonly page: Page;
  readonly phoneTab: Locator;
  readonly emailTab: Locator;
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly confirmPasswordInput: Locator;
  readonly submitButton: Locator;
  readonly loginLink: Locator;

  constructor(page: Page) {
    this.page = page;
    this.phoneTab = page.getByText('手机号注册', { exact: true });
    this.emailTab = page.getByText('邮箱注册', { exact: true });
    this.usernameInput = page.getByRole('textbox', { name: USERNAME_PLACEHOLDER });
    this.passwordInput = page.getByRole('textbox', { name: PASSWORD_PLACEHOLDER });
    this.confirmPasswordInput = page.getByRole('textbox', { name: '请确认密码' });
    this.submitButton = page.getByRole('button', { name: '注 册' });
    this.loginLink = page.getByRole('link', { name: '立即登录' });
  }

  async goto(): Promise<void> {
    await this.page.goto(URLS.register);
  }

  phoneInput(): Locator {
    return this.page.getByRole('textbox', { name: '请输入手机号' });
  }

  emailInput(): Locator {
    return this.page.getByRole('textbox', { name: '请输入邮箱' });
  }

  async switchToPhoneTab(): Promise<void> {
    await this.phoneTab.click();
  }

  async switchToEmailTab(): Promise<void> {
    await this.emailTab.click();
  }

  async register(fields: {
    username: string;
    phone?: string;
    email?: string;
    password: string;
    confirmPassword?: string;
  }): Promise<void> {
    await this.usernameInput.fill(fields.username);
    if (fields.phone !== undefined) {
      await this.phoneInput().fill(fields.phone);
    }
    if (fields.email !== undefined) {
      await this.emailInput().fill(fields.email);
    }
    await this.passwordInput.fill(fields.password);
    await this.confirmPasswordInput.fill(fields.confirmPassword ?? fields.password);
    await this.submitButton.click();
  }

  usernameUsedError(): Locator {
    return this.page.getByText('登录名已被使用', { exact: true });
  }

  usernameFormatError(): Locator {
    return this.page.getByText('用户名必须4-15位,以字母开头,只能使用字母和数字', { exact: true });
  }

  phoneInvalidError(): Locator {
    return this.page.getByText('请输入正确的手机号', { exact: true });
  }

  emailInvalidError(): Locator {
    return this.page.getByText('请输入正确的邮箱地址', { exact: true });
  }

  mismatchError(): Locator {
    return this.page.getByText('密码不一致，请重新输入', { exact: true }).first();
  }
}

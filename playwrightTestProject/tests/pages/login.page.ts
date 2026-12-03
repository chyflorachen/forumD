import { Page, Locator } from '@playwright/test';
import { URLS } from '../utils/test-data';

export class LoginPage {
  readonly page: Page;
  readonly accountInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly rememberCheckbox: Locator;
  readonly registerLink: Locator;

  constructor(page: Page) {
    this.page = page;
    this.accountInput = page.getByRole('textbox', { name: '请输入账号' });
    this.passwordInput = page.getByRole('textbox', { name: '请输入密码' });
    this.submitButton = page.getByRole('button', { name: '登 录' });
    this.rememberCheckbox = page.getByLabel('下次自动登录');
    this.registerLink = page.getByRole('link', { name: '去注册' });
  }

  async goto(): Promise<void> {
    await this.page.goto(URLS.login);
  }

  async fillCredentials(account: string, password: string): Promise<void> {
    await this.accountInput.fill(account);
    await this.passwordInput.fill(password);
  }

  async submit(): Promise<void> {
    await this.submitButton.click();
  }

  async login(account: string, password: string): Promise<void> {
    await this.goto();
    await this.fillCredentials(account, password);
    await this.submit();
  }

  accountRequiredError(): Locator {
    return this.page.getByText('请输入账号', { exact: true });
  }

  passwordRequiredError(): Locator {
    return this.page.getByText('请输入密码', { exact: true });
  }

  wrongPasswordToast(): Locator {
    return this.page.getByText(/你已经输错密码\d+次，还剩余\d+次机会/);
  }

  nonexistToast(): Locator {
    return this.page.getByText('接口方法异常', { exact: true });
  }

  workbenchLink(): Locator {
    return this.page.getByRole('link', { name: '工作台' });
  }
}

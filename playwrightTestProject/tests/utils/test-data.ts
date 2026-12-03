import { test } from '@playwright/test';

const BASE_URL = 'http://172.20.32.195:8000';

export const URLS = {
  login: `${BASE_URL}/login`,
  register: `${BASE_URL}/register`,
  center: (username: string) => `${BASE_URL}/center/${username}/zzgl`,
};

export const KNOWN_USER = {
  username: 'floraachy',
  password: '12345678',
};

let counter = 0;

function uniqueSuffix(): string {
  counter += 1;
  return `${Date.now()}_${counter}`;
}

export function randomUsername(): string {
  const base = Date.now().toString(36);
  const suffix = counter > 0 ? counter.toString(36) : '';
  return `u${base}${suffix}`;
}

export function randomPhone(): string {
  const suffix = String(Math.floor(1000 + Math.random() * 9000));
  return `139${suffix}000${Math.floor(Math.random() * 10)}`;
}

export function randomEmail(): string {
  return `auto_${uniqueSuffix()}@example.com`;
}

export function validPassword(): string {
  return 'Password123';
}

export function mismatchedPassword(): string {
  return 'Different123';
}

export function wrongPassword(): string {
  return 'wrongpassword';
}

/**
 * 将一次业务操作包装成 Playwright 标准步骤（test.step）。
 * - HTML 报告中会以"操作：预期"作为步骤名显示（中文），清晰易读。
 * 用法：await step('打开登录页', '页面显示欢迎语', async () => { ...操作与断言... });
 */
export async function step(
  operation: string,
  expected: string,
  body: () => Promise<void>,
): Promise<void> {
  await test.step(`${operation}：${expected}`, async () => {
    await body();
  });
}

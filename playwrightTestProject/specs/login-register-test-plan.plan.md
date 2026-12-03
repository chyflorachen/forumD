# 登录与注册功能测试计划

## Application Overview

对"软件工厂"平台（内网测试环境 http://172.20.32.195:8000）的"登录"与"注册"功能进行全面测试规划。覆盖登录（有效/无效输入、错误提示、密码错误次数限制、边界情况）以及两种注册方式（手机号注册、邮箱注册）的校验、已注册判断、注册成功跳转，以及公共/通用表单校验、UI 元素、前后端交互与错误提示场景。测试计划遵循项目现有 Playwright 惯例（tests/ 为 testDir，specs/ 存放测试计划文档）。

## Test Scenarios

### 1. 登录功能

**Seed:** `tests/seed.spec.ts`

#### 1.1. 使用正确账号密码成功登录

**File:** `tests/login/login-success.spec.ts`

**Steps:**
  1. 打开 http://172.20.32.195:8000/login
    - expect: 登录页加载，标题为"登录",显示"欢迎登录软件工厂"
  2. 在"请输入账号"输入框输入有效账号 floraachy
  3. 在"请输入密码"输入框输入正确密码 12345678
  4. 点击"登 录"按钮
    - expect: 登录成功,出现"工作台"链接

#### 1.2. 空账号空密码提交被前端拦截

**File:** `tests/login/login-empty.spec.ts`

**Steps:**
  1. 打开登录页且不输入任何内容
  2. 点击"登 录"按钮
    - expect: 账号框标记 invalid 并显示"请输入账号"
    - expect: 密码框标记 invalid 并显示"请输入密码"
    - expect: 页面停留在登录页

#### 1.3. 账号存在但密码错误提示剩余机会

**File:** `tests/login/login-wrong-password.spec.ts`

**Steps:**
  1. 输入已存在账号 floraachy 与错误密码
  2. 点击"登 录"按钮
    - expect: 提示"输错密码"与"剩余机会"次数信息
    - expect: 停留在登录页

#### 1.4. 账号不存在的处理

**File:** `tests/login/login-nonexist.spec.ts`

**Steps:**
  1. 输入不存在的账号与任意密码
  2. 点击"登 录"按钮
    - expect: 给出账号相关错误提示(当前环境返回"接口方法异常")

### 2. 手机号注册

**Seed:** `tests/seed.spec.ts`

#### 2.1. 有效信息注册成功并自动登录

**File:** `tests/register/register-phone-success.spec.ts`

**Steps:**
  1. 打开 /register 并确认处于"手机号注册"标签
  2. 输入有效用户名、未注册的有效手机号、有效密码与确认密码
  3. 点击"注 册"按钮
    - expect: 注册成功,自动登录,跳转至 /center/{username}/zzgl

#### 2.2. 无效手机号格式被拒

**File:** `tests/register/register-phone-invalid-format.spec.ts`

**Steps:**
  1. 输入有效用户名、无效手机号(如 123),其余字段有效一致
  2. 点击"注 册"按钮
    - expect: 手机号框标记 invalid,显示"请输入正确的手机号"

#### 2.3. 已注册用户名实时校验提示已被使用

**File:** `tests/register/register-phone-dup-username.spec.ts`

**Steps:**
  1. 输入已存在用户名(如 floraachy)
  2. 触发异步校验(失焦/输入)
    - expect: 用户名框下方显示"登录名已被使用"

#### 2.4. 确认密码与密码不一致被拒

**File:** `tests/register/register-phone-mismatch.spec.ts`

**Steps:**
  1. 输入一致的用户名、有效手机号、密码
  2. 在"请确认密码"输入不同密码后点击"注 册"
    - expect: 密码与确认密码框均标记 invalid,显示"密码不一致,请重新输入"

### 3. 邮箱注册

**Seed:** `tests/seed.spec.ts`

#### 3.1. 有效邮箱注册成功并自动登录

**File:** `tests/register/register-email-success.spec.ts`

**Steps:**
  1. 打开 /register 并点击"邮箱注册"标签
  2. 输入有效用户名、未注册的有效邮箱、有效密码与确认密码
  3. 点击"注 册"按钮
    - expect: 注册成功,自动登录,跳转至 /center/{username}/zzgl

#### 3.2. 无效邮箱格式被拒

**File:** `tests/register/register-email-invalid-format.spec.ts`

**Steps:**
  1. 输入有效用户名、无效邮箱(如 invalid-email),其余字段有效一致
  2. 点击"注 册"按钮
    - expect: 邮箱框标记 invalid,显示"请输入正确的邮箱地址"

import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const root = fileURLToPath(new URL("../../", import.meta.url));
if (!process.env.TEST_DATABASE_URL) throw new Error("Set TEST_DATABASE_URL for the isolated browser server.");
const email = randomUUID() + "@example.test";
const password = randomUUID();
const invitation = execFileSync(process.env.TEST_PYTHON || "python", ["-m","backend.cli","invite",email],{
  cwd:root,env:{...process.env,DATABASE_URL:process.env.TEST_DATABASE_URL},encoding:"utf8"
}).trim().split(" ").pop();
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH, channel:process.env.CHROME_PATH?undefined:"chrome",headless:true});
try {
  const page=await browser.newPage();
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.goto("http://127.0.0.1:8012/");
  await page.getByText("Have an invitation? Activate account").click();
  await page.getByLabel("Email address").fill(email);
  await page.locator('input[name=password]').fill(password);
  await page.getByLabel("Invitation code").fill(invitation);
  await page.getByRole("button",{name:"Create account"}).click();
  await page.getByRole("button",{name:"Manual refresh"}).click();
  await page.getByText("Simulated water sample for browser verification.").waitFor();
  await page.getByRole("button",{name:"Report history"}).click();
  await page.getByRole("button",{name:"View",exact:true}).click();
  await page.getByText("Simulated water sample for browser verification.").waitFor();
  assert.ok(await page.getByText(/Measured .*IST/).isVisible());
  await page.reload();
  await page.getByRole("heading",{name:"Report history"}).waitFor();
  await page.getByRole("button",{name:"Sign out"}).click();
  await page.getByRole("heading",{name:"Welcome back"}).waitFor();
  await page.setViewportSize({width:390,height:844});
  await page.getByLabel("Email address").fill(email);
  await page.locator('input[name=password]').fill(password);
  await page.getByRole("button",{name:"Sign in",exact:true}).click();
  await page.getByRole("heading",{name:"Overview"}).waitFor();
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  assert.deepEqual(errors,[]);
  console.log("Browser workflow passed: enrollment, sensor refresh, report, history, session restoration, logout and mobile login.");
} finally {await browser.close()}


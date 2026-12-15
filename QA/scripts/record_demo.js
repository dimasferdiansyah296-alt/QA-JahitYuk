// Rekaman video demonstrasi aplikasi JAHITYUK menggunakan Playwright.
// Playwright merekam dalam format WebM (VP8) — dapat diputar di browser/VLC.
// Jalankan: node scripts/record_demo.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('@playwright/test');
const { BASE_URL, credentials } = require('../lib/env');

const OUT_DIR = path.join(__dirname, '..', 'demo');
const DEST = path.join(OUT_DIR, 'JAHITYUK_Demo_Aplikasi.webm');
const SIZE = { width: 1280, height: 720 };

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Overlay keterangan (judul langkah) + watermark yang selalu tampil.
async function decorate(page, captionText, holdMs = 1800) {
  await page
    .evaluate((t) => {
      let cap = document.getElementById('__jh_cap');
      if (!cap) {
        cap = document.createElement('div');
        cap.id = '__jh_cap';
        cap.style.cssText = [
          'position:fixed', 'left:0', 'right:0', 'top:0', 'z-index:2147483647',
          'background:rgba(17,24,39,0.92)', 'color:#fff',
          "font:600 22px/1.45 'Segoe UI',Arial,sans-serif",
          'padding:14px 24px', 'text-align:center', 'letter-spacing:.2px',
          'box-shadow:0 2px 10px rgba(0,0,0,.35)',
        ].join(';');
        document.body.appendChild(cap);
      }
      cap.textContent = t;

      if (!document.getElementById('__jh_wm')) {
        const wm = document.createElement('div');
        wm.id = '__jh_wm';
        wm.textContent = 'JAHITYUK!! \u2014 Demo Aplikasi \u00b7 Kelompok 1';
        wm.style.cssText = [
          'position:fixed', 'right:12px', 'bottom:10px', 'z-index:2147483646',
          'background:rgba(0,0,0,.55)', 'color:#fff',
          "font:500 13px 'Segoe UI',Arial,sans-serif",
          'padding:5px 10px', 'border-radius:6px',
        ].join(';');
        document.body.appendChild(wm);
      }
    }, captionText)
    .catch(() => {});
  await sleep(holdMs);
}

async function typeInto(page, selector, text, delay = 40) {
  const loc = page.locator(selector).first();
  await loc.click();
  await loc.fill('');
  await loc.pressSequentially(text, { delay });
}

async function settle(page) {
  await page.waitForLoadState('networkidle').catch(() => {});
}

// Pastikan berstatus guest sebelum menampilkan form login.
async function gotoLogin(page, context) {
  await context.clearCookies();
  await page.goto('/login');
  await page.locator('input[name="email"]').first().waitFor({ state: 'visible', timeout: 15000 });
}

const step = (n) => console.log(`[step] ${n}`);

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });

  const browser = await chromium.launch({ headless: true, slowMo: 70 });
  const context = await browser.newContext({
    baseURL: BASE_URL,
    viewport: SIZE,
    locale: 'id-ID',
    recordVideo: { dir: OUT_DIR, size: SIZE },
  });
  const page = await context.newPage();
  const video = page.video();

  try {
    // 1. Beranda
    step('1 beranda');
    await page.goto('/');
    await decorate(page, '1. Halaman Beranda (Pengunjung)', 2200);

    // 2. Registrasi + validasi password
    step('2 registrasi + validasi');
    await page.goto('/register');
    await decorate(page, '2. Registrasi Pelanggan', 1500);
    await typeInto(page, 'input[name="nama"]', 'Calon Pelanggan');
    await typeInto(page, 'input[name="email"]', 'calon@example.com');
    await typeInto(page, 'input[name="no_telepon"]', '081234567890');
    await typeInto(page, 'input[name="alamat"]', 'Jl. Merdeka No. 10');
    await typeInto(page, 'input[name="password"]', '123');
    await typeInto(page, 'input[name="password_confirmation"]', '123');
    await decorate(page, '2. Validasi: password minimal 8 karakter', 1500);
    await page.click('button[type="submit"]');
    await settle(page);
    await decorate(page, '2. Validasi menolak password kurang dari 8 karakter', 2400);

    // 3. Login salah
    step('3 login salah');
    await gotoLogin(page, context);
    await decorate(page, '3. Halaman Login', 1500);
    await typeInto(page, 'input[name="email"]', 'salah@example.com');
    await typeInto(page, 'input[name="password"]', 'passwordsalah');
    await page.getByRole('button', { name: 'Masuk' }).click();
    await settle(page);
    await decorate(page, '3. Pesan error: "Email atau password salah."', 2400);

    // 4. Login sebagai Pelanggan
    step('4 login pelanggan');
    await gotoLogin(page, context);
    const pl = credentials('PELANGGAN');
    await typeInto(page, 'input[name="email"]', pl.user);
    await typeInto(page, 'input[name="password"]', pl.pass);
    await page.getByRole('button', { name: 'Masuk' }).click();
    await settle(page);
    await decorate(page, '4. Login berhasil \u2014 Dashboard Pelanggan', 2400);

    // 5. Buat pesanan
    step('5 buat pesanan');
    await page.goto('/pelanggan/pesanan/buat');
    await decorate(page, '5. Buat Pesanan Jasa Jahit', 1500);
    await page.selectOption('select[name="jenis_layanan"]', 'Jahit Baju');
    await page.fill('input[name="tgl_tenggat"]', '2026-12-31');
    await typeInto(page, 'input[name="model"]', 'Kemeja Formal');
    await page.selectOption('select[name="ukuran"]', 'L');
    await typeInto(page, 'input[name="bahan"]', 'Katun');
    await typeInto(page, 'input[name="warna"]', 'Biru');
    await typeInto(page, 'textarea[name="rincian"]', 'Lengan panjang, kerah kemeja, saku dada');
    await decorate(page, '5. Form pemesanan terisi lengkap', 1800);
    await page.getByRole('button', { name: 'Kirim Pesanan' }).click();
    await settle(page);
    await decorate(page, '6. Pesanan tersimpan dengan status "baru"', 2600);

    // 7. Daftar + detail pesanan pelanggan
    step('7 daftar pesanan');
    await page.goto('/pelanggan/pesanan');
    await decorate(page, '7. Daftar Pesanan Milik Pelanggan', 2000);
    const detailLink = page
      .locator('a[href*="/pelanggan/pesanan/"]')
      .filter({ hasText: /Detail|Lihat|\d+/ })
      .first();
    if (await detailLink.count()) {
      await detailLink.click();
      await settle(page);
      await decorate(page, '8. Detail Pesanan Pelanggan', 2400);
    }

    // 9. Logout
    step('9 logout');
    await page
      .locator('form[action$="/logout"] button[type="submit"]')
      .first()
      .click()
      .catch(() => {});
    await settle(page);
    await decorate(page, '9. Logout dari akun', 1500);
    await context.clearCookies();

    // 10. Login sebagai Admin
    step('10 login admin');
    await gotoLogin(page, context);
    const ad = credentials('ADMIN');
    await typeInto(page, 'input[name="email"]', ad.user);
    await typeInto(page, 'input[name="password"]', ad.pass);
    await page.getByRole('button', { name: 'Masuk' }).click();
    await settle(page);
    await decorate(page, '10. Login Admin \u2014 Dashboard Admin (statistik)', 2600);

    // 11. Manajemen pesanan
    step('11 manajemen pesanan');
    await page.goto('/pesanan');
    await decorate(page, '11. Manajemen Pesanan \u2014 seluruh pesanan', 2200);

    // 12. Filter status
    step('12 filter status');
    await page.selectOption('select[name="status"]', 'baru');
    await decorate(page, '12. Filter pesanan berdasarkan status', 1400);
    await page.getByRole('button', { name: 'Filter' }).click();
    await settle(page);
    await decorate(page, '12. Menampilkan pesanan berstatus "baru"', 2200);

    // 13. Ubah status pesanan
    step('13 ubah status');
    const editLink = page.locator('a[href*="/pesanan/"][href$="/edit"]').first();
    if (await editLink.count()) {
      await editLink.click();
      await settle(page);
      await decorate(page, '13. Ubah Status Pesanan', 1500);
      await page.selectOption('select[name="status"]', 'diproses');
      await decorate(page, '13. Pilih status "diproses"', 1400);
      await page.getByRole('button', { name: 'Simpan Perubahan' }).click();
      await settle(page);
      await decorate(page, '13. Status pesanan berhasil diperbarui', 2600);
    }

    // 14. Penutup
    step('14 penutup');
    await page.goto('/admin/dashboard');
    await decorate(page, 'Demo Aplikasi JAHITYUK!! \u2014 Selesai', 2800);
  } catch (e) {
    console.error('[error] alur demo:', e.message);
  } finally {
    await context.close();
    try {
      await video.saveAs(DEST);
      console.log(`[ok] video -> ${DEST}`);
      console.log(`[ok] ukuran: ${(fs.statSync(DEST).size / 1024 / 1024).toFixed(2)} MB`);
    } catch (e) {
      console.error('[error] simpan video:', e.message);
    }
    await browser.close();
  }
})();

# CHANGELOG

All notable changes to this project will be documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [v1.0.0-baseline] - 2026-07-16

### Added

- `app_v1.py` — Inventory Management System (Python CLI) พัฒนาจากวิชา ENGSE225
- `test_app.py` — Unit Test ครอบคลุม 18 test cases ผ่าน 100% (pytest)
- `.gitignore` — กรองไฟล์ขยะ OS, cache, secrets ออกจาก Repository
- `CHANGELOG.md` — บันทึกประวัติการเปลี่ยนแปลงของโปรเจกต์

### Notes

- นี่คือ Baseline อ้างอิงของระบบเดิมก่อนเริ่ม Migration ไปยัง MERN Stack
- โค้ดในเวอร์ชันนี้ยังไม่มี Input Validation และใช้ Global Variable `x = {}`
- ห้ามแก้ไข commit นี้ — ใช้เป็นจุด rollback อ้างอิงเท่านั้น

---

## [Unreleased]

### Planned (Next Phase)

- Migrate Frontend: Python CLI → Next.js
- Migrate Backend: Python Script → Express.js REST API
- Migrate Database: JSON File → MongoDB
- เพิ่ม Input Validation ทั้ง Frontend และ Backend
- พัฒนาฟีเจอร์ Member Discount
